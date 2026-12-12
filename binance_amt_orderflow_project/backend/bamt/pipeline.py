"""One feature pipeline shared by the live bot, the research lab and the backtester.

bars -> AMT features -> order-flow features -> absorption -> regime

Because live trading and backtesting call the same function on closed bars only, a
strategy behaves identically in both, and nothing is computed from future bars.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field

import pandas as pd

from .amt.engine import AMTParams, compute_amt_features
from .amt.sessions import SessionConfig
from .orderflow.absorption import AbsorptionParams, compute_absorption
from .orderflow.features import OrderFlowParams, compute_orderflow_features
from .regime import RegimeParams, compute_regime


@dataclass
class FeatureConfig:
    session: SessionConfig = field(default_factory=SessionConfig)
    amt: AMTParams = field(default_factory=AMTParams)
    orderflow: OrderFlowParams = field(default_factory=OrderFlowParams)
    absorption: AbsorptionParams = field(default_factory=AbsorptionParams)
    regime: RegimeParams = field(default_factory=RegimeParams)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict | None) -> "FeatureConfig":
        d = d or {}
        return cls(
            session=SessionConfig(**d.get("session", {})),
            amt=AMTParams(**d.get("amt", {})),
            orderflow=OrderFlowParams(**d.get("orderflow", {})),
            absorption=AbsorptionParams(**d.get("absorption", {})),
            regime=RegimeParams(**d.get("regime", {})),
        )


def build_features(bars: pd.DataFrame, cfg: FeatureConfig | None = None, interval: str | None = None,
                   book: pd.DataFrame | None = None) -> tuple[pd.DataFrame, list[dict]]:
    cfg = cfg or FeatureConfig()
    df, sessions = compute_amt_features(bars, cfg.session, cfg.amt, interval)
    if df.empty:
        return df, sessions
    if book is not None and not book.empty:
        df = df.merge(book, on="open_time", how="left")
    df = compute_orderflow_features(df, cfg.orderflow)
    df = compute_absorption(df, cfg.absorption)
    df = compute_regime(df, cfg.regime)
    return df, sessions
