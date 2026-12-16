"""Strategy combination engine.

Signals are NOT blindly merged:

1. Regime gate: when the regime is ``unclear`` nothing trades.
2. Each enabled strategy is evaluated; each applies its own regime filter.
3. Conflict rule: if any enabled strategy wants LONG while another wants SHORT on the
   same bar, the result is NO TRADE (explained).
4. Mode ``best`` (default): pick one trade signal, preferring strategies the regime
   prioritises (balanced -> rotation/rejection; trending -> acceptance/breakout), then
   higher confidence, then higher R:R.
   Mode ``consensus``: at least ``min_agree`` strategies must agree on the side; the
   highest-ranked agreeing signal supplies the stop/target.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field

import pandas as pd

from .base import LONG, NO_TRADE, SHORT, Decision, Strategy

REGIME_PRIORITY = {
    "balanced": ["va_reversal", "poc_rejection", "failed_auction", "absorption_reversal", "liquidity_sweep", "cvd_divergence"],
    "contracting_auction": ["va_reversal", "poc_rejection", "absorption_reversal", "failed_auction", "liquidity_sweep", "cvd_divergence"],
    "low_volatility": ["poc_rejection", "va_reversal", "absorption_reversal", "failed_auction", "liquidity_sweep", "cvd_divergence"],
    "trending": ["va_acceptance", "ib_breakout"],
    "expanding_auction": ["va_acceptance", "ib_breakout", "failed_auction", "liquidity_sweep", "cvd_divergence"],
    "volatile": ["failed_auction", "liquidity_sweep", "absorption_reversal"],
}


@dataclass
class CombinerConfig:
    mode: str = "best"  # best | consensus
    min_agree: int = 2
    regime_priority: dict = field(default_factory=lambda: {k: list(v) for k, v in REGIME_PRIORITY.items()})

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class CombinedDecision:
    action: str
    bar_time: int
    regime: str
    chosen: Decision | None
    decisions: list[Decision]
    reasons: list[str]

    def to_dict(self) -> dict:
        headline = {"LONG": "WHY LONG?", "SHORT": "WHY SHORT?"}.get(self.action, "WHY NO TRADE?")
        return {"action": self.action, "headline": headline, "bar_time": self.bar_time, "regime": self.regime,
                "reasons": self.reasons, "chosen": self.chosen.to_dict() if self.chosen else None,
                "strategies": [d.to_dict() for d in self.decisions]}


def combine(strategies: list[Strategy], df: pd.DataFrame, i: int, cfg: CombinerConfig | None = None) -> CombinedDecision:
    cfg = cfg or CombinerConfig()
    row = df.iloc[i]
    regime = str(row.get("regime", "unclear"))
    decisions = [s.evaluate(df, i) for s in strategies]
    trades = [d for d in decisions if d.is_trade]
    bar_time = int(row["open_time"])
    if not strategies:
        return CombinedDecision(NO_TRADE, bar_time, regime, None, decisions, ["No strategies are enabled."])
    if regime == "unclear":
        return CombinedDecision(NO_TRADE, bar_time, regime, None, decisions,
                                ["Market regime is unclear — standing aside rather than forcing a trade."])
    if not trades:
        return CombinedDecision(NO_TRADE, bar_time, regime, None, decisions,
                                ["No enabled strategy met all of its entry, confirmation and risk conditions."])
    sides = {d.action for d in trades}
    if LONG in sides and SHORT in sides:
        names = ", ".join(f"{d.strategy}={d.action}" for d in trades)
        return CombinedDecision(NO_TRADE, bar_time, regime, None, decisions,
                                [f"Conflicting signals ({names}) — no trade."])
    prio = cfg.regime_priority.get(regime, [])
    rank = lambda d: (prio.index(d.strategy) if d.strategy in prio else len(prio), -d.confidence, -(d.risk_reward or 0))  # noqa: E731
    trades.sort(key=rank)
    if cfg.mode == "consensus" and len(trades) < cfg.min_agree:
        return CombinedDecision(NO_TRADE, bar_time, regime, None, decisions,
                                [f"Consensus mode needs {cfg.min_agree} agreeing strategies; got {len(trades)}."])
    chosen = trades[0]
    reasons = [f"{chosen.strategy} signalled {chosen.action} in a {regime} regime.",
               *[f"{c.name}: {c.detail}" for c in chosen.conditions if c.passed]]
    if len(trades) > 1:
        reasons.append("Also agreeing: " + ", ".join(d.strategy for d in trades[1:]))
    return CombinedDecision(chosen.action, bar_time, regime, chosen, decisions, reasons)
