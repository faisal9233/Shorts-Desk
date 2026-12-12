"""Risk management, independent of the strategy engine.

The strategy proposes (side, entry, stop, target). The risk engine alone decides whether
the trade is allowed and how large it is. It never raises leverage or risk after
losses (no martingale), never adds to an existing position (no averaging down) and
blocks all new entries during an emergency stop, after loss limits, or while market
data / the exchange connection is unhealthy.
"""

from __future__ import annotations

import time
from dataclasses import asdict, dataclass, field, fields

from .binance.rest import round_step

# Hard ceilings: the UI cannot configure past these.
HARD_MAX_RISK_PCT = 2.0
HARD_MAX_LEVERAGE = 10
HARD_MAX_POSITIONS = 5


@dataclass
class RiskConfig:
    risk_per_trade_pct: float = 0.5
    max_leverage: int = 3
    max_open_positions: int = 1
    max_daily_loss_pct: float = 2.0
    max_drawdown_pct: float = 10.0
    max_consecutive_losses: int = 3
    max_trades_per_day: int = 6
    cooldown_after_loss_min: int = 30
    require_stop_loss: bool = True
    require_take_profit: bool = True
    min_risk_reward: float = 1.2
    max_notional_pct_of_equity: float = 100.0  # notional cap as % of equity (before leverage)
    max_data_staleness_s: int = 30
    max_api_failures: int = 3
    flatten_on_emergency: bool = True
    volatile_regime_risk_multiplier: float = 0.5

    def validate(self) -> "RiskConfig":
        errs = []
        if not 0 < self.risk_per_trade_pct <= HARD_MAX_RISK_PCT:
            errs.append(f"risk_per_trade_pct must be in (0, {HARD_MAX_RISK_PCT}]")
        if not 1 <= self.max_leverage <= HARD_MAX_LEVERAGE:
            errs.append(f"max_leverage must be in [1, {HARD_MAX_LEVERAGE}]")
        if not 1 <= self.max_open_positions <= HARD_MAX_POSITIONS:
            errs.append(f"max_open_positions must be in [1, {HARD_MAX_POSITIONS}]")
        if not 0 < self.max_daily_loss_pct <= 20:
            errs.append("max_daily_loss_pct must be in (0, 20]")
        if not 0 < self.max_drawdown_pct <= 50:
            errs.append("max_drawdown_pct must be in (0, 50]")
        if not 1 <= self.max_consecutive_losses <= 20:
            errs.append("max_consecutive_losses must be in [1, 20]")
        if not 1 <= self.max_trades_per_day <= 100:
            errs.append("max_trades_per_day must be in [1, 100]")
        if self.cooldown_after_loss_min < 0:
            errs.append("cooldown_after_loss_min must be >= 0")
        if not self.require_stop_loss:
            errs.append("require_stop_loss cannot be disabled for automated trading")
        if not 0 < self.volatile_regime_risk_multiplier <= 1:
            errs.append("volatile_regime_risk_multiplier must be in (0, 1] (risk may only be reduced)")
        if self.min_risk_reward < 0.5:
            errs.append("min_risk_reward must be >= 0.5")
        if errs:
            raise ValueError("; ".join(errs))
        return self

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict | None) -> "RiskConfig":
        names = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in (d or {}).items() if k in names}).validate()


@dataclass
class RiskState:
    equity_peak: float = 0.0
    day: str = ""
    day_start_equity: float = 0.0
    day_realized_pnl: float = 0.0
    trades_today: int = 0
    consecutive_losses: int = 0
    last_loss_ts: float | None = None
    emergency_stop: bool = False
    emergency_reason: str | None = None
    halted_reason: str | None = None
    events: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        d = asdict(self)
        d["events"] = self.events[-50:]
        return d


@dataclass
class SizeResult:
    ok: bool
    qty: float = 0.0
    notional: float = 0.0
    risk_amount: float = 0.0
    leverage_required: float = 0.0
    reasons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class RiskCheck:
    approved: bool
    reasons: list[str]
    checks: list[dict]
    size: SizeResult | None = None

    def to_dict(self) -> dict:
        return {"approved": self.approved, "reasons": self.reasons, "checks": self.checks,
                "size": self.size.to_dict() if self.size else None}


def position_size(equity: float, entry: float, stop: float, cfg: RiskConfig, filters: dict | None = None,
                  risk_multiplier: float = 1.0) -> SizeResult:
    """Fixed-fractional sizing: qty = (equity * risk%) / |entry - stop|, rounded DOWN to the step size,
    then capped by leverage and notional limits. Never rounds up (never exceeds the risk budget)."""
    filters = filters or {}
    res = SizeResult(ok=False)
    if equity <= 0:
        res.reasons.append("equity must be positive")
        return res
    dist = abs(entry - stop)
    if dist <= 0 or entry <= 0:
        res.reasons.append("stop distance must be positive")
        return res
    risk_multiplier = min(max(risk_multiplier, 0.0), 1.0)  # can only reduce risk
    risk_amount = equity * cfg.risk_per_trade_pct / 100.0 * risk_multiplier
    qty = risk_amount / dist
    max_notional = min(equity * cfg.max_leverage, equity * cfg.max_notional_pct_of_equity / 100.0 * cfg.max_leverage)
    if qty * entry > max_notional:
        qty = max_notional / entry
        res.reasons.append("size capped by leverage/notional limit")
    step = filters.get("market_step_size") or filters.get("step_size") or 0
    qty = round_step(qty, step) if step else qty
    max_qty = filters.get("market_max_qty") or float("inf")
    if qty > max_qty:
        qty = round_step(max_qty, step) if step else max_qty
    min_qty = filters.get("market_min_qty") or filters.get("min_qty") or 0
    min_notional = filters.get("min_notional") or 0
    res.qty = qty
    res.notional = qty * entry
    res.risk_amount = qty * dist
    res.leverage_required = res.notional / equity
    if qty <= 0 or qty < min_qty:
        res.reasons.append(f"quantity {qty} below exchange minimum {min_qty}")
        return res
    if res.notional < min_notional:
        res.reasons.append(f"notional {res.notional:.2f} below exchange minimum {min_notional}")
        return res
    res.ok = True
    return res


class RiskManager:
    def __init__(self, cfg: RiskConfig | None = None, state: RiskState | None = None):
        self.cfg = (cfg or RiskConfig()).validate()
        self.state = state or RiskState()

    # ---------------------------------------------------------------- lifecycle
    def roll_day(self, equity: float, now: float | None = None) -> None:
        day = time.strftime("%Y-%m-%d", time.gmtime(now or time.time()))
        if day != self.state.day:
            self.state.day = day
            self.state.day_start_equity = equity
            self.state.day_realized_pnl = 0.0
            self.state.trades_today = 0
            # The consecutive-loss pause lasts for the rest of the UTC day.
            self.state.consecutive_losses = 0
            if self.state.halted_reason and self.state.halted_reason.startswith("daily"):
                self.state.halted_reason = None
        self.state.equity_peak = max(self.state.equity_peak, equity)

    def record_trade_result(self, pnl: float, now: float | None = None) -> None:
        now = now or time.time()
        self.state.day_realized_pnl += pnl
        if pnl < 0:
            self.state.consecutive_losses += 1
            self.state.last_loss_ts = now
        else:
            self.state.consecutive_losses = 0
        self._event("trade_closed", {"pnl": pnl, "consecutive_losses": self.state.consecutive_losses}, now)

    def record_entry(self) -> None:
        self.state.trades_today += 1

    def emergency_stop(self, reason: str) -> None:
        self.state.emergency_stop = True
        self.state.emergency_reason = reason
        self._event("emergency_stop", {"reason": reason})

    def reset_halt(self) -> None:
        """Manual reset after a drawdown halt (explicit user action, audited by the caller)."""
        self.state.halted_reason = None
        self.state.consecutive_losses = 0
        self._event("halt_reset", {})

    def clear_emergency(self) -> None:
        self.state.emergency_stop = False
        self.state.emergency_reason = None
        self._event("emergency_cleared", {})

    def _event(self, name: str, detail: dict, now: float | None = None) -> None:
        self.state.events.append({"ts": now or time.time(), "event": name, "detail": detail})
        self.state.events = self.state.events[-500:]

    # ---------------------------------------------------------------- checks
    def check_entry(self, *, equity: float, side: str, entry: float, stop: float | None, take_profit: float | None,
                    open_positions: list[dict], symbol: str, filters: dict | None = None, regime: str | None = None,
                    data_age_s: float | None = None, api_failures: int = 0, now: float | None = None) -> RiskCheck:
        now = now or time.time()
        self.roll_day(equity, now)
        cfg, st = self.cfg, self.state
        checks: list[dict] = []

        def add(name: str, ok: bool, detail: str) -> None:
            checks.append({"name": name, "passed": bool(ok), "detail": detail})

        add("emergency_stop_inactive", not st.emergency_stop, st.emergency_reason or "inactive")
        add("not_halted", not st.halted_reason, st.halted_reason or "ok")
        add("stop_loss_present", stop is not None, f"stop={stop}")
        if cfg.require_take_profit:
            add("take_profit_present", take_profit is not None, f"tp={take_profit}")
        if stop is not None:
            ok_side = (side == "BUY" and stop < entry) or (side == "SELL" and stop > entry)
            add("stop_on_correct_side", ok_side, f"side={side} entry={entry} stop={stop}")
        if stop is not None and take_profit is not None:
            rr = abs(take_profit - entry) / abs(entry - stop) if entry != stop else 0
            add("min_risk_reward", rr >= cfg.min_risk_reward, f"R:R {rr:.2f} >= {cfg.min_risk_reward}")
        same = [p for p in open_positions if p.get("symbol") == symbol and abs(float(p.get("qty", 0))) > 0]
        add("no_existing_position_in_symbol", not same, "no averaging/pyramiding: one position per symbol")
        add("max_open_positions", len(open_positions) < cfg.max_open_positions,
            f"{len(open_positions)} open < {cfg.max_open_positions}")
        add("max_trades_per_day", st.trades_today < cfg.max_trades_per_day, f"{st.trades_today} < {cfg.max_trades_per_day}")
        day_loss_pct = -min(0.0, st.day_realized_pnl) / st.day_start_equity * 100 if st.day_start_equity else 0
        add("max_daily_loss", day_loss_pct < cfg.max_daily_loss_pct, f"daily loss {day_loss_pct:.2f}% < {cfg.max_daily_loss_pct}%")
        dd = (st.equity_peak - equity) / st.equity_peak * 100 if st.equity_peak else 0
        add("max_drawdown", dd < cfg.max_drawdown_pct, f"drawdown {dd:.2f}% < {cfg.max_drawdown_pct}%")
        add("max_consecutive_losses", st.consecutive_losses < cfg.max_consecutive_losses,
            f"{st.consecutive_losses} < {cfg.max_consecutive_losses}")
        if st.last_loss_ts and cfg.cooldown_after_loss_min:
            remaining = cfg.cooldown_after_loss_min * 60 - (now - st.last_loss_ts)
            add("loss_cooldown", remaining <= 0, f"{max(0, remaining) / 60:.1f} min remaining")
        if data_age_s is not None:
            add("market_data_fresh", data_age_s <= cfg.max_data_staleness_s, f"last data {data_age_s:.1f}s ago")
        add("exchange_connection_healthy", api_failures < cfg.max_api_failures, f"{api_failures} consecutive API failures")
        add("regime_tradeable", regime != "unclear", f"regime={regime}")

        if day_loss_pct >= cfg.max_daily_loss_pct and not st.halted_reason:
            st.halted_reason = "daily loss limit reached"
            self._event("halt", {"reason": st.halted_reason})
        if dd >= cfg.max_drawdown_pct and not st.halted_reason:
            st.halted_reason = "max drawdown reached (manual reset required)"
            self._event("halt", {"reason": st.halted_reason})

        size = None
        if stop is not None:
            mult = cfg.volatile_regime_risk_multiplier if regime == "volatile" else 1.0
            size = position_size(equity, entry, stop, cfg, filters, mult)
            add("position_size_valid", size.ok, "; ".join(size.reasons) or f"qty={size.qty}")
            add("leverage_within_limit", size.leverage_required <= cfg.max_leverage + 1e-9,
                f"{size.leverage_required:.2f}x <= {cfg.max_leverage}x")
        failed = [c for c in checks if not c["passed"]]
        return RiskCheck(not failed, [f"{c['name']}: {c['detail']}" for c in failed], checks, size)
