"""Event-driven bar backtester.

Realism rules (see docs/BACKTESTING.md):

* Features are computed by the same causal pipeline as live trading; a decision at
  bar ``i`` sees bars ``<= i`` only.
* Entries fill at the OPEN of bar ``i+1`` plus adverse slippage, paying the taker fee.
  If that open is already beyond the stop (gap), the trade is skipped.
* Stops and targets are simulated as exchange-side STOP_MARKET / TAKE_PROFIT_MARKET
  orders: checked on each later bar's high/low. If the bar opens beyond a level, the fill
  is at the open. If both stop and target fall inside one bar, the STOP is assumed to
  fill first (conservative, because bar data cannot reveal the order).
  Exits pay the taker fee and adverse slippage.
* Time-stops and invalidation exits are decided at a bar close and filled at the next open.
* Funding: at every funding timestamp while a position is open, the position pays
  ``qty * price * rate`` (longs pay positive rates, shorts receive them). Rates come
  from historical data when available, else a configured constant, else none — the
  report states which.
* Position size comes from the independent RiskManager with the same limits as live.
* Each strategy has a cooldown (bars) after its trades close.
"""

from __future__ import annotations

import math
import time
from dataclasses import asdict, dataclass, field

import numpy as np
import pandas as pd

from ..marketdata.bars import INTERVAL_MS
from ..pipeline import FeatureConfig, build_features
from ..risk import RiskConfig, RiskManager
from ..strategies.base import LONG
from ..strategies.combiner import CombinerConfig, combine
from ..strategies.library import STRATEGY_CLASSES, build_strategies
from .metrics import compute_metrics

FUNDING_INTERVAL_MS = 8 * 3_600_000


@dataclass
class BacktestConfig:
    symbols: list[str] = field(default_factory=lambda: ["BTCUSDT"])
    interval: str = "15m"
    start_ms: int | None = None
    end_ms: int | None = None
    initial_equity: float = 10_000.0
    taker_fee_bps: float = 5.0
    slippage_bps: float = 2.0
    funding_mode: str = "historical"  # historical | constant | none
    constant_funding_rate: float = 0.0001
    strategies: list[str] = field(default_factory=lambda: list(STRATEGY_CLASSES))
    strategy_params: dict = field(default_factory=dict)
    combiner: dict = field(default_factory=dict)
    risk: dict = field(default_factory=dict)
    features: dict = field(default_factory=dict)
    split: tuple[float, float, float] = (0.6, 0.2, 0.2)
    warmup_bars: int = 120
    symbol_filters: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "BacktestConfig":
        known = set(cls.__dataclass_fields__)
        cfg = cls(**{k: v for k, v in d.items() if k in known})
        cfg.split = tuple(cfg.split)  # type: ignore[assignment]
        if abs(sum(cfg.split) - 1.0) > 1e-6 or any(x < 0 for x in cfg.split):
            raise ValueError("split must be three non-negative fractions summing to 1")
        if cfg.interval not in INTERVAL_MS:
            raise ValueError(f"unsupported interval {cfg.interval}")
        if cfg.funding_mode not in ("historical", "constant", "none"):
            raise ValueError("funding_mode must be historical, constant or none")
        return cfg


@dataclass
class _Pos:
    side: str
    qty: float
    entry: float
    stop: float
    tp: float
    entry_ts: int
    entry_bar: int
    strategy: str
    planned_rr: float | None
    risk_amount: float
    fees: float
    funding: float = 0.0
    ctx: dict = field(default_factory=dict)
    explanation: dict = field(default_factory=dict)
    pending_exit: str | None = None


def _funding_times(start: int, end: int) -> list[int]:
    first = (start // FUNDING_INTERVAL_MS + 1) * FUNDING_INTERVAL_MS
    return list(range(first, end + 1, FUNDING_INTERVAL_MS))


def run_symbol(bars: pd.DataFrame, cfg: BacktestConfig, symbol: str, equity: float,
               funding: list[tuple[int, float]] | None = None, features: pd.DataFrame | None = None,
               only_strategies: list[str] | None = None) -> dict:
    fcfg = FeatureConfig.from_dict(cfg.features)
    if features is None:
        features, _ = build_features(bars, fcfg, cfg.interval)
    df = features
    strategies = build_strategies(cfg.strategy_params, only_strategies or cfg.strategies)
    by_key = {s.key: s for s in strategies}
    comb_cfg = CombinerConfig(**cfg.combiner) if cfg.combiner else CombinerConfig()
    risk = RiskManager(RiskConfig.from_dict(cfg.risk))
    filters = cfg.symbol_filters.get(symbol, {})
    fee = cfg.taker_fee_bps / 10_000
    slip = cfg.slippage_bps / 10_000
    bar_ms = INTERVAL_MS[cfg.interval]
    fund_map: dict[int, float] = {}
    funding_source = "none"
    if cfg.funding_mode == "historical" and funding:
        fund_map = {int(t) // 1000 * 1000: r for t, r in funding}
        funding_source = "historical"
    elif cfg.funding_mode in ("constant", "historical"):
        funding_source = "constant" if cfg.funding_mode == "constant" or not funding else "historical"

    o, h, l, c = (df[k].to_numpy(dtype=float) for k in ("open", "high", "low", "close"))
    ot = df["open_time"].to_numpy(dtype="int64")
    n = len(df)
    trades: list[dict] = []
    skipped: list[dict] = []
    curve_ts, curve_eq = [], []
    pos: _Pos | None = None
    pending_entry = None
    cooldown_until: dict[str, int] = {}
    signals_seen = 0

    def close_pos(price: float, ts: int, reason: str, bar_i: int) -> None:
        nonlocal equity, pos
        assert pos is not None
        sign = 1 if pos.side == LONG else -1
        gross = (price - pos.entry) * pos.qty * sign
        exit_fee = price * pos.qty * fee
        pnl = gross - pos.fees - exit_fee - pos.funding
        equity += gross - exit_fee - pos.funding  # entry fee was already deducted at entry
        price, gross, pnl = float(price), float(gross), float(pnl)
        trades.append({
            "symbol": symbol, "strategy": pos.strategy, "side": pos.side, "qty": float(pos.qty),
            "entry_price": float(pos.entry), "exit_price": price, "stop": float(pos.stop), "take_profit": float(pos.tp), "entry_ts": pos.entry_ts, "exit_ts": ts,
            "pnl": pnl, "gross_pnl": gross, "fees": float(pos.fees + exit_fee), "funding": float(pos.funding),
            "exit_reason": reason, "bars_held": bar_i - pos.entry_bar + 1, "planned_rr": pos.planned_rr,
            "r_multiple": pnl / pos.risk_amount if pos.risk_amount > 0 else None, "explanation": pos.explanation,
        })
        risk.record_trade_result(pnl, now=ts / 1000)
        cooldown_until[pos.strategy] = bar_i + (by_key[pos.strategy].params.cooldown_bars if pos.strategy in by_key else 0)
        pos = None

    start_i = max(cfg.warmup_bars, 1)
    for i in range(start_i, n):
        ts = int(ot[i])
        # 1) fill pending entry at this bar's open
        if pending_entry is not None and pos is None:
            d, size = pending_entry
            pending_entry = None
            sign = 1 if d.action == LONG else -1
            fill = o[i] * (1 + slip * sign)
            if (sign > 0 and fill <= d.stop) or (sign < 0 and fill >= d.stop) or \
               (sign > 0 and fill >= d.take_profit) or (sign < 0 and fill <= d.take_profit):
                skipped.append({"ts": ts, "strategy": d.strategy, "reason": "gap through stop/target at entry"})
            else:
                entry_fee = fill * size.qty * fee
                equity -= entry_fee
                prev_row = df.iloc[i - 1]
                pos = _Pos(d.action, size.qty, fill, d.stop, d.take_profit, ts, i, d.strategy, d.risk_reward,
                           size.qty * abs(fill - d.stop), entry_fee,
                           ctx={"signal_low": float(min(prev_row["low"], df.iloc[max(i - 2, 0)]["low"])),
                                "signal_high": float(max(prev_row["high"], df.iloc[max(i - 2, 0)]["high"])),
                                "stop_ref": d.stop},
                           explanation=d.to_dict())
                risk.record_entry()
        # 2) pending discretionary exit (time stop / invalidation) at this open
        if pos is not None and pos.pending_exit:
            sign = 1 if pos.side == LONG else -1
            close_pos(o[i] * (1 - slip * sign), ts, pos.pending_exit, i)
        # 3) funding
        if pos is not None and funding_source != "none":
            for ft in _funding_times(ts - 1, ts + bar_ms - 1):
                rate = fund_map.get(ft, cfg.constant_funding_rate if funding_source == "constant" else None)
                if rate is None:
                    continue
                sign = 1 if pos.side == LONG else -1
                pos.funding += pos.qty * c[i] * rate * sign
        # 4) intrabar stop / target
        if pos is not None:
            sign = 1 if pos.side == LONG else -1
            stop_hit = (l[i] <= pos.stop) if sign > 0 else (h[i] >= pos.stop)
            tp_hit = (h[i] >= pos.tp) if sign > 0 else (l[i] <= pos.tp)
            if stop_hit:
                level = pos.stop
                gap = (o[i] < level) if sign > 0 else (o[i] > level)
                px = (o[i] if gap else level) * (1 - slip * sign)
                close_pos(px, ts, "stop_loss" + (" (gap)" if gap else "") + (" [stop assumed before target]" if tp_hit else ""), i)
            elif tp_hit:
                level = pos.tp
                gap = (o[i] > level) if sign > 0 else (o[i] < level)
                px = (o[i] if gap else level) * (1 - slip * sign)
                close_pos(px, ts, "take_profit", i)
        # 5) bar-close management of open position
        if pos is not None:
            held = i - pos.entry_bar + 1
            strat = by_key.get(pos.strategy)
            if held >= (strat.params.max_holding_bars if strat else 48):
                pos.pending_exit = "max_holding_period"
            elif strat:
                reason = strat.invalidated(df, i, pos.side, pos.ctx)
                if reason:
                    pos.pending_exit = f"invalidated: {reason}"
        # 6) new signal at bar close (needs a next bar to fill)
        if pos is None and pending_entry is None and i < n - 1:
            active = [s for s in strategies if cooldown_until.get(s.key, -1) < i]
            if active:
                cd = combine(active, df, i, comb_cfg)
                if cd.chosen is not None:
                    signals_seen += 1
                    d = cd.chosen
                    side = "BUY" if d.action == LONG else "SELL"
                    # Size from the slippage-adjusted expected fill so realised risk stays within budget.
                    exp_entry = d.entry_ref * (1 + slip * (1 if d.action == LONG else -1))
                    rc = risk.check_entry(equity=equity, side=side, entry=exp_entry, stop=d.stop,
                                          take_profit=d.take_profit, open_positions=[], symbol=symbol,
                                          filters=filters, regime=cd.regime, now=(ts + bar_ms) / 1000)
                    if rc.approved:
                        pending_entry = (d, rc.size)
                    else:
                        skipped.append({"ts": ts, "strategy": d.strategy, "reason": "risk: " + "; ".join(rc.reasons)})
        # 7) mark-to-market
        unreal = 0.0
        if pos is not None:
            sign = 1 if pos.side == LONG else -1
            unreal = (c[i] - pos.entry) * pos.qty * sign - pos.funding
        curve_ts.append(ts + bar_ms - 1)
        curve_eq.append(equity + unreal)
    if pos is not None:
        close_pos(c[n - 1], int(ot[n - 1]) + bar_ms - 1, "end_of_data", n - 1)
        curve_eq[-1] = equity
    curve = pd.DataFrame({"ts": curve_ts, "equity": curve_eq})
    return {"symbol": symbol, "trades": trades, "curve": curve, "skipped": skipped, "signals": signals_seen,
            "funding_source": funding_source, "bars": n, "final_equity": equity}


def _split_bounds(ts: np.ndarray, split: tuple[float, float, float]) -> list[tuple[str, int, int]]:
    lo, hi = int(ts.min()), int(ts.max())
    span = hi - lo
    a = lo + int(span * split[0])
    b = a + int(span * split[1])
    return [("train", lo, a), ("validation", a, b), ("out_of_sample", b, hi + 1)]


def _split_report(trades: list[dict], curve: pd.DataFrame, split: tuple, initial: float) -> dict:
    if curve.empty:
        return {}
    out = {}
    for name, a, b in _split_bounds(curve["ts"].to_numpy(), split):
        seg = curve[(curve["ts"] >= a) & (curve["ts"] < b)]
        tr = [t for t in trades if a <= t["entry_ts"] < b]
        start_eq = float(seg["equity"].iloc[0]) if len(seg) else initial
        m = compute_metrics(tr, seg, start_eq)
        m["start"], m["end"] = a, b
        out[name] = m
    return out


def run_backtest(cfg: BacktestConfig, data: dict[str, pd.DataFrame], funding: dict[str, list] | None = None,
                 compare_strategies: bool = True) -> dict:
    t0 = time.time()
    funding = funding or {}
    per_symbol_equity = cfg.initial_equity / max(len(cfg.symbols), 1)
    results, features_cache = {}, {}
    fcfg = FeatureConfig.from_dict(cfg.features)
    for sym in cfg.symbols:
        bars = data.get(sym)
        if bars is None or len(bars) < cfg.warmup_bars + 50:
            raise ValueError(f"Not enough data for {sym}: need > {cfg.warmup_bars + 50} bars, "
                             f"have {0 if bars is None else len(bars)}. Download history first.")
        feats, _ = build_features(bars, fcfg, cfg.interval)
        features_cache[sym] = feats
        results[sym] = run_symbol(bars, cfg, sym, per_symbol_equity, funding.get(sym), feats)

    all_trades = sorted([t for r in results.values() for t in r["trades"]], key=lambda t: t["exit_ts"])
    curves = [r["curve"].set_index("ts")["equity"].rename(s) for s, r in results.items()]
    combined = pd.concat(curves, axis=1).sort_index().ffill().bfill().sum(axis=1)
    curve = pd.DataFrame({"ts": combined.index.astype("int64"), "equity": combined.values})
    metrics = compute_metrics(all_trades, curve, cfg.initial_equity)
    report = {
        "config": cfg.to_dict(),
        "metrics": metrics,
        "splits": _split_report(all_trades, curve, cfg.split, cfg.initial_equity),
        "per_symbol": {s: {"metrics": compute_metrics(r["trades"], r["curve"], per_symbol_equity), "bars": r["bars"],
                           "signals": r["signals"], "skipped": len(r["skipped"]), "funding_source": r["funding_source"]}
                       for s, r in results.items()},
        "equity_curve": _downsample(curve, 2000),
        "trades": [{k: v for k, v in t.items() if k != "explanation"} | {"why": _why(t)} for t in all_trades],
        "skipped_signals": [s for r in results.values() for s in r["skipped"]][:500],
        "data_provenance": {
            s: {"bars": len(data[s]), "flow_source": str(data[s]["flow_source"].iloc[0]) if "flow_source" in data[s] else "unknown",
                "start": int(data[s]["open_time"].iloc[0]), "end": int(data[s]["open_time"].iloc[-1]),
                "order_book_history": "not available (absorption book component excluded and renormalised)"}
            for s in cfg.symbols},
        "assumptions": {
            "entry_fill": "next bar open + slippage", "stop_target_same_bar": "stop first (conservative)",
            "taker_fee_bps": cfg.taker_fee_bps, "slippage_bps": cfg.slippage_bps,
            "funding": {s: r["funding_source"] for s, r in results.items()},
            "allocation": f"{per_symbol_equity:.2f} per symbol (equal split, independent accounts)",
        },
    }
    if compare_strategies and len(cfg.strategies) > 1:
        rows = []
        for key in cfg.strategies:
            tr, cv_parts = [], []
            for sym in cfg.symbols:
                r = run_symbol(data[sym], cfg, sym, per_symbol_equity, funding.get(sym), features_cache[sym], [key])
                tr += r["trades"]
                cv_parts.append(r["curve"].set_index("ts")["equity"].rename(sym))
            cv = pd.concat(cv_parts, axis=1).sort_index().ffill().bfill().sum(axis=1)
            m = compute_metrics(tr, pd.DataFrame({"ts": cv.index, "equity": cv.values}), cfg.initial_equity)
            rows.append({"strategy": key, **{k: m[k] for k in ("total_trades", "net_profit", "win_rate", "profit_factor",
                                                                "max_drawdown_pct", "sharpe_ratio", "expectancy",
                                                                "statistically_meaningful")}})
        rows.append({"strategy": "COMBINED", **{k: metrics[k] for k in rows[0] if k != "strategy"}})
        report["strategy_comparison"] = rows
    report["runtime_s"] = round(time.time() - t0, 2)
    return report


def _why(t: dict) -> str:
    e = t.get("explanation") or {}
    passed = [c["detail"] for c in e.get("conditions", []) if c.get("passed") and c.get("kind") != "risk"]
    return f"{e.get('headline', '')} " + " | ".join(passed[:4])


def _downsample(curve: pd.DataFrame, max_points: int) -> list[dict]:
    if len(curve) > max_points:
        idx = np.linspace(0, len(curve) - 1, max_points).astype(int)
        curve = curve.iloc[idx]
    return [{"ts": int(t), "equity": round(float(e), 4)} for t, e in zip(curve["ts"], curve["equity"])
            if not math.isnan(e)]
