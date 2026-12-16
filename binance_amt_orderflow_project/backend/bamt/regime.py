"""Market regime classification (causal, per bar).

Metrics
-------
atr_rank        percentile of ATR/close among the previous ``rank_lookback`` bars
er              Kaufman efficiency ratio over ``n`` bars: |close_t - close_{t-n}| / sum |close diffs|
vwap_slope      (session VWAP_t - VWAP_{t-k}) / ATR_t
range_ratio     high-low range of the last ``n`` bars / range of the ``n`` bars before them
vol_expansion   mean volume of last ``k`` bars / mean volume of the previous ``n*2`` bars
delta_persist   share of the last ``n`` bars whose delta sign matches the sign of their summed delta
value migration & auction state from the AMT engine

Classification priority (first match is the primary regime; all matches are reported):
    volatile            atr_rank >= 0.85
    trending            er >= 0.35 and |vwap_slope| >= 0.5 and slope sign == price-change sign,
                        and value is migrating that way or auction_state is imbalance that way
    expanding_auction   range_ratio >= 1.3 and vol_expansion >= 1.2
    contracting_auction range_ratio <= 0.7
    low_volatility      atr_rank <= 0.15
    balanced            er <= 0.25 and (auction_state == balance or VA migration inside/overlapping)
    unclear             none of the above -> strategies stand aside
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd

from .orderflow.features import _rolling_rank

REGIMES = ["balanced", "trending", "volatile", "low_volatility", "expanding_auction", "contracting_auction", "unclear"]


@dataclass
class RegimeParams:
    n: int = 20
    k: int = 10
    rank_lookback: int = 200
    volatile_rank: float = 0.85
    low_vol_rank: float = 0.15
    trend_er: float = 0.35
    balance_er: float = 0.25
    trend_slope_atr: float = 0.5
    expand_ratio: float = 1.3
    contract_ratio: float = 0.7
    vol_expand: float = 1.2

    def to_dict(self) -> dict:
        return asdict(self)


RISK_MULTIPLIER = {"volatile": 0.5, "unclear": 0.0}


def compute_regime(df: pd.DataFrame, p: RegimeParams | None = None) -> pd.DataFrame:
    p = p or RegimeParams()
    df = df.copy()
    c = df["close"]
    atr_pct = (df["atr"] / c).to_numpy()
    df["atr_rank"] = _rolling_rank(atr_pct, p.rank_lookback)
    change = (c - c.shift(p.n)).abs()
    path = c.diff().abs().rolling(p.n, min_periods=p.n).sum()
    df["er"] = change / path.replace(0, np.nan)
    vwap = df["vwap"] if "vwap" in df else c
    df["vwap_slope"] = (vwap - vwap.shift(p.k)) / df["atr"].replace(0, np.nan)
    rng_now = df["high"].rolling(p.n).max() - df["low"].rolling(p.n).min()
    df["range_ratio"] = rng_now / rng_now.shift(p.n).replace(0, np.nan)
    df["vol_expansion"] = df["volume"].rolling(p.k).mean() / df["volume"].shift(p.k).rolling(p.n * 2).mean()
    dsum = np.sign(df["delta"].rolling(p.n).sum())
    pos = (df["delta"] > 0).astype(float).rolling(p.n).sum() / p.n
    neg = (df["delta"] < 0).astype(float).rolling(p.n).sum() / p.n
    df["delta_persist"] = np.where(dsum > 0, pos, np.where(dsum < 0, neg, np.nan))

    price_dir = np.sign(c - c.shift(p.n))
    mig = df.get("va_migration", pd.Series("unknown", index=df.index))
    state = df.get("auction_state", pd.Series("unknown", index=df.index))
    mig_up = mig.isin(["higher", "overlapping_higher"]) | (state == "imbalance_up")
    mig_dn = mig.isin(["lower", "overlapping_lower"]) | (state == "imbalance_down")

    conds = {
        "volatile": df["atr_rank"] >= p.volatile_rank,
        "trending": (df["er"] >= p.trend_er) & (df["vwap_slope"].abs() >= p.trend_slope_atr)
                    & (np.sign(df["vwap_slope"]) == price_dir)
                    & (((price_dir > 0) & mig_up) | ((price_dir < 0) & mig_dn)),
        "expanding_auction": (df["range_ratio"] >= p.expand_ratio) & (df["vol_expansion"] >= p.vol_expand),
        "contracting_auction": df["range_ratio"] <= p.contract_ratio,
        "low_volatility": df["atr_rank"] <= p.low_vol_rank,
        "balanced": (df["er"] <= p.balance_er) & ((state == "balance") | mig.isin(
            ["inside", "overlapping_higher", "overlapping_lower"])),
    }
    order = ["volatile", "trending", "expanding_auction", "contracting_auction", "low_volatility", "balanced"]
    primary = np.array(["unclear"] * len(df), dtype=object)
    flags = [[] for _ in range(len(df))]
    for name in reversed(order):
        mask = conds[name].fillna(False).to_numpy()
        primary[mask] = name
    for name in order:
        mask = conds[name].fillna(False).to_numpy()
        for i in np.flatnonzero(mask):
            flags[i].append(name)
    df["regime"] = primary
    df["regime_flags"] = flags
    df["trend_dir"] = price_dir.where(df["regime"].isin(["trending", "expanding_auction"]), 0).fillna(0)
    return df


def regime_snapshot(row: pd.Series) -> dict:
    def f(k):
        v = row.get(k)
        return None if v is None or (isinstance(v, float) and np.isnan(v)) else float(v)

    regime = row.get("regime", "unclear")
    return {
        "regime": regime, "flags": list(row.get("regime_flags", [])), "trend_dir": f("trend_dir"),
        "risk_multiplier": RISK_MULTIPLIER.get(regime, 1.0),
        "metrics": {k: f(k) for k in ("atr_rank", "er", "vwap_slope", "range_ratio", "vol_expansion", "delta_persist")},
    }
