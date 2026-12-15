"""FastAPI application (local API, bound to 127.0.0.1 by default).

The browser talks to this API only through the Next.js server's same-origin rewrite, so
the API needs no CORS and is not exposed to other sites. Secrets go in once
(POST /api/connection/credentials) and never come back out: every response with
connection data contains only a masked key.
"""

from __future__ import annotations

import asyncio
import csv
import datetime as dt
import io
import json
import time
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse, PlainTextResponse, Response
from pydantic import BaseModel, Field

from ..amt.sessions import PRESETS, SessionConfig
from ..backtest import data as data_svc
from ..backtest.engine import BacktestConfig, run_backtest
from ..backtest.metrics import compute_metrics
from ..binance.errors import BinanceAPIError, BinanceError
from ..config import DEMO_ONLY, DemoOnlyViolation, Settings, load_settings
from ..orderflow.absorption import calibrate_threshold
from ..security.auth import COOKIE_NAME
from ..pipeline import build_features
from ..risk import RiskConfig
from ..services import AppContext, _json_clean
from ..strategies.combiner import REGIME_PRIORITY, CombinerConfig, combine
from ..strategies.library import STRATEGY_CLASSES, all_strategy_docs, build_strategies

CONFIRM_PHRASE = "ENABLE DEMO TRADING"


class CredentialsIn(BaseModel):
    api_key: str = Field(min_length=16, max_length=128)
    api_secret: str = Field(min_length=16, max_length=128)


class DemoTradingIn(BaseModel):
    enabled: bool
    confirm: str = ""


class DownloadIn(BaseModel):
    symbol: str
    interval: str = "15m"
    days: int = Field(30, ge=1, le=1100)
    source: str = "demo_rest"  # demo_rest | archive
    include_funding: bool = True


class CsvImportIn(BaseModel):
    symbol: str
    interval: str
    csv_text: str


class SavedConfigIn(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    config: dict


class LoginIn(BaseModel):
    password: str = Field(min_length=1, max_length=512)


# Reachable without a session: health check (used by the host) and the login flow itself.
PUBLIC_PATHS = {"/api/health", "/api/auth/status", "/api/auth/login", "/api/auth/logout"}


class CalibrateIn(BaseModel):
    symbol: str
    interval: str = "15m"
    side: str = "bull"
    horizon: int = 6


def create_app(settings: Settings | None = None, ctx: AppContext | None = None) -> FastAPI:
    settings = settings or (ctx.settings if ctx else load_settings())

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.ctx = ctx or AppContext(settings)
        await app.state.ctx.startup()
        yield
        await app.state.ctx.shutdown()

    app = FastAPI(title="Binance AMT OrderFlow Pro (DEMO ONLY)", lifespan=lifespan)

    def C(request: Request) -> AppContext:
        return request.app.state.ctx

    @app.middleware("http")
    async def _require_login(request: Request, call_next):
        auth = getattr(getattr(request.app.state, "ctx", None), "auth", None)
        path = request.url.path
        if auth is not None and auth.enabled and path.startswith("/api") and path not in PUBLIC_PATHS:
            if not auth.validate(request.cookies.get(COOKIE_NAME)):
                return JSONResponse(status_code=401, content={"detail": "Login required."})
        return await call_next(request)

    @app.exception_handler(BinanceAPIError)
    async def _binance_err(request: Request, exc: BinanceAPIError):
        if exc.status == 451:
            return JSONResponse(status_code=502, content={
                "detail": "Binance refuses requests from this server's location (HTTP 451, restricted location). "
                          "Run the app from a permitted location, e.g. another hosting region.", "code": exc.code})
        return JSONResponse(status_code=502, content={"detail": f"Binance demo API error {exc.code}: {exc.message}",
                                                      "code": exc.code})

    @app.exception_handler(BinanceError)
    async def _binance_net(request: Request, exc: BinanceError):
        return JSONResponse(status_code=503, content={"detail": f"Binance demo unreachable: {exc}"})

    @app.exception_handler(DemoOnlyViolation)
    async def _demo(request: Request, exc: DemoOnlyViolation):
        return JSONResponse(status_code=403, content={"detail": str(exc)})

    @app.exception_handler(ValueError)
    async def _value(request: Request, exc: ValueError):
        return JSONResponse(status_code=400, content={"detail": str(exc)})

    # ------------------------------------------------------------------ system
    @app.get("/api/health")
    async def health(request: Request):
        c = C(request)
        return {"ok": True, "demo_only": DEMO_ONLY, "rest_base": c.settings.rest_base, "ws_base": c.settings.ws_base,
                "db_recovered_from": c.db.recovered_from, "ephemeral_storage": c.settings.ephemeral_storage,
                "time": time.time()}

    # ------------------------------------------------------------------ login (hosted deployments)
    @app.get("/api/auth/status")
    async def auth_status(request: Request):
        a = C(request).auth
        return {"auth_enabled": a.enabled,
                "authenticated": (not a.enabled) or a.validate(request.cookies.get(COOKIE_NAME))}

    @app.post("/api/auth/login")
    async def auth_login(request: Request, body: LoginIn, response: Response):
        c = C(request)
        a = c.auth
        if not a.enabled:
            return {"ok": True, "auth_enabled": False}
        now = time.time()
        wait = a.throttle.check(now)
        if wait > 0:
            raise HTTPException(429, f"Too many failed logins. Try again in {int(wait) + 1} s.")
        if not a.verify_password(body.password):
            a.throttle.fail(now)
            c.db.audit("login_failed", {"failures": a.throttle.failures})
            raise HTTPException(401, "Wrong password.")
        a.throttle.success()
        c.db.audit("login_ok", None)
        response.set_cookie(value=a.issue(now), **a.cookie_kwargs())
        return {"ok": True, "auth_enabled": True}

    @app.post("/api/auth/logout")
    async def auth_logout(request: Request, response: Response):
        a = C(request).auth
        kw = a.cookie_kwargs()
        response.delete_cookie(kw["key"], path=kw["path"], secure=kw["secure"], httponly=True, samesite="strict")
        return {"ok": True}

    @app.get("/api/overview")
    async def overview(request: Request):
        c = C(request)
        acct = None
        if c.conn.client:
            try:
                from ..bot.connection import account_summary

                acct = account_summary(await c.conn.client.account())
            except BinanceError as exc:
                acct = {"error": str(exc)}
        perf = _performance(c)
        return _json_clean({"demo_only": DEMO_ONLY, "connection": c.conn.status(), "account": acct,
                            "bot": {k: v for k, v in c.bot.status().items() if k not in ("latest_signals",)},
                            "latest_signals": c.bot.latest_signals[-10:] or _recent_signals(c, 10),
                            "performance": perf["metrics"], "daily_pnl": perf["daily_pnl"]})

    # ------------------------------------------------------------------ connection
    @app.get("/api/connection")
    async def connection_status(request: Request):
        return C(request).conn.status()

    @app.post("/api/connection/credentials")
    async def save_credentials(body: CredentialsIn, request: Request):
        try:
            return await C(request).conn.save_and_verify(body.api_key, body.api_secret)
        except PermissionError as exc:
            raise HTTPException(401, str(exc))

    @app.post("/api/connection/verify")
    async def verify(request: Request):
        try:
            return await C(request).conn.verify()
        except PermissionError as exc:
            raise HTTPException(400, str(exc))

    @app.delete("/api/connection")
    async def disconnect(request: Request):
        c = C(request)
        if c.bot.state in ("RUNNING", "PAUSED"):
            raise HTTPException(409, "Stop the bot before disconnecting.")
        await c.conn.disconnect(delete=True)
        return {"disconnected": True, "credentials_deleted": True}

    # ------------------------------------------------------------------ account
    def _client(c: AppContext):
        if not c.conn.client:
            raise HTTPException(400, "Not connected. Add demo API credentials on the Binance Connection page.")
        return c.conn.client

    @app.get("/api/account")
    async def account(request: Request):
        cl = _client(C(request))
        acct = await cl.account()
        from ..bot.connection import account_summary

        return {"summary": account_summary(acct), "balances": await cl.balances()}

    @app.get("/api/positions")
    async def positions(request: Request):
        cl = _client(C(request))
        rows = await cl.position_risk()
        return [r for r in rows if float(r.get("positionAmt", 0)) != 0]

    @app.post("/api/positions/{symbol}/close")
    async def close_position(symbol: str, request: Request):
        c = C(request)
        _client(c)
        c.db.audit("manual_close", {"symbol": symbol})
        return await c.bot.flatten_symbol(symbol.upper(), reason="manual")

    @app.get("/api/orders/open")
    async def open_orders(request: Request, symbol: str | None = None):
        cl = _client(C(request))
        return {"orders": await cl.open_orders(symbol), "algo_orders": await cl.open_algo_orders(symbol)}

    @app.get("/api/orders/history")
    async def order_history(request: Request, symbol: str = "BTCUSDT", limit: int = 100):
        cl = _client(C(request))
        return await cl.all_orders(symbol.upper(), limit=min(limit, 1000))

    @app.get("/api/orders/local")
    async def local_orders(request: Request, limit: int = 200):
        return C(request).db.query("SELECT * FROM orders ORDER BY ts DESC LIMIT ?", (limit,))

    # ------------------------------------------------------------------ market + analysis
    @app.get("/api/market/symbols")
    async def symbols(request: Request):
        info = await C(request).conn.public.exchange_info()
        return sorted(s["symbol"] for s in info.get("symbols", [])
                      if s.get("status") == "TRADING" and s.get("contractType") == "PERPETUAL")

    @app.get("/api/market/ticker")
    async def ticker(request: Request, symbol: str = "BTCUSDT"):
        return await C(request).conn.public.premium_index(symbol.upper())

    @app.get("/api/analysis")
    async def analysis(request: Request, symbol: str = "BTCUSDT", interval: str = "5m", limit: int = Query(1000, le=1500)):
        return await C(request).analysis(symbol.upper(), interval, limit)

    @app.get("/api/footprint")
    async def footprint(request: Request, symbol: str = "BTCUSDT", interval: str = "1m", bars: int = Query(12, le=60)):
        return await C(request).footprint(symbol.upper(), interval, bars)

    @app.get("/api/orderbook")
    async def orderbook(request: Request, symbol: str = "BTCUSDT"):
        return await C(request).orderbook(symbol.upper())

    # ------------------------------------------------------------------ settings
    @app.get("/api/settings")
    async def get_settings(request: Request):
        c = C(request)
        return {"session": c.session_config().to_dict(), "session_presets": {k: v.to_dict() for k, v in PRESETS.items()},
                "feature_config": c.feature_config().to_dict(), "demo_trading_enabled": c.bot.demo_trading_enabled(),
                "confirm_phrase": CONFIRM_PHRASE, "demo_only": DEMO_ONLY, "rest_base": c.settings.rest_base,
                "ws_base": c.settings.ws_base, "archive_enabled": c.settings.archive_enabled}

    @app.put("/api/settings/session")
    async def put_session(body: dict, request: Request):
        c = C(request)
        cfg = SessionConfig(**body)
        c.db.set_setting("session_config", cfg.to_dict())
        c.db.audit("session_config_updated", cfg.to_dict())
        c._analysis_cache.clear()
        return cfg.to_dict()

    @app.put("/api/settings/features")
    async def put_features(body: dict, request: Request):
        from ..pipeline import FeatureConfig

        c = C(request)
        fc = FeatureConfig.from_dict(body)  # validates
        d = fc.to_dict()
        d.pop("session", None)
        c.db.set_setting("feature_config", d)
        c.db.audit("feature_config_updated", d)
        c._analysis_cache.clear()
        return d

    @app.post("/api/settings/demo-trading")
    async def demo_trading(body: DemoTradingIn, request: Request):
        c = C(request)
        if body.enabled and body.confirm.strip() != CONFIRM_PHRASE:
            raise HTTPException(400, f"Type '{CONFIRM_PHRASE}' to enable demo order placement.")
        if not body.enabled and c.bot.state in ("RUNNING", "PAUSED") and c.bot.cfg.mode == "demo_orders":
            raise HTTPException(409, "Stop the bot before disabling demo trading.")
        c.db.set_setting("demo_trading_enabled", bool(body.enabled))
        c.db.audit("demo_trading_" + ("enabled" if body.enabled else "disabled"))
        return {"demo_trading_enabled": bool(body.enabled)}

    # ------------------------------------------------------------------ strategies + lab
    @app.get("/api/strategies")
    async def strategies(request: Request):
        c = C(request)
        return {"strategies": all_strategy_docs(c.bot.cfg.strategy_params), "regime_priority": REGIME_PRIORITY,
                "combiner": CombinerConfig().to_dict()}

    @app.get("/api/lab/configs")
    async def list_configs(request: Request):
        rows = C(request).db.query("SELECT * FROM strategy_configs ORDER BY updated_at DESC")
        return [{**r, "config": json.loads(r["config"])} for r in rows]

    @app.post("/api/lab/configs")
    async def save_config(body: SavedConfigIn, request: Request):
        c = C(request)
        _validate_strategy_config(body.config)
        now = time.time()
        c.db.execute("INSERT INTO strategy_configs(name, config, created_at, updated_at) VALUES (?,?,?,?) "
                     "ON CONFLICT(name) DO UPDATE SET config=excluded.config, updated_at=excluded.updated_at",
                     (body.name, json.dumps(body.config), now, now))
        c.db.audit("strategy_config_saved", {"name": body.name})
        return {"saved": body.name}

    @app.delete("/api/lab/configs/{name}")
    async def delete_config(name: str, request: Request):
        C(request).db.execute("DELETE FROM strategy_configs WHERE name=?", (name,))
        return {"deleted": name}

    @app.post("/api/lab/evaluate")
    async def lab_evaluate(body: dict, request: Request):
        """Explain what each strategy decides on the latest closed bar (WHY LONG / SHORT / NO TRADE)."""
        c = C(request)
        symbol = body.get("symbol", "BTCUSDT").upper()
        interval = body.get("interval", "5m")
        cfg = body.get("config", {})
        _validate_strategy_config(cfg)
        bars = await c._bars(symbol, interval, 1000)
        df, _ = await asyncio.to_thread(build_features, bars, c.feature_config(), interval)
        strats = build_strategies(cfg.get("strategy_params", {}), cfg.get("strategies"))
        cd = combine(strats, df, len(df) - 1, CombinerConfig(**cfg.get("combiner", {})))
        return _json_clean(cd.to_dict())

    @app.post("/api/lab/calibrate-absorption")
    async def calibrate(body: CalibrateIn, request: Request):
        c = C(request)
        bars = data_svc.load_bars(c.db, body.symbol.upper(), body.interval)
        if len(bars) < 500:
            raise HTTPException(400, "Download at least 500 bars of history first (Backtesting page).")
        df, _ = await asyncio.to_thread(build_features, bars, c.feature_config(), body.interval)
        n = len(df)
        train, val = df.iloc[: int(n * 0.6)], df.iloc[int(n * 0.6): int(n * 0.8)]
        rep_train = calibrate_threshold(train, body.side, body.horizon)
        rep_val = calibrate_threshold(val, body.side, body.horizon, grid=(rep_train["selected_threshold"],)
                                      if rep_train["selected_threshold"] else (0.65,))
        return _json_clean({"train": rep_train, "validation": rep_val,
                            "note": "Train = first 60% of bars, validation = next 20%. The last 20% is left untouched "
                                    "for out-of-sample backtests."})

    @app.get("/api/signals")
    async def signals(request: Request, limit: int = 100, mode: str | None = None):
        return _recent_signals(C(request), limit, mode)

    # ------------------------------------------------------------------ data + backtests
    @app.get("/api/data/datasets")
    async def datasets(request: Request):
        return C(request).db.datasets()

    @app.post("/api/data/download")
    async def download(body: DownloadIn, request: Request):
        c = C(request)
        end = int(time.time() * 1000)
        start = end - body.days * 86_400_000
        sym = body.symbol.upper()
        if body.source == "archive":
            if not c.settings.archive_enabled:
                raise HTTPException(400, "Archive downloads are disabled (BAMT_ARCHIVE_ENABLED=false).")
            res = await data_svc.download_archive_klines(c.db, sym, body.interval,
                                                         dt.date.fromtimestamp(start / 1000, dt.timezone.utc),
                                                         dt.date.fromtimestamp(end / 1000, dt.timezone.utc))
        else:
            res = await data_svc.download_demo_klines(c.conn.public, c.db, sym, body.interval, start, end)
        if body.include_funding:
            try:
                res["funding_rows"] = await data_svc.download_funding(c.conn.public, c.db, sym, start, end)
            except BinanceError as exc:
                res["funding_error"] = str(exc)
        c.db.audit("data_downloaded", res)
        return res

    @app.post("/api/data/import-csv")
    async def import_csv(body: CsvImportIn, request: Request):
        n = data_svc.import_kline_csv(C(request).db, body.symbol.upper(), body.interval, body.csv_text)
        return {"imported": n}

    @app.post("/api/backtests")
    async def start_backtest(body: dict, request: Request):
        c = C(request)
        cfg = BacktestConfig.from_dict(body)
        _validate_strategy_config({"strategies": cfg.strategies})
        RiskConfig.from_dict(cfg.risk)
        cur = c.db.execute("INSERT INTO backtests(ts, name, status, config) VALUES (?,?,?,?)",
                           (time.time(), body.get("name") or ",".join(cfg.symbols), "running", json.dumps(cfg.to_dict())))
        bt_id = int(cur.lastrowid)

        def work():
            data, funding = {}, {}
            for s in cfg.symbols:
                data[s] = data_svc.load_bars(c.db, s, cfg.interval, cfg.start_ms, cfg.end_ms)
                funding[s] = c.db.load_funding(s)
            if not cfg.symbol_filters:
                cfg.symbol_filters = {}
            cfg.features = cfg.features or {k: v for k, v in c.feature_config().to_dict().items()}
            return run_backtest(cfg, data, funding)

        async def runner():
            try:
                report = await asyncio.to_thread(work)
                c.db.execute("UPDATE backtests SET status='done', result=? WHERE id=?",
                             (json.dumps(_json_clean(report), default=str), bt_id))
            except Exception as exc:
                c.db.execute("UPDATE backtests SET status='error', error=? WHERE id=?", (str(exc), bt_id))
            finally:
                c.backtest_tasks.pop(bt_id, None)

        c.backtest_tasks[bt_id] = asyncio.create_task(runner())
        return {"id": bt_id, "status": "running"}

    @app.get("/api/backtests")
    async def list_backtests(request: Request):
        rows = C(request).db.query("SELECT id, ts, name, status, error, config, result FROM backtests ORDER BY id DESC LIMIT 100")
        out = []
        for r in rows:
            res = json.loads(r["result"]) if r["result"] else None
            out.append({"id": r["id"], "ts": r["ts"], "name": r["name"], "status": r["status"], "error": r["error"],
                        "config": json.loads(r["config"]), "metrics": res["metrics"] if res else None})
        return out

    @app.get("/api/backtests/{bt_id}")
    async def get_backtest(bt_id: int, request: Request):
        rows = C(request).db.query("SELECT * FROM backtests WHERE id=?", (bt_id,))
        if not rows:
            raise HTTPException(404, "not found")
        r = rows[0]
        return {**r, "config": json.loads(r["config"]), "result": json.loads(r["result"]) if r["result"] else None}

    @app.get("/api/backtests/{bt_id}/trades.csv", response_class=PlainTextResponse)
    async def export_trades(bt_id: int, request: Request):
        rows = C(request).db.query("SELECT result FROM backtests WHERE id=?", (bt_id,))
        if not rows or not rows[0]["result"]:
            raise HTTPException(404, "no result")
        trades = json.loads(rows[0]["result"])["trades"]
        buf = io.StringIO()
        if trades:
            w = csv.DictWriter(buf, fieldnames=list(trades[0].keys()))
            w.writeheader()
            w.writerows(trades)
        return PlainTextResponse(buf.getvalue(), headers={"Content-Disposition": f"attachment; filename=backtest-{bt_id}-trades.csv"})

    @app.get("/api/backtests/{bt_id}/report.json")
    async def export_report(bt_id: int, request: Request):
        rows = C(request).db.query("SELECT * FROM backtests WHERE id=?", (bt_id,))
        if not rows:
            raise HTTPException(404, "not found")
        return JSONResponse(json.loads(rows[0]["result"] or "{}"),
                            headers={"Content-Disposition": f"attachment; filename=backtest-{bt_id}.json"})

    # ------------------------------------------------------------------ risk
    @app.get("/api/risk")
    async def get_risk(request: Request):
        c = C(request)
        return {"config": c.risk.cfg.to_dict(), "state": c.risk.state.to_dict(),
                "hard_limits": {"max_risk_pct": 2.0, "max_leverage": 10, "max_positions": 5}}

    @app.put("/api/risk/config")
    async def put_risk(body: dict, request: Request):
        c = C(request)
        new = RiskConfig.from_dict({**c.risk.cfg.to_dict(), **body})
        if new.max_leverage > c.risk.cfg.max_leverage and c.risk.state.consecutive_losses > 0:
            raise HTTPException(409, "Leverage cannot be increased while on a losing streak.")
        c.risk.cfg = new
        c.db.set_setting("risk_config", new.to_dict())
        c.db.audit("risk_config_updated", new.to_dict())
        return new.to_dict()

    @app.post("/api/risk/reset-halt")
    async def reset_halt(request: Request):
        c = C(request)
        c.risk.reset_halt()
        c.db.set_setting("risk_state", c.risk.state.to_dict())
        c.db.audit("risk_halt_reset")
        return c.risk.state.to_dict()

    @app.post("/api/risk/position-size")
    async def size_calc(body: dict, request: Request):
        from ..risk import position_size

        c = C(request)
        filters = {}
        if body.get("symbol"):
            try:
                filters = await c.conn.public.symbol_filters(body["symbol"].upper())
            except Exception:
                filters = {}
        r = position_size(float(body["equity"]), float(body["entry"]), float(body["stop"]), c.risk.cfg, filters)
        return r.to_dict() | {"filters": filters}

    @app.get("/api/risk/events")
    async def risk_events(request: Request, limit: int = 200):
        return C(request).db.query("SELECT * FROM risk_events ORDER BY id DESC LIMIT ?", (limit,))

    # ------------------------------------------------------------------ bot
    @app.get("/api/bot")
    async def bot_status(request: Request):
        return _json_clean(C(request).bot.status())

    @app.put("/api/bot/config")
    async def bot_config(body: dict, request: Request):
        try:
            return C(request).bot.update_config(body).to_dict()
        except RuntimeError as exc:
            raise HTTPException(409, str(exc))

    @app.post("/api/bot/preflight")
    async def preflight(request: Request):
        return await C(request).bot.preflight()

    @app.post("/api/bot/{action}")
    async def bot_action(action: str, request: Request):
        bot = C(request).bot
        try:
            if action == "start":
                return await bot.start()
            if action == "pause":
                await bot.pause()
            elif action == "resume":
                await bot.resume()
            elif action == "stop":
                await bot.stop()
            elif action == "emergency-stop":
                return await bot.emergency_stop("manual emergency stop from dashboard")
            elif action == "clear-emergency":
                await bot.clear_emergency()
            else:
                raise HTTPException(404, "unknown action")
        except RuntimeError as exc:
            raise HTTPException(409, str(exc))
        return {"state": bot.state}

    # ------------------------------------------------------------------ trades + performance
    @app.get("/api/trades")
    async def trades(request: Request, status: str | None = None, limit: int = 500):
        c = C(request)
        sql = "SELECT * FROM trades" + (" WHERE status=?" if status else "") + " ORDER BY entry_ts DESC LIMIT ?"
        rows = c.db.query(sql, ((status, limit) if status else (limit,)))
        for r in rows:
            r["explanation"] = json.loads(r["explanation"]) if r.get("explanation") else None
        return rows

    @app.get("/api/performance")
    async def performance(request: Request):
        return _json_clean(_performance(C(request)))

    # ------------------------------------------------------------------ logs + audit
    @app.get("/api/logs")
    async def logs(request: Request, limit: int = 300, level: str | None = None):
        c = C(request)
        if level:
            return c.db.query("SELECT * FROM logs WHERE level=? ORDER BY id DESC LIMIT ?", (level.upper(), limit))
        return c.db.query("SELECT * FROM logs ORDER BY id DESC LIMIT ?", (limit,))

    @app.get("/api/audit")
    async def audit(request: Request, limit: int = 300):
        return C(request).db.query("SELECT * FROM audit_log ORDER BY id DESC LIMIT ?", (limit,))

    @app.get("/api/connection/events")
    async def conn_events(request: Request, limit: int = 100):
        return C(request).db.query("SELECT * FROM connection_events ORDER BY id DESC LIMIT ?", (limit,))

    return app


def _validate_strategy_config(cfg: dict) -> None:
    unknown = [s for s in cfg.get("strategies") or [] if s not in STRATEGY_CLASSES]
    if unknown:
        raise ValueError(f"Unknown strategies: {unknown}")


def _recent_signals(c: AppContext, limit: int, mode: str | None = None) -> list[dict]:
    if mode:
        rows = c.db.query("SELECT * FROM signals WHERE mode=? ORDER BY id DESC LIMIT ?", (mode, limit))
    else:
        rows = c.db.query("SELECT * FROM signals ORDER BY id DESC LIMIT ?", (limit,))
    for r in rows:
        r["explanation"] = json.loads(r["explanation"])
    return rows


def _performance(c: AppContext) -> dict:
    import pandas as pd

    closed = sorted(c.db.closed_trades(5000), key=lambda t: t["exit_ts"])
    trades = [{"pnl": t["pnl"] or 0.0, "entry_ts": t["entry_ts"] * 1000, "exit_ts": t["exit_ts"] * 1000,
               "fees": t["fees"] or 0.0, "planned_rr": (abs(t["tp_price"] - t["entry_price"]) / abs(t["entry_price"] - t["stop_price"])
                                                        if t["tp_price"] and t["stop_price"] and t["entry_price"] != t["stop_price"] else None)}
              for t in closed]
    base = c.bot.equity or 0.0
    realized = sum(t["pnl"] for t in trades)
    start_equity = (base - realized) if base else 10_000.0
    eq, pts = start_equity, []
    for t in trades:
        eq += t["pnl"]
        pts.append({"ts": t["exit_ts"], "equity": eq})
    curve = pd.DataFrame(pts) if pts else pd.DataFrame(columns=["ts", "equity"])
    metrics = compute_metrics(trades, curve, start_equity)
    today = dt.datetime.now(dt.timezone.utc).date()
    daily = sum(t["pnl"] for t in trades if dt.datetime.fromtimestamp(t["exit_ts"] / 1000, dt.timezone.utc).date() == today)
    by_strategy: dict[str, dict] = {}
    for t in closed:
        s = by_strategy.setdefault(t["strategy"] or "manual", {"trades": 0, "pnl": 0.0, "wins": 0})
        s["trades"] += 1
        s["pnl"] += t["pnl"] or 0
        s["wins"] += 1 if (t["pnl"] or 0) > 0 else 0
    return {"metrics": metrics, "equity_curve": pts, "daily_pnl": daily, "by_strategy": by_strategy,
            "source": "closed DEMO trades recorded from Binance fills"}


__all__ = ["create_app", "Any"]
