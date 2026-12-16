"""Automated DEMO trading bot.

States: STOPPED -> STARTING -> RUNNING <-> PAUSED, and EMERGENCY_STOPPED (latched until
the user clears it). DEGRADED is reported while RUNNING when data or the exchange
connection is unhealthy: entries are blocked, exchange-side stops keep protecting positions.

Per closed bar (RUNNING only for entries):
    features -> regime -> strategies -> combiner -> explanation stored -> risk check ->
    size -> idempotent MARKET order -> verify Binance response -> exchange-side
    STOP_MARKET + TAKE_PROFIT_MARKET (closePosition) -> record trade.
A monitor loop reconciles positions/orders with Binance every few seconds, records
closed trades from Binance's own fills, re-arms missing stops (or flattens), and
enforces time stops and invalidation exits.

Modes:
    signals_only  forward-test: decisions are recorded, no orders are sent.
    demo_orders   orders go to the Binance DEMO account; requires the user to have
                  explicitly enabled demo trading in Settings.
"""

from __future__ import annotations

import asyncio
import hashlib
import logging
import time
from dataclasses import asdict, dataclass, field

import pandas as pd

from ..binance.errors import BinanceAPIError, BinanceError, BinanceUnknownExecutionStatus
from ..config import DEMO_ONLY
from ..db import Database
from ..marketdata.live import MarketDataService
from ..pipeline import FeatureConfig, build_features
from ..risk import RiskConfig, RiskManager
from ..strategies.base import LONG
from ..strategies.combiner import CombinerConfig, combine
from ..strategies.library import STRATEGY_CLASSES, build_strategies
from .connection import ConnectionManager, account_summary

log = logging.getLogger("bamt.bot")

STOPPED, STARTING, RUNNING, PAUSED, EMERGENCY = "STOPPED", "STARTING", "RUNNING", "PAUSED", "EMERGENCY_STOPPED"


@dataclass
class BotConfig:
    symbols: list[str] = field(default_factory=lambda: ["BTCUSDT"])
    interval: str = "5m"
    mode: str = "signals_only"  # signals_only | demo_orders
    strategies: list[str] = field(default_factory=lambda: ["va_reversal", "poc_rejection", "failed_auction"])
    strategy_params: dict = field(default_factory=dict)
    combiner: dict = field(default_factory=dict)
    features: dict = field(default_factory=dict)
    monitor_interval_s: float = 5.0

    def validate(self) -> "BotConfig":
        if not self.symbols or len(self.symbols) > 5:
            raise ValueError("Configure 1-5 symbols.")
        for s in self.symbols:
            if not s.isalnum() or not s.isupper():
                raise ValueError(f"Invalid symbol {s!r}")
        if self.mode not in ("signals_only", "demo_orders"):
            raise ValueError("mode must be signals_only or demo_orders")
        unknown = [s for s in self.strategies if s not in STRATEGY_CLASSES]
        if unknown:
            raise ValueError(f"Unknown strategies: {unknown}")
        if not self.strategies:
            raise ValueError("Select at least one strategy.")
        return self

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict | None) -> "BotConfig":
        known = set(cls.__dataclass_fields__)
        return cls(**{k: v for k, v in (d or {}).items() if k in known}).validate()


def client_order_id(*parts: object, prefix: str = "bamt") -> str:
    digest = hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:26]
    return f"{prefix}-{digest}"[:36]


class BotEngine:
    def __init__(self, db: Database, conn: ConnectionManager, risk: RiskManager, ws_base: str,
                 market_factory=None):
        self.db = db
        self.conn = conn
        self.risk = risk
        self.ws_base = ws_base
        self.market_factory = market_factory or (lambda client, cb: MarketDataService(client, ws_base, cb))
        self.cfg = BotConfig.from_dict(db.get_setting("bot_config"))
        self.state = STOPPED
        self.market: MarketDataService | None = None
        self.filters: dict[str, dict] = {}
        self.last_decisions: dict[str, dict] = {}
        self.latest_signals: list[dict] = []
        self.equity: float | None = None
        self.account: dict | None = None
        self.positions: list[dict] = []
        self.last_preflight: dict | None = None
        self._monitor_task: asyncio.Task | None = None
        self._lock = asyncio.Lock()
        self._processed_bars: set[tuple[str, int]] = set()
        self.degraded_reason: str | None = None
        if self.risk.state.emergency_stop:
            self.state = EMERGENCY

    # ------------------------------------------------------------------ helpers
    def log(self, level: str, msg: str) -> None:
        getattr(log, level.lower(), log.info)(msg)
        self.db.log(level, "bot", msg)

    @property
    def client(self):
        return self.conn.client

    def demo_trading_enabled(self) -> bool:
        return bool(self.db.get_setting("demo_trading_enabled", False))

    def status(self) -> dict:
        return {
            "state": self.state, "demo_only": DEMO_ONLY, "mode": self.cfg.mode, "config": self.cfg.to_dict(),
            "demo_trading_enabled": self.demo_trading_enabled(), "degraded_reason": self.degraded_reason,
            "equity": self.equity, "positions": self.positions, "last_preflight": self.last_preflight,
            "latest_signals": self.latest_signals[-20:], "risk": self.risk.state.to_dict(),
            "market": self.market.status() if self.market else None,
        }

    def update_config(self, d: dict) -> BotConfig:
        if self.state in (RUNNING, PAUSED, STARTING):
            raise RuntimeError("Stop the bot before changing its configuration.")
        self.cfg = BotConfig.from_dict(d)
        self.db.set_setting("bot_config", self.cfg.to_dict())
        self.db.audit("bot_config_updated", self.cfg.to_dict())
        return self.cfg

    # ------------------------------------------------------------------ preflight
    async def preflight(self) -> dict:
        checks: list[dict] = []

        def add(name: str, ok: bool, detail: str) -> None:
            checks.append({"name": name, "passed": bool(ok), "detail": detail})

        add("demo_only_environment", DEMO_ONLY and "demo-fapi" in self.conn.settings.rest_base,
            self.conn.settings.rest_base)
        try:
            self.cfg.validate()
            add("bot_configuration", True, f"{self.cfg.symbols} {self.cfg.interval} {self.cfg.mode}")
        except ValueError as exc:
            add("bot_configuration", False, str(exc))
        add("strategies_selected", bool(self.cfg.strategies), ", ".join(self.cfg.strategies))
        try:
            self.risk.cfg.validate()
            add("risk_settings_valid", True, f"risk {self.risk.cfg.risk_per_trade_pct}%/trade, "
                                             f"max lev {self.risk.cfg.max_leverage}x")
        except ValueError as exc:
            add("risk_settings_valid", False, str(exc))
        add("emergency_stop_clear", not self.risk.state.emergency_stop, self.risk.state.emergency_reason or "clear")
        if self.cfg.mode == "demo_orders":
            add("demo_trading_explicitly_enabled", self.demo_trading_enabled(),
                "enable demo trading in Settings first" if not self.demo_trading_enabled() else "enabled")
        client = self.client
        add("credentials_present", client is not None, "saved & decrypted" if client else "connect on the Binance Connection page")
        if client is not None:
            try:
                await client.ping()
                await client.sync_time()
                acct = await client.account()
                summary = account_summary(acct)
                self.account = summary
                self.equity = summary.get("total_wallet_balance")
                add("demo_connection_and_api_permissions", True, "signed USER_DATA request succeeded")
                add("account_can_trade", bool(summary.get("can_trade", True)), f"canTrade={summary.get('can_trade')}")
                add("account_has_balance", (summary.get("available_balance") or 0) > 0,
                    f"available={summary.get('available_balance')}")
                mode = await client.position_mode()
                add("one_way_position_mode", not mode.get("dualSidePosition"),
                    "hedge mode is not supported; switch the demo account to one-way mode"
                    if mode.get("dualSidePosition") else "one-way")
                positions = [p for p in await client.position_risk() if float(p.get("positionAmt", 0)) != 0]
                add("position_limits", len(positions) <= self.risk.cfg.max_open_positions,
                    f"{len(positions)} open (max {self.risk.cfg.max_open_positions})")
                for sym in self.cfg.symbols:
                    try:
                        f = await client.symbol_filters(sym)
                        self.filters[sym] = f
                        add(f"symbol_{sym}", f.get("status") == "TRADING" and f.get("contract_type") == "PERPETUAL",
                            f"status={f.get('status')} contract={f.get('contract_type')} step={f.get('step_size')}")
                    except Exception as exc:
                        add(f"symbol_{sym}", False, str(exc))
            except BinanceError as exc:
                add("demo_connection_and_api_permissions", False, str(exc))
        if self.state in (STOPPED, STARTING):
            add("market_data_connection", True, "streams start with the bot and are verified before RUNNING")
        else:
            age = self.market.data_age_s() if self.market else None
            add("market_data_connection", age is not None and age < self.risk.cfg.max_data_staleness_s, f"age={age}")
        ok = all(c["passed"] for c in checks)
        self.last_preflight = {"ts": time.time(), "ok": ok, "checks": checks}
        return self.last_preflight

    # ------------------------------------------------------------------ controls
    async def start(self) -> dict:
        async with self._lock:
            if self.state in (RUNNING, PAUSED, STARTING):
                raise RuntimeError(f"Bot already {self.state}.")
            if self.state == EMERGENCY:
                raise RuntimeError("Emergency stop is latched. Clear it on the Risk page first.")
            self.state = STARTING
            pf = await self.preflight()
            if not pf["ok"]:
                self.state = STOPPED
                failed = [c["name"] for c in pf["checks"] if not c["passed"]]
                self.log("WARNING", f"Preflight failed: {failed}")
                return {"started": False, "preflight": pf}
            if self.cfg.mode == "demo_orders":
                for sym in self.cfg.symbols:
                    try:  # set (never raise automatically) the configured leverage
                        await self.client.change_leverage(sym, self.risk.cfg.max_leverage)
                    except BinanceAPIError as exc:
                        self.log("WARNING", f"Leverage set failed for {sym}: {exc.message}")
            self.market = self.market_factory(self.client, self.on_bar_close)
            try:
                await self.market.start(self.cfg.symbols, self.cfg.interval)
            except Exception as exc:
                self.state = STOPPED
                self.log("ERROR", f"Market data failed to start: {exc}")
                return {"started": False, "error": str(exc), "preflight": pf}
            short = {s: len(st.bars) for s, st in self.market.symbols.items() if len(st.bars) < 100}
            if short or set(self.market.symbols) != set(self.cfg.symbols):
                await self.market.stop()
                self.state = STOPPED
                msg = f"Market data verification failed: insufficient history {short or 'missing symbols'}"
                pf["checks"].append({"name": "market_data_connection", "passed": False, "detail": msg})
                pf["ok"] = False
                self.log("ERROR", msg)
                return {"started": False, "error": msg, "preflight": pf}
            pf["checks"].append({"name": "market_data_history", "passed": True,
                                 "detail": {s: len(st.bars) for s, st in self.market.symbols.items()}})
            self.state = RUNNING
            self._monitor_task = asyncio.create_task(self._monitor_loop())
            self.db.audit("bot_started", self.cfg.to_dict())
            self.log("INFO", f"Bot started in {self.cfg.mode} mode for {self.cfg.symbols} {self.cfg.interval}")
            return {"started": True, "preflight": pf}

    async def pause(self) -> None:
        if self.state != RUNNING:
            raise RuntimeError("Bot is not running.")
        self.state = PAUSED
        self.db.audit("bot_paused")
        self.log("INFO", "Bot paused: no new entries; open positions still managed.")

    async def resume(self) -> None:
        if self.state != PAUSED:
            raise RuntimeError("Bot is not paused.")
        self.state = RUNNING
        self.db.audit("bot_resumed")
        self.log("INFO", "Bot resumed.")

    async def stop(self) -> None:
        if self._monitor_task:
            self._monitor_task.cancel()
            self._monitor_task = None
        if self.market:
            await self.market.stop()
        if self.state != EMERGENCY:
            self.state = STOPPED
        self.db.audit("bot_stopped")
        self.log("INFO", "Bot stopped. Exchange-side stop-loss/take-profit orders remain on open demo positions.")

    async def emergency_stop(self, reason: str = "manual emergency stop") -> dict:
        self.risk.emergency_stop(reason)
        self.db.risk_event("emergency_stop", "critical", {"reason": reason})
        self.db.set_setting("risk_state", self.risk.state.to_dict())
        prev_state = self.state
        self.state = EMERGENCY
        self.db.audit("emergency_stop", {"reason": reason, "previous_state": prev_state})
        result = {"entries_blocked": True, "flattened": [], "errors": []}
        if self.client is None:
            result["errors"].append("no exchange connection; positions could not be managed")
            return result
        symbols = set(self.cfg.symbols) | {t["symbol"] for t in self.db.open_trades()}
        if self.risk.cfg.flatten_on_emergency:
            # flatten_symbol closes with reduce-only MARKET orders, then cancels SL/TP orders.
            result["flattened"] = await self.flatten_all(symbols, reason="emergency_stop")
        else:
            result["note"] = "positions kept with exchange-side protective orders (flatten_on_emergency=false)"
        self.log("CRITICAL", f"EMERGENCY STOP: {reason}; result={result}")
        return result

    async def clear_emergency(self) -> None:
        self.risk.clear_emergency()
        self.db.set_setting("risk_state", self.risk.state.to_dict())
        if self.state == EMERGENCY:
            self.state = STOPPED
        self.db.audit("emergency_cleared")

    # ------------------------------------------------------------------ bar handling
    async def on_bar_close(self, symbol: str) -> dict | None:
        if self.state not in (RUNNING, PAUSED) or self.market is None:
            return None
        st = self.market.symbols.get(symbol)
        if st is None or len(st.bars) < 100:
            return None
        bars = st.frame()
        bar_time = int(bars["open_time"].iloc[-1])
        if (symbol, bar_time) in self._processed_bars:
            return None  # duplicate bar-close event (e.g. after reconnect)
        self._processed_bars.add((symbol, bar_time))
        fcfg = FeatureConfig.from_dict(self.cfg.features)
        df, _ = build_features(bars, fcfg, self.cfg.interval, book=st.book_frame())
        i = len(df) - 1
        await self._manage_open_trades(symbol, df, i)
        strategies = build_strategies(self.cfg.strategy_params, self.cfg.strategies)
        strategies = [s for s in strategies if not self._in_cooldown(symbol, s.key, bar_time, s.params.cooldown_bars)]
        cd = combine(strategies, df, i, CombinerConfig(**self.cfg.combiner) if self.cfg.combiner else None)
        explanation = cd.to_dict()
        explanation["symbol"] = symbol
        explanation["close"] = float(df["close"].iloc[-1])
        record = {"ts": time.time(), "symbol": symbol, "decision": cd.action, "explanation": explanation}
        if cd.chosen is not None:
            d = cd.chosen
            side = "BUY" if d.action == LONG else "SELL"
            self.equity = await self._equity()
            age = self.market.data_age_s(symbol)
            rc = self.risk.check_entry(
                equity=self.equity or 0.0, side=side, entry=d.entry_ref, stop=d.stop, take_profit=d.take_profit,
                open_positions=[{"symbol": p["symbol"], "qty": p["qty"]} for p in self.positions],
                symbol=symbol, filters=self.filters.get(symbol), regime=cd.regime, data_age_s=age,
                api_failures=self.client.consecutive_failures if self.client else 99)
            explanation["risk"] = rc.to_dict()
            if self.state == PAUSED:
                record["decision"] = "NO_TRADE"
                explanation["reasons"].append("Bot is paused: signal recorded, no order placed.")
            elif not rc.approved:
                record["decision"] = "NO_TRADE"
                explanation["reasons"].append("Risk engine rejected: " + "; ".join(rc.reasons))
                self.db.risk_event("entry_rejected", "info", {"symbol": symbol, "reasons": rc.reasons})
            elif self.cfg.mode == "signals_only":
                explanation["reasons"].append("Signals-only (forward test) mode: no order placed.")
            else:
                explanation["execution"] = await self.execute_entry(symbol, d, side, rc.size.qty, bar_time, explanation)
        self.db.record_signal(symbol, cd.chosen.strategy if cd.chosen else None, record["decision"],
                              cd.chosen.side if cd.chosen else None, explanation, self.cfg.mode)
        self.latest_signals.append(record)
        self.latest_signals = self.latest_signals[-200:]
        self.last_decisions[symbol] = explanation
        return explanation

    def _in_cooldown(self, symbol: str, strategy: str, bar_time: int, cooldown_bars: int) -> bool:
        from ..marketdata.bars import INTERVAL_MS

        rows = self.db.query("SELECT MAX(COALESCE(exit_ts, entry_ts)) AS t FROM trades WHERE symbol=? AND strategy=?",
                             (symbol, strategy))
        last = rows[0]["t"] if rows else None
        if not last:
            return False
        return bar_time / 1000 - last < cooldown_bars * INTERVAL_MS[self.cfg.interval] / 1000

    async def _equity(self) -> float | None:
        try:
            acct = await self.client.account()
            self.account = account_summary(acct)
            return self.account.get("total_wallet_balance")
        except BinanceError as exc:
            self.log("WARNING", f"Equity refresh failed: {exc}")
            return self.equity

    # ------------------------------------------------------------------ execution
    async def execute_entry(self, symbol: str, d, side: str, qty: float, bar_time: int, explanation: dict) -> dict:
        cid = client_order_id(symbol, d.strategy, bar_time, side)
        if not self.db.insert_order_intent(cid, symbol, side, "MARKET", "entry", qty, None):
            self.log("WARNING", f"Duplicate entry suppressed for {cid}")
            return {"status": "DUPLICATE_SUPPRESSED", "client_order_id": cid}
        try:
            resp = await self.client.new_order(symbol=symbol, side=side, type="MARKET", quantity=qty,
                                               client_order_id=cid)
        except BinanceUnknownExecutionStatus as exc:
            self.db.update_order(cid, status="UNKNOWN", response={"error": str(exc)})
            await self.emergency_stop(f"order status unknown for {cid}; manual review required")
            return {"status": "UNKNOWN", "client_order_id": cid}
        except BinanceAPIError as exc:
            self.db.update_order(cid, status="REJECTED", response={"code": exc.code, "msg": exc.message})
            self.db.risk_event("order_rejected", "warning", {"cid": cid, "code": exc.code, "msg": exc.message})
            self.log("WARNING", f"Entry rejected by Binance: {exc.code} {exc.message}")
            return {"status": "REJECTED", "code": exc.code, "message": exc.message}
        resp = await self._await_fill(symbol, cid, resp)
        status = resp.get("status")
        executed = float(resp.get("executedQty") or 0)
        avg = float(resp.get("avgPrice") or 0) or None
        self.db.update_order(cid, status=status, exchange_order_id=str(resp.get("orderId")), executed_qty=executed,
                             avg_price=avg, response=resp)
        if status == "NOT_FOUND" or executed <= 0:
            self.log("WARNING", f"Entry {cid} not filled (status={status}).")
            return {"status": status, "client_order_id": cid, "executed_qty": executed}
        avg = avg or d.entry_ref
        # Stop must still be on the correct side after the actual fill.
        wrong = (side == "BUY" and d.stop >= avg) or (side == "SELL" and d.stop <= avg)
        prot = {"stop": None, "take_profit": None}
        exit_side = "SELL" if side == "BUY" else "BUY"
        if not wrong:
            try:
                prot["stop"] = await self.client.place_protective_order(
                    symbol=symbol, side=exit_side, kind="STOP_MARKET", trigger_price=self._px(symbol, d.stop),
                    client_id=client_order_id(cid, "sl", prefix="bamtsl"))
            except BinanceError as exc:
                prot["stop_error"] = str(exc)
        if wrong or prot["stop"] is None:
            reason = "fill beyond stop" if wrong else f"stop-loss placement failed: {prot.get('stop_error')}"
            self.db.risk_event("unprotected_position", "critical", {"symbol": symbol, "reason": reason})
            self.log("ERROR", f"{symbol}: {reason}; flattening immediately.")
            await self.flatten_symbol(symbol, reason="unprotected")
            return {"status": "FLATTENED_UNPROTECTED", "reason": reason, "client_order_id": cid}
        try:
            prot["take_profit"] = await self.client.place_protective_order(
                symbol=symbol, side=exit_side, kind="TAKE_PROFIT_MARKET", trigger_price=self._px(symbol, d.take_profit),
                client_id=client_order_id(cid, "tp", prefix="bamttp"))
        except BinanceError as exc:
            prot["take_profit_error"] = str(exc)
            self.log("WARNING", f"{symbol}: take-profit placement failed ({exc}); stop-loss is active.")
        trade_id = self.db.open_trade(symbol=symbol, strategy=d.strategy, side=d.action, qty=executed,
                                      entry_price=avg, stop_price=d.stop, tp_price=d.take_profit,
                                      entry_ts=time.time(), entry_client_order_id=cid, explanation=explanation)
        self.risk.record_entry()
        self.log("INFO", f"Opened {d.action} {executed} {symbol} @ {avg} (stop {d.stop}, tp {d.take_profit}) [{d.strategy}]")
        return {"status": status, "client_order_id": cid, "executed_qty": executed, "avg_price": avg,
                "trade_id": trade_id, "protective": {k: (v if not isinstance(v, dict) else
                                                         {"id": v.get("algoId") or v.get("orderId"), "via": v.get("_via")})
                                                     for k, v in prot.items()}}

    def _px(self, symbol: str, price: float) -> float:
        from ..binance.rest import round_price

        tick = self.filters.get(symbol, {}).get("tick_size") or 0
        return round_price(price, tick) if tick else price

    async def _await_fill(self, symbol: str, cid: str, resp: dict, attempts: int = 5) -> dict:
        for i in range(attempts):
            if resp.get("status") in ("FILLED", "PARTIALLY_FILLED", "EXPIRED", "CANCELED", "REJECTED", "NOT_FOUND"):
                if resp.get("status") != "PARTIALLY_FILLED" or i == attempts - 1:
                    return resp
            await asyncio.sleep(0.3 * (i + 1))
            try:
                resp = await self.client.query_order(symbol, cid)
            except BinanceError as exc:
                self.log("WARNING", f"query {cid} failed: {exc}")
        return resp

    async def flatten_symbol(self, symbol: str, reason: str) -> dict:
        positions = await self.client.position_risk(symbol)
        out = {"symbol": symbol, "closed_qty": 0.0}
        for p in positions:
            amt = float(p.get("positionAmt", 0))
            if amt == 0:
                continue
            cid = client_order_id(symbol, "flatten", reason, int(time.time()), prefix="bamtx")
            self.db.insert_order_intent(cid, symbol, "SELL" if amt > 0 else "BUY", "MARKET", f"flatten:{reason}", abs(amt), None)
            try:
                resp = await self.client.new_order(symbol=symbol, side="SELL" if amt > 0 else "BUY", type="MARKET",
                                                   quantity=abs(amt), reduce_only=True, client_order_id=cid)
                self.db.update_order(cid, status=resp.get("status"), executed_qty=float(resp.get("executedQty") or 0),
                                     avg_price=float(resp.get("avgPrice") or 0), response=resp)
                out["closed_qty"] += float(resp.get("executedQty") or 0)
            except BinanceError as exc:
                self.db.update_order(cid, status="ERROR", response={"error": str(exc)})
                out["error"] = str(exc)
        try:
            await self.client.cancel_all_protective(symbol)
        except BinanceError as exc:
            out["cancel_error"] = str(exc)
        remaining = [p for p in await self.client.position_risk(symbol) if float(p.get("positionAmt", 0)) != 0]
        out["flat"] = not remaining
        await self.reconcile()
        return out

    async def flatten_all(self, symbols, reason: str) -> list[dict]:
        out = []
        for s in symbols:
            try:
                out.append(await self.flatten_symbol(s, reason))
            except BinanceError as exc:
                out.append({"symbol": s, "error": str(exc)})
        return out

    # ------------------------------------------------------------------ monitoring + reconciliation
    async def _monitor_loop(self) -> None:
        while self.state in (RUNNING, PAUSED, EMERGENCY):
            try:
                await self.reconcile()
                self._check_health()
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                self.log("WARNING", f"monitor error: {exc}")
            await asyncio.sleep(self.cfg.monitor_interval_s)

    def _check_health(self) -> None:
        reasons = []
        if self.market:
            age = self.market.data_age_s()
            if age is None or age > self.risk.cfg.max_data_staleness_s:
                reasons.append(f"market data stale ({age if age is None else round(age, 1)}s)")
        if self.client and self.client.consecutive_failures >= self.risk.cfg.max_api_failures:
            reasons.append(f"{self.client.consecutive_failures} consecutive API failures")
        new = "; ".join(reasons) or None
        if new != self.degraded_reason:
            self.degraded_reason = new
            if new:
                self.db.risk_event("connection_degraded", "warning", {"reason": new})
                self.log("WARNING", f"DEGRADED: {new}. New entries blocked; exchange-side stops remain active.")

    async def reconcile(self) -> dict:
        """Synchronise local trade records with Binance positions and fills."""
        if self.client is None:
            return {}
        raw = await self.client.position_risk()
        self.positions = [{"symbol": p["symbol"], "qty": float(p["positionAmt"]),
                           "entry_price": float(p.get("entryPrice") or 0), "mark_price": float(p.get("markPrice") or 0),
                           "unrealized_pnl": float(p.get("unRealizedProfit") or p.get("unrealizedProfit") or 0),
                           "liquidation_price": float(p.get("liquidationPrice") or 0)}
                          for p in raw if float(p.get("positionAmt", 0)) != 0]
        live = {p["symbol"]: p for p in self.positions}
        closed = []
        for t in self.db.open_trades():
            if t["symbol"] in live:
                continue
            fills = await self.client.user_trades(t["symbol"], start_time=int(t["entry_ts"] * 1000) - 1000)
            exit_fills = [f for f in fills if f.get("side") != ("BUY" if t["side"] == "LONG" else "SELL")]
            realized = sum(float(f.get("realizedPnl", 0)) for f in exit_fills)
            fees = sum(float(f.get("commission", 0)) for f in fills if f.get("commissionAsset", "USDT") == "USDT")
            qty = sum(float(f["qty"]) for f in exit_fills) or 0
            exit_px = (sum(float(f["price"]) * float(f["qty"]) for f in exit_fills) / qty) if qty else None
            pnl = realized - fees
            reason = "exchange_exit"
            if exit_px is not None and t["stop_price"] is not None:
                if (t["side"] == "LONG" and exit_px <= t["stop_price"] * 1.001) or (t["side"] == "SHORT" and exit_px >= t["stop_price"] * 0.999):
                    reason = "stop_loss"
                elif t["tp_price"] and ((t["side"] == "LONG" and exit_px >= t["tp_price"] * 0.999) or (t["side"] == "SHORT" and exit_px <= t["tp_price"] * 1.001)):
                    reason = "take_profit"
            self.db.close_trade(t["id"], exit_price=exit_px, exit_ts=time.time(), pnl=pnl, fees=fees, exit_reason=reason)
            self.risk.record_trade_result(pnl)
            self.db.set_setting("risk_state", self.risk.state.to_dict())
            try:
                await self.client.cancel_all_protective(t["symbol"])  # remove the orphaned sibling order
            except BinanceError:
                pass
            closed.append(t["id"])
            self.log("INFO", f"Trade {t['id']} {t['symbol']} closed on exchange: pnl={pnl:.4f} ({reason})")
        # Positions with no protective stop: re-arm or flatten
        if self.state != EMERGENCY:
            for t in self.db.open_trades():
                if t["symbol"] in live:
                    await self._ensure_stop(t, live[t["symbol"]])
        return {"closed": closed, "positions": self.positions}

    async def _ensure_stop(self, trade: dict, pos: dict) -> None:
        algo = await self.client.open_algo_orders(trade["symbol"])
        classic = await self.client.open_orders(trade["symbol"])
        types = {o.get("orderType") or o.get("type") for o in algo} | {o.get("type") for o in classic}
        if "STOP_MARKET" in types or "STOP" in types:
            return
        exit_side = "SELL" if pos["qty"] > 0 else "BUY"
        try:
            await self.client.place_protective_order(
                symbol=trade["symbol"], side=exit_side, kind="STOP_MARKET",
                trigger_price=self._px(trade["symbol"], trade["stop_price"]),
                client_id=client_order_id(trade["entry_client_order_id"], "sl-rearm", int(time.time()), prefix="bamtsl"))
            self.db.risk_event("stop_rearmed", "warning", {"trade": trade["id"]})
        except BinanceError as exc:
            self.db.risk_event("stop_rearm_failed", "critical", {"trade": trade["id"], "error": str(exc)})
            await self.flatten_symbol(trade["symbol"], reason="stop_missing")

    async def _manage_open_trades(self, symbol: str, df: pd.DataFrame, i: int) -> None:
        from ..marketdata.bars import INTERVAL_MS

        for t in self.db.open_trades():
            if t["symbol"] != symbol:
                continue
            strat_cls = STRATEGY_CLASSES.get(t["strategy"])
            if not strat_cls:
                continue
            strat = build_strategies(self.cfg.strategy_params, [t["strategy"]])
            strat = strat[0] if strat else strat_cls()
            held_bars = (time.time() - t["entry_ts"]) / (INTERVAL_MS[self.cfg.interval] / 1000)
            reason = None
            if held_bars >= strat.params.max_holding_bars:
                reason = "max_holding_period"
            else:
                inv = strat.invalidated(df, i, t["side"], {"stop_ref": t["stop_price"],
                                                            "signal_low": t["stop_price"], "signal_high": t["stop_price"]})
                reason = f"invalidated: {inv}" if inv else None
            if reason and self.cfg.mode == "demo_orders":
                self.log("INFO", f"Closing trade {t['id']} {symbol}: {reason}")
                await self.flatten_symbol(symbol, reason=reason.split(":")[0])
