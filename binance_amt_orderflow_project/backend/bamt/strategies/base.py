"""Strategy framework with explainable decisions.

A strategy looks at the feature row of the last CLOSED bar ``i`` (and earlier rows) and
returns a :class:`Decision`. Every decision — including NO TRADE — carries the full list
of conditions it checked, whether each passed, and the observed values. There is no way
to produce a trade without that evidence.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field, fields
from typing import Any

import pandas as pd

LONG, SHORT, NO_TRADE = "LONG", "SHORT", "NO_TRADE"


@dataclass
class Condition:
    name: str
    passed: bool
    detail: str = ""
    kind: str = "entry"  # regime | entry | confirmation | invalidation | risk

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Decision:
    strategy: str
    action: str
    bar_time: int
    entry_ref: float | None = None
    stop: float | None = None
    take_profit: float | None = None
    max_holding_bars: int | None = None
    conditions: list[Condition] = field(default_factory=list)
    evidence: dict = field(default_factory=dict)
    confidence: float = 0.0

    @property
    def is_trade(self) -> bool:
        return self.action in (LONG, SHORT)

    @property
    def side(self) -> str | None:
        return {"LONG": "BUY", "SHORT": "SELL"}.get(self.action)

    @property
    def risk_reward(self) -> float | None:
        if not self.is_trade or None in (self.entry_ref, self.stop, self.take_profit):
            return None
        risk = abs(self.entry_ref - self.stop)
        return abs(self.take_profit - self.entry_ref) / risk if risk > 0 else None

    def headline(self) -> str:
        if self.action == LONG:
            return "WHY LONG?"
        if self.action == SHORT:
            return "WHY SHORT?"
        return "WHY NO TRADE?"

    def to_dict(self) -> dict:
        failed = [c.to_dict() for c in self.conditions if not c.passed]
        return {
            "strategy": self.strategy, "action": self.action, "headline": self.headline(),
            "bar_time": self.bar_time, "entry_ref": self.entry_ref, "stop": self.stop,
            "take_profit": self.take_profit, "risk_reward": self.risk_reward,
            "max_holding_bars": self.max_holding_bars, "confidence": round(self.confidence, 3),
            "conditions": [c.to_dict() for c in self.conditions], "failed_conditions": failed,
            "evidence": _clean(self.evidence),
        }


def _clean(v: Any) -> Any:
    if isinstance(v, dict):
        return {k: _clean(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_clean(x) for x in v]
    if hasattr(v, "item"):
        v = v.item()
    if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
        return None
    return v


@dataclass
class StrategyParams:
    enabled: bool = True
    allowed_regimes: list[str] | None = None  # None -> strategy default
    stop_atr_buffer: float = 0.25
    target_mode: str = "level"  # "level" (structural AMT target) | "rr" (fixed R multiple)
    rr_target: float = 2.0
    min_rr: float = 1.2
    max_holding_bars: int = 48
    cooldown_bars: int = 6
    require_delta_confirmation: bool = True
    min_rel_volume: float = 1.2
    level_tolerance_atr: float = 0.25

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict | None) -> "StrategyParams":
        names = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in (d or {}).items() if k in names})


def num(row: pd.Series, key: str) -> float | None:
    v = row.get(key)
    if v is None:
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(f) else f


def flag(row: pd.Series, key: str) -> bool:
    """NaN-safe boolean read (a missing/NaN flag is False, never truthy)."""
    v = row.get(key)
    if v is None:
        return False
    try:
        if isinstance(v, float) and math.isnan(v):
            return False
    except TypeError:
        pass
    return bool(v)


def fmt(v: float | None) -> str:
    return "n/a" if v is None else f"{v:.6g}"


class Strategy:
    key = "base"
    name = "Base"
    description = ""
    default_regimes: tuple[str, ...] = ()
    entry_rules: tuple[str, ...] = ()
    exit_rules: tuple[str, ...] = ()
    invalidation_rules: tuple[str, ...] = ()

    def __init__(self, params: StrategyParams | None = None):
        self.params = params or StrategyParams()

    @property
    def regimes(self) -> list[str]:
        return list(self.params.allowed_regimes or self.default_regimes)

    def doc(self) -> dict:
        return {"key": self.key, "name": self.name, "description": self.description,
                "default_regimes": list(self.default_regimes), "entry_rules": list(self.entry_rules),
                "exit_rules": list(self.exit_rules), "invalidation_rules": list(self.invalidation_rules),
                "params": self.params.to_dict()}

    # ----------------------------------------------------------------- API
    def evaluate(self, df: pd.DataFrame, i: int) -> Decision:
        row = df.iloc[i]
        d = Decision(self.key, NO_TRADE, int(row["open_time"]), max_holding_bars=self.params.max_holding_bars)
        regime = str(row.get("regime", "unclear"))
        regime_ok = regime in self.regimes
        d.conditions.append(Condition("regime_filter", regime_ok,
                                      f"regime={regime}; allowed={self.regimes}", "regime"))
        atr = num(row, "atr")
        if atr is None or atr <= 0:
            d.conditions.append(Condition("atr_available", False, "ATR not yet available (warm-up)", "entry"))
            return d
        d.evidence["regime"] = regime
        d.evidence["atr"] = atr
        self._evaluate(df, i, row, atr, d)
        if d.action != NO_TRADE and not regime_ok:
            d.action = NO_TRADE
        if d.action != NO_TRADE:
            self._finalize_risk(d)
        return d

    def _evaluate(self, df: pd.DataFrame, i: int, row: pd.Series, atr: float, d: Decision) -> None:
        raise NotImplementedError

    def invalidated(self, df: pd.DataFrame, i: int, side: str, trade_ctx: dict) -> str | None:
        """Return a reason string if an open trade's thesis is invalidated at bar i."""
        return None

    # ----------------------------------------------------------------- helpers
    def _decide(self, d: Decision, side: str, checks: list[Condition], entry: float, stop: float,
                target: float | None) -> bool:
        d.conditions.extend(checks)
        required = [c for c in checks if c.kind in ("entry", "confirmation", "invalidation")]
        if not all(c.passed for c in required):
            return False
        risk = abs(entry - stop)
        # Structural target (e.g. POC/VAH) when the strategy has one and target_mode == "level";
        # otherwise a fixed R multiple. A structural target with too little reward is NOT
        # stretched: the min_risk_reward check then rejects the trade.
        if target is None or self.params.target_mode == "rr":
            target = entry + self.params.rr_target * risk if side == LONG else entry - self.params.rr_target * risk
        d.action, d.entry_ref, d.stop, d.take_profit = side, entry, stop, target
        conf = [c for c in checks if c.kind == "confirmation"]
        d.confidence = sum(c.passed for c in conf) / len(conf) if conf else 1.0
        return True

    def _finalize_risk(self, d: Decision) -> None:
        risk = abs(d.entry_ref - d.stop) if d.entry_ref is not None and d.stop is not None else 0
        wrong_side = (d.action == LONG and d.stop >= d.entry_ref) or (d.action == SHORT and d.stop <= d.entry_ref)
        ok = risk > 0 and not wrong_side
        d.conditions.append(Condition("valid_stop", ok, f"entry={fmt(d.entry_ref)} stop={fmt(d.stop)}", "risk"))
        rr = d.risk_reward
        rr_ok = rr is not None and rr >= self.params.min_rr
        d.conditions.append(Condition("min_risk_reward", rr_ok, f"R:R={fmt(rr)} >= {self.params.min_rr}", "risk"))
        if not (ok and rr_ok):
            d.action = NO_TRADE
