"""Application service container and the analysis service used by the dashboard."""

from __future__ import annotations

import asyncio
import logging
import logging.handlers
import time
from dataclasses import fields

import httpx
import numpy as np
import pandas as pd

from .amt.engine import amt_levels_snapshot
from .amt.profile import tpo_profile, volume_profile_from_bars, volume_profile_from_levels
from .amt.sessions import PRESETS, SessionConfig
from .bot.connection import ConnectionManager
from .bot.engine import BotEngine
from .config import Settings
from .db import Database
from .marketdata.bars import INTERVAL_MS, bars_from_klines, build_footprint_bars, suggest_bucket
from .orderflow.absorption import AbsorptionParams, explain_bar
from .orderflow.features import aggression_summary
from .orderflow.footprint import FootprintParams, analyze_footprint_bar, large_trade_threshold
from .pipeline import FeatureConfig, build_features
from .regime import regime_snapshot
from .risk import RiskConfig, RiskManager, RiskState
from .security.auth import Authenticator, authenticator_from_env
from .security.crypto import CredentialCipher, load_or_create_master_key
from .security.redaction import RedactingFilter, register_secret
from .strategies.combiner import CombinerConfig, combine
from .strategies.library import build_strategies


class DBLogHandler(logging.Handler):
    def __init__(self, db: Database):
        super().__init__(level=logging.WARNING)
        self.db = db

    def emit(self, record: logging.LogRecord) -> None:
        try:
            self.db.log(record.levelname, record.name, record.getMessage())
        except Exception:  # pragma: no cover
            pass


def setup_logging(settings: Settings, db: Database) -> None:
    root = logging.getLogger()
    root.setLevel(settings.log_level)
    log_dir = settings.data_dir / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    flt = RedactingFilter()
    fh = logging.handlers.RotatingFileHandler(log_dir / "bamt.log", maxBytes=5_000_000, backupCount=5)
    fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    sh = logging.StreamHandler()
    sh.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
    dbh = DBLogHandler(db)
    for h in (fh, sh, dbh):
        h.addFilter(flt)
        root.addHandler(h)
    # httpx logs full request URLs (which include signatures) at INFO; keep it quiet.
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)


class AppContext:
    def __init__(self, settings: Settings, transport: httpx.AsyncBaseTransport | None = None,
                 market_factory=None, configure_logging: bool = True, authenticator: Authenticator | None = None):
        self.settings = settings
        settings.data_dir.mkdir(parents=True, exist_ok=True)
        self.db = Database(settings.db_path)
        if configure_logging:
            setup_logging(settings, self.db)
        if self.db.recovered_from:
            self.db.log("ERROR", "db", f"Database failed integrity check; moved to {self.db.recovered_from} and recreated.")
        master_key = load_or_create_master_key(settings.key_file)
        self.cipher = CredentialCipher(master_key)
        self.auth = authenticator or authenticator_from_env(master_key)
        if self.auth.password:
            register_secret(self.auth.password)
        del master_key
        self.conn = ConnectionManager(settings, self.db, self.cipher, transport)
        state = self.db.get_setting("risk_state")
        rs = RiskState(**{k: v for k, v in (state or {}).items() if k in {f.name for f in fields(RiskState)}})
        self.risk = RiskManager(RiskConfig.from_dict(self.db.get_setting("risk_config")), rs)
        self.bot = BotEngine(self.db, self.conn, self.risk, settings.ws_base, market_factory)
        self.backtest_tasks: dict[int, asyncio.Task] = {}
        self._analysis_cache: dict[tuple, tuple[float, dict]] = {}

    async def startup(self) -> None:
        await self.conn.load_saved()
        if self.conn.client:
            try:
                await self.conn.verify()
            except Exception as exc:  # offline at startup is not fatal
                self.db.log("WARNING", "connection", f"Saved credentials could not be verified at startup: {exc}")

    async def shutdown(self) -> None:
        await self.bot.stop()
        if self.conn.client:
            await self.conn.client.aclose()
        await self.conn.public.aclose()
        self.db.set_setting("risk_state", self.risk.state.to_dict())

    # ------------------------------------------------------------------ settings
    def session_config(self) -> SessionConfig:
        raw = self.db.get_setting("session_config")
        if not raw:
            return PRESETS["utc_daily"]
        return SessionConfig(**raw)

    def feature_config(self) -> FeatureConfig:
        d = self.db.get_setting("feature_config") or {}
        d["session"] = self.session_config().to_dict()
        return FeatureConfig.from_dict(d)

    # ------------------------------------------------------------------ analysis
    async def _bars(self, symbol: str, interval: str, limit: int) -> pd.DataFrame:
        md = self.bot.market
        if md and md.running and symbol in md.symbols and md.interval == interval and len(md.symbols[symbol].bars) >= 100:
            return md.symbols[symbol].frame().tail(limit).reset_index(drop=True)
        kl = await self.conn.public.klines(symbol, interval, limit=min(limit, 1500))
        now_ms = int(time.time() * 1000)
        return bars_from_klines([k for k in kl if k["close_time"] < now_ms])

    async def analysis(self, symbol: str, interval: str = "5m", limit: int = 1000) -> dict:
        key = (symbol, interval, limit)
        cached = self._analysis_cache.get(key)
        if cached and time.time() - cached[0] < 5:
            return cached[1]
        bars = await self._bars(symbol, interval, limit)
        if len(bars) < 50:
            raise ValueError(f"Only {len(bars)} closed bars available for {symbol} {interval}.")
        fcfg = self.feature_config()
        md = self.bot.market
        book = md.symbols[symbol].book_frame() if md and symbol in md.symbols else None
        df, sessions = await asyncio.to_thread(build_features, bars, fcfg, interval, book)
        last = df.iloc[-1]
        strategies = build_strategies(self.bot.cfg.strategy_params, None)
        decision = combine(strategies, df, len(df) - 1, CombinerConfig())
        bucket = fcfg.amt.bucket or float(sessions[-1]["tpo"]["bucket"]) if sessions else suggest_bucket(float(last["close"]))
        cur_sess = df[df["session_start"] == last["session_start"]] if not np.isnan(last["session_start"]) else df.tail(0)
        cur_profile = volume_profile_from_bars(cur_sess, bucket, fcfg.session.value_area_pct) if len(cur_sess) else None
        tpo = tpo_profile(cur_sess, int(last["session_start"]), bucket, fcfg.session.tpo_minutes,
                          INTERVAL_MS[interval], fcfg.session.value_area_pct) if len(cur_sess) else None
        abs_p = fcfg.absorption
        recent_abs = []
        for _, r in df.tail(200).iterrows():
            for side in ("bull", "bear"):
                if bool(r.get(f"abs_{side}_confirmed")) or bool(r.get(f"abs_{side}_candidate")):
                    recent_abs.append({"open_time": int(r["open_time"]), **explain_bar(r, side, abs_p)})
        result = {
            "symbol": symbol, "interval": interval, "generated_at": time.time(),
            "data_source": "live stream" if md and md.running and symbol in md.symbols else "demo REST klines",
            "flow_source": str(last.get("flow_source")),
            "candles": _series(df, ["open_time", "open", "high", "low", "close", "volume", "buy_volume", "sell_volume", "delta"]),
            "overlays": _series(df, ["open_time", "dpoc", "dvah", "dval", "vwap", "prev_poc", "prev_vah", "prev_val",
                                     "ib_high", "ib_low", "pdh", "pdl", "cvd", "cvd_total", "regime", "auction_state"]),
            "events": _events(df),
            "levels": amt_levels_snapshot(df),
            "sessions": sessions[-10:],
            "current_profile": cur_profile.to_dict() if cur_profile else None,
            "tpo": tpo.to_dict() if tpo else None,
            "regime": regime_snapshot(last),
            "aggression": aggression_summary(df),
            "absorption": {"latest": {"bull": explain_bar(last, "bull", abs_p), "bear": explain_bar(last, "bear", abs_p)},
                           "recent": recent_abs[-30:], "params": abs_p.to_dict()},
            "decision": decision.to_dict(),
            "session_config": fcfg.session.to_dict(),
        }
        result = _json_clean(result)
        self._analysis_cache[key] = (time.time(), result)
        return result

    async def footprint(self, symbol: str, interval: str = "1m", bars: int = 12) -> dict:
        md = self.bot.market
        fp_params = FootprintParams()
        fps, bucket, source = [], None, ""
        if md and md.running and symbol in md.symbols and hasattr(md, "footprint"):
            fps = md.footprint(symbol, bars) or []
            bucket = md.symbols[symbol].bucket
            source = f"live aggTrade stream ({md.interval} bars)"
        if not fps or not bucket:
            # The live stream has not built any footprint bars yet (e.g. the bot just started):
            # fall back to recent observed aggTrades from the demo REST API.
            trades = []
            end = None
            for _ in range(5):  # up to 5000 most recent aggTrades from the demo REST API
                batch = await self.conn.public.agg_trades(symbol, limit=1000, end_time=end)
                if not batch:
                    break
                trades = batch + trades
                end = int(batch[0]["T"]) - 1
            if not trades:
                raise ValueError("No aggTrades returned by the demo API.")
            qtys = [float(t["q"]) for t in trades]
            bucket = suggest_bucket(float(trades[-1]["p"]))
            fps = build_footprint_bars(trades, interval, bucket, large_trade_threshold(qtys, fp_params))
            fps = fps[-bars:]
            source = f"demo REST /fapi/v1/aggTrades (last {len(trades)} trades, {interval} bars)"
        out = [analyze_footprint_bar(b, bucket, fp_params) for b in fps]
        prof = volume_profile_from_levels(_merge_levels(fps), bucket) if fps else None
        return _json_clean({"symbol": symbol, "source": source, "bucket": bucket, "bars": out,
                            "profile": prof.to_dict() if prof else None, "params": fp_params.to_dict()})

    async def orderbook(self, symbol: str) -> dict:
        md = self.bot.market
        if md and md.running and symbol in md.symbols and md.symbols[symbol].book.synced:
            return _json_clean(md.symbols[symbol].book.snapshot_metrics(25))
        from .binance.orderbook import OrderBook

        ob = OrderBook(symbol)
        ob.apply_snapshot(await self.conn.public.depth(symbol, 1000))
        m = ob.snapshot_metrics(25)
        m["source"] = "observed: one-off REST snapshot (start the bot for a live synchronised book)"
        return _json_clean(m)


def _merge_levels(fps) -> dict[float, float]:
    out: dict[float, float] = {}
    for b in fps:
        for p, (bid, ask) in b.levels.items():
            out[p] = out.get(p, 0.0) + bid + ask
    return out


def _series(df: pd.DataFrame, cols: list[str]) -> list[dict]:
    cols = [c for c in cols if c in df]
    return df[cols].replace({np.nan: None}).to_dict("records")


def _events(df: pd.DataFrame) -> list[dict]:
    names = ["failed_auction_high", "failed_auction_low", "reject_above_vah", "reject_below_val", "poc_reject_bull",
             "poc_reject_bear", "bear_div", "bull_div", "abs_bull_confirmed", "abs_bear_confirmed", "exhaustion_up",
             "exhaustion_down"]
    out = []
    for n in names:
        if n not in df:
            continue
        for _, r in df[df[n].fillna(False).astype(bool)].tail(50).iterrows():
            out.append({"open_time": int(r["open_time"]), "event": n, "price": float(r["close"])})
    acc = df["accept_above_vah"] & ~df["accept_above_vah"].shift(1, fill_value=False)
    acc2 = df["accept_below_val"] & ~df["accept_below_val"].shift(1, fill_value=False)
    for n, mask in (("acceptance_above_vah", acc), ("acceptance_below_val", acc2)):
        for _, r in df[mask.fillna(False)].tail(20).iterrows():
            out.append({"open_time": int(r["open_time"]), "event": n, "price": float(r["close"])})
    return sorted(out, key=lambda e: e["open_time"])


def _json_clean(v):
    if isinstance(v, dict):
        return {str(k): _json_clean(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_json_clean(x) for x in v]
    if isinstance(v, (np.bool_,)):
        return bool(v)
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating, float)):
        f = float(v)
        return None if (np.isnan(f) or np.isinf(f)) else f
    return v


__all__ = ["AppContext", "AbsorptionParams", "_json_clean"]
