import json
import time

import pytest
from fastapi.testclient import TestClient

from bamt.api.app import CONFIRM_PHRASE, create_app
from bamt.bot.engine import EMERGENCY, RUNNING, STOPPED, BotConfig, client_order_id
from bamt.marketdata.live import SymbolState
from bamt.services import AppContext
from bamt.strategies.base import LONG, Condition, Decision
from tests.fakes import DEMO_KEY, DEMO_SECRET, make_klines


class FakeMarket:
    def __init__(self, client, cb):
        self.client, self.cb = client, cb
        self.symbols, self.running, self.interval = {}, False, "5m"

    async def start(self, symbols, interval):
        self.interval = interval
        for s in symbols:
            st = SymbolState(s, interval)
            now = int(time.time() * 1000) // 300000 * 300000
            st.bars = [{"open_time": k[0], "open": float(k[1]), "high": float(k[2]), "low": float(k[3]),
                        "close": float(k[4]), "volume": float(k[5]), "close_time": k[6], "taker_buy_volume": float(k[9]),
                        "trades": 1} for k in make_klines(400, now - 401 * 300000, 300000)]
            self.symbols[s] = st
        self.running = True

    async def stop(self):
        self.running = False

    def data_age_s(self, symbol=None):
        return 1.0

    def status(self):
        return {"running": self.running}


@pytest.fixture
async def ctx(settings, fake):
    c = AppContext(settings, transport=fake.transport(), market_factory=lambda cl, cb: FakeMarket(cl, cb),
                   configure_logging=False)
    await c.startup()
    yield c
    await c.shutdown()


async def connect(ctx):
    return await ctx.conn.save_and_verify(DEMO_KEY, DEMO_SECRET)


# ----------------------------------------------------------------- credentials
async def test_credentials_encrypted_at_rest_and_masked(ctx, settings):
    status = await connect(ctx)
    assert status["connected"] and status["api_key_masked"] and DEMO_SECRET not in json.dumps(status)
    raw = settings.db_path.read_bytes() + b"".join(p.read_bytes() for p in settings.db_path.parent.glob("*-wal"))
    assert DEMO_SECRET.encode() not in raw and DEMO_KEY.encode() not in raw
    assert settings.key_file.exists() and settings.key_file.parent != settings.db_path.parent


async def test_production_or_invalid_keys_rejected_and_not_stored(ctx):
    with pytest.raises(PermissionError):
        await ctx.conn.save_and_verify("Z" * 64, "Y" * 64)
    assert ctx.db.load_credentials() is None


async def test_credentials_reload_after_restart(settings, fake):
    c1 = AppContext(settings, transport=fake.transport(), configure_logging=False)
    await c1.conn.save_and_verify(DEMO_KEY, DEMO_SECRET)
    await c1.shutdown()
    c2 = AppContext(settings, transport=fake.transport(), configure_logging=False)
    await c2.startup()
    assert c2.conn.client is not None and c2.conn.status()["connected"]
    await c2.shutdown()


async def test_disconnect_deletes_credentials(ctx):
    await connect(ctx)
    await ctx.conn.disconnect()
    assert ctx.db.load_credentials() is None and ctx.conn.client is None
    assert ctx.db.query("SELECT action FROM audit_log WHERE action='credentials_deleted'")


# ----------------------------------------------------------------- bot
def _decision(stop=29_000.0, tp=32_000.0):
    return Decision("va_reversal", LONG, 123, entry_ref=30_000.0, stop=stop, take_profit=tp,
                    conditions=[Condition("x", True, "fixture")])


async def test_preflight_requires_explicit_demo_trading_enable(ctx):
    await connect(ctx)
    ctx.bot.update_config({"symbols": ["BTCUSDT"], "mode": "demo_orders", "strategies": ["va_reversal"]})
    pf = await ctx.bot.preflight()
    failed = {c["name"] for c in pf["checks"] if not c["passed"]}
    assert failed == {"demo_trading_explicitly_enabled"}
    ctx.db.set_setting("demo_trading_enabled", True)
    assert (await ctx.bot.preflight())["ok"]


async def test_preflight_fails_without_connection_and_in_hedge_mode(ctx, fake):
    pf = await ctx.bot.preflight()
    assert not pf["ok"] and any(c["name"] == "credentials_present" and not c["passed"] for c in pf["checks"])
    await connect(ctx)
    fake.dual_side = True
    pf = await ctx.bot.preflight()
    assert any(c["name"] == "one_way_position_mode" and not c["passed"] for c in pf["checks"])


async def test_start_pause_resume_stop(ctx):
    await connect(ctx)
    res = await ctx.bot.start()
    assert res["started"] and ctx.bot.state == RUNNING
    await ctx.bot.pause()
    await ctx.bot.resume()
    with pytest.raises(RuntimeError):
        ctx.bot.update_config({"symbols": ["ETHUSDT"]})
    await ctx.bot.stop()
    assert ctx.bot.state == STOPPED


async def test_signals_only_bar_close_records_explained_decision(ctx, fake):
    await connect(ctx)
    await ctx.bot.start()
    exp = await ctx.bot.on_bar_close("BTCUSDT")
    assert exp["headline"] in ("WHY LONG?", "WHY SHORT?", "WHY NO TRADE?") and exp["strategies"]
    rows = ctx.db.query("SELECT * FROM signals")
    assert len(rows) == 1 and json.loads(rows[0]["explanation"])["reasons"]
    assert await ctx.bot.on_bar_close("BTCUSDT") is None  # duplicate bar suppressed
    assert not fake.orders  # signals-only never trades
    await ctx.bot.stop()


async def test_execute_entry_places_market_and_exchange_side_protection(ctx, fake):
    await connect(ctx)
    await ctx.bot.preflight()
    out = await ctx.bot.execute_entry("BTCUSDT", _decision(), "BUY", 0.05, 123, {})
    assert out["status"] == "FILLED" and out["executed_qty"] == pytest.approx(0.05)
    kinds = sorted(o["type"] for o in fake.algo.values())
    assert kinds == ["STOP_MARKET", "TAKE_PROFIT_MARKET"]
    assert all(o["closePosition"] == "true" for o in fake.algo.values())
    assert ctx.db.open_trades()[0]["qty"] == pytest.approx(0.05)
    # same signal again -> duplicate suppressed, no second order
    again = await ctx.bot.execute_entry("BTCUSDT", _decision(), "BUY", 0.05, 123, {})
    assert again["status"] == "DUPLICATE_SUPPRESSED"
    assert sum(1 for o in fake.orders.values() if o["type"] == "MARKET") == 1


async def test_partial_fill_uses_executed_qty(ctx, fake):
    await connect(ctx)
    await ctx.bot.preflight()
    fake.partial_fill_ratio = 0.4
    out = await ctx.bot.execute_entry("BTCUSDT", _decision(), "BUY", 0.05, 124, {})
    assert out["executed_qty"] == pytest.approx(0.02)
    assert ctx.db.open_trades()[0]["qty"] == pytest.approx(0.02)


async def test_rejected_order_is_recorded(ctx, fake):
    await connect(ctx)
    fake.fail_next("POST", "/fapi/v1/order", (400, -2019, "Margin is insufficient."))
    out = await ctx.bot.execute_entry("BTCUSDT", _decision(), "BUY", 0.05, 125, {})
    assert out["status"] == "REJECTED" and out["code"] == -2019
    assert ctx.db.get_order(client_order_id("BTCUSDT", "va_reversal", 125, "BUY"))["status"] == "REJECTED"
    assert not ctx.db.open_trades()


async def test_stop_placement_failure_flattens(ctx, fake):
    await connect(ctx)
    await ctx.bot.preflight()
    fake.fail_next("POST", "/fapi/v1/algoOrder", (400, -2021, "Order would immediately trigger."))
    out = await ctx.bot.execute_entry("BTCUSDT", _decision(), "BUY", 0.05, 126, {})
    assert out["status"] == "FLATTENED_UNPROTECTED"
    assert fake.positions["BTCUSDT"]["amt"] == 0
    assert ctx.db.query("SELECT * FROM risk_events WHERE event='unprotected_position'")


async def test_reconcile_records_stop_out_from_exchange_fills(ctx, fake):
    await connect(ctx)
    await ctx.bot.preflight()
    await ctx.bot.execute_entry("BTCUSDT", _decision(), "BUY", 0.05, 127, {})
    fake.trigger("BTCUSDT", 28_900.0)  # stop fires on the exchange
    res = await ctx.bot.reconcile()
    assert res["closed"]
    [t] = ctx.db.closed_trades()
    assert t["exit_reason"] == "stop_loss" and t["pnl"] < 0
    assert ctx.risk.state.consecutive_losses == 1
    assert all(o["status"] != "NEW" for o in fake.algo.values())  # orphaned TP cancelled


async def test_reconcile_rearms_missing_stop(ctx, fake):
    await connect(ctx)
    await ctx.bot.preflight()
    await ctx.bot.execute_entry("BTCUSDT", _decision(), "BUY", 0.05, 128, {})
    for o in fake.algo.values():
        o["status"] = "CANCELED"  # someone cancelled the protection
    await ctx.bot.reconcile()
    assert any(o["status"] == "NEW" and o["type"] == "STOP_MARKET" for o in fake.algo.values())


async def test_emergency_stop_flattens_and_blocks(ctx, fake):
    await connect(ctx)
    await ctx.bot.start()
    await ctx.bot.execute_entry("BTCUSDT", _decision(), "BUY", 0.05, 129, {})
    res = await ctx.bot.emergency_stop("test")
    assert ctx.bot.state == EMERGENCY and res["flattened"][0]["flat"]
    assert fake.positions["BTCUSDT"]["amt"] == 0
    rc = ctx.risk.check_entry(equity=10_000, side="BUY", entry=30_000, stop=29_000, take_profit=32_000,
                              open_positions=[], symbol="BTCUSDT")
    assert not rc.approved
    with pytest.raises(RuntimeError):
        await ctx.bot.start()
    await ctx.bot.clear_emergency()
    assert ctx.bot.state == STOPPED


async def test_unknown_order_status_triggers_emergency(ctx, fake):
    await connect(ctx)
    await ctx.bot.preflight()
    fake.fail_next("POST", "/fapi/v1/order", "network")
    for _ in range(3):
        fake.fail_next("GET", "/fapi/v1/order", "network")
        fake.fail_next("GET", "/fapi/v1/order", "network")
        fake.fail_next("GET", "/fapi/v1/order", "network")
    out = await ctx.bot.execute_entry("BTCUSDT", _decision(), "BUY", 0.05, 130, {})
    assert out["status"] == "UNKNOWN" and ctx.bot.state == EMERGENCY


def test_client_order_id_deterministic_and_valid():
    a = client_order_id("BTCUSDT", "va_reversal", 1, "BUY")
    assert a == client_order_id("BTCUSDT", "va_reversal", 1, "BUY") and len(a) <= 36
    assert a != client_order_id("BTCUSDT", "va_reversal", 2, "BUY")


def test_bot_config_validation():
    with pytest.raises(ValueError):
        BotConfig.from_dict({"mode": "live"})
    with pytest.raises(ValueError):
        BotConfig.from_dict({"strategies": ["nope"]})
    with pytest.raises(ValueError):
        BotConfig.from_dict({"symbols": ["btc usdt"]})


# ----------------------------------------------------------------- HTTP API
@pytest.fixture
def api(settings, fake):
    c = AppContext(settings, transport=fake.transport(), market_factory=lambda cl, cb: FakeMarket(cl, cb),
                   configure_logging=False)
    with TestClient(create_app(ctx=c)) as client:
        yield client


def test_api_health_and_demo_badge(api):
    r = api.get("/api/health").json()
    assert r["demo_only"] is True and r["rest_base"] == "https://demo-fapi.binance.com"


def test_api_credentials_never_returned(api):
    r = api.post("/api/connection/credentials", json={"api_key": DEMO_KEY, "api_secret": DEMO_SECRET})
    assert r.status_code == 200
    for path in ("/api/connection", "/api/overview", "/api/settings", "/api/logs", "/api/audit", "/api/connection/events"):
        body = api.get(path).text
        assert DEMO_SECRET not in body and DEMO_KEY not in body, path
    bad = api.post("/api/connection/credentials", json={"api_key": "Z" * 64, "api_secret": "Y" * 64})
    assert bad.status_code == 401
    assert api.delete("/api/connection").json()["credentials_deleted"]


def test_api_demo_trading_requires_phrase(api):
    assert api.post("/api/settings/demo-trading", json={"enabled": True, "confirm": "yes"}).status_code == 400
    ok = api.post("/api/settings/demo-trading", json={"enabled": True, "confirm": CONFIRM_PHRASE})
    assert ok.json()["demo_trading_enabled"] is True


def test_api_risk_validation_and_size_calc(api):
    assert api.put("/api/risk/config", json={"max_leverage": 50}).status_code == 400
    assert api.put("/api/risk/config", json={"require_stop_loss": False}).status_code == 400
    assert api.put("/api/risk/config", json={"risk_per_trade_pct": 0.25}).json()["risk_per_trade_pct"] == 0.25
    r = api.post("/api/risk/position-size", json={"equity": 10000, "entry": 30000, "stop": 29700, "symbol": "BTCUSDT"}).json()
    assert r["ok"] and r["qty"] == pytest.approx(0.083)


def test_api_analysis_and_strategies(api):
    a = api.get("/api/analysis?symbol=BTCUSDT&interval=5m&limit=600")
    assert a.status_code == 200, a.text
    body = a.json()
    for k in ("candles", "overlays", "levels", "regime", "absorption", "decision", "tpo", "current_profile"):
        assert k in body
    assert body["decision"]["headline"].startswith("WHY")
    s = api.get("/api/strategies").json()
    assert len(s["strategies"]) == 8


def test_api_backtest_flow(api, fake):
    now = int(time.time() * 1000) // 900000 * 900000
    fake.klines_override = make_klines(1400, now - 1401 * 900000, 900000)
    d = api.post("/api/data/download", json={"symbol": "BTCUSDT", "interval": "15m", "days": 20, "include_funding": False})
    assert d.status_code == 200 and d.json()["bars"] > 1000
    r = api.post("/api/backtests", json={"symbols": ["BTCUSDT"], "interval": "15m", "strategies": ["va_reversal", "failed_auction"]})
    bt = r.json()["id"]
    for _ in range(200):
        got = api.get(f"/api/backtests/{bt}").json()
        if got["status"] != "running":
            break
        time.sleep(0.05)
    assert got["status"] == "done", got.get("error")
    assert "splits" in got["result"] and api.get(f"/api/backtests/{bt}/trades.csv").status_code == 200


def test_api_bot_controls(api):
    api.post("/api/connection/credentials", json={"api_key": DEMO_KEY, "api_secret": DEMO_SECRET})
    assert api.post("/api/bot/preflight").json()["ok"]
    assert api.post("/api/bot/start").json()["started"]
    assert api.post("/api/bot/pause").json()["state"] == "PAUSED"
    assert api.post("/api/bot/resume").json()["state"] == "RUNNING"
    assert api.post("/api/bot/emergency-stop").json()["entries_blocked"]
    assert api.post("/api/bot/start").status_code == 409
    assert api.post("/api/bot/clear-emergency").json()["state"] == "STOPPED"


def test_api_footprint_falls_back_to_rest_when_live_stream_has_no_bars(api, fake):
    """Regression: /api/footprint returned 500 while the bot ran but the live stream had no footprint bars yet."""
    api.post("/api/connection/credentials", json={"api_key": DEMO_KEY, "api_secret": DEMO_SECRET})
    assert api.post("/api/bot/start").json()["started"]
    r = api.get("/api/footprint?symbol=BTCUSDT&interval=1m&bars=5")
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["source"].startswith("demo REST /fapi/v1/aggTrades")
    assert 0 < len(body["bars"]) <= 5 and body["bucket"] > 0
    api.post("/api/bot/stop")


def test_api_footprint_without_trades_is_client_error_not_500(api, fake):
    fake.agg_trades_enabled = False
    r = api.get("/api/footprint?symbol=BTCUSDT")
    assert r.status_code == 400 and "No aggTrades" in r.json()["detail"]
