"""Per-bar order flow features (causal: row t uses bars <= t only).

Provenance
----------
* ``buy_volume``/``sell_volume``/``delta`` are observed: from kline taker-buy volume or
  from aggTrade aggressor flags (see marketdata.bars). If neither is available these
  columns are NaN and every derived metric is NaN — they are never invented.
* Divergence, exhaustion and aggression scores are *derived analytics* (model outputs)
  built from those observed inputs.

Columns added
-------------
delta_pct           delta / volume in [-1, 1] (aggression balance of the bar)
cvd                 cumulative delta, reset at each session start (or never, without sessions)
cvd_total           cumulative delta over the whole frame
rel_volume          volume / mean volume of the previous ``rv_lookback`` bars
vol_rank            percentile rank of volume among the previous ``rank_lookback`` bars (0..1)
buy_ratio           buy_volume / volume
pivot_high/low      swing extreme at bar t-right, confirmed at bar t (no repaint)
bear_div / bull_div CVD divergence confirmed at bar t:
                    bear: confirmed swing high > previous swing high while CVD at it < CVD at previous
                    bull: confirmed swing low  < previous swing low  while CVD at it > CVD at previous
exhaustion_up/down  heuristic: new ``exh_lookback`` extreme reached on fading aggression
                    (delta_pct below its 3-bar mean in the move's direction and rel_volume < 1)
                    with the close in the opposite half of the bar's range.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd


@dataclass
class OrderFlowParams:
    rv_lookback: int = 20
    rank_lookback: int = 100
    pivot_left: int = 3
    pivot_right: int = 2
    exh_lookback: int = 20

    def to_dict(self) -> dict:
        return asdict(self)


def compute_orderflow_features(df: pd.DataFrame, p: OrderFlowParams | None = None) -> pd.DataFrame:
    p = p or OrderFlowParams()
    df = df.copy()
    vol = df["volume"].replace(0, np.nan)
    df["delta_pct"] = (df["delta"] / vol).clip(-1, 1)
    df["buy_ratio"] = df["buy_volume"] / vol
    if "session_start" in df:
        key = df["session_start"].fillna(-1)
        df["cvd"] = df.groupby(key, sort=False)["delta"].cumsum()
    else:
        df["cvd"] = df["delta"].cumsum()
    df["cvd_total"] = df["delta"].cumsum()
    prior_mean = df["volume"].shift(1).rolling(p.rv_lookback, min_periods=max(5, p.rv_lookback // 2)).mean()
    df["rel_volume"] = df["volume"] / prior_mean
    df["vol_rank"] = _rolling_rank(df["volume"].to_numpy(), p.rank_lookback)

    _divergence(df, p)
    _exhaustion(df, p)
    return df


def _rolling_rank(x: np.ndarray, lookback: int) -> np.ndarray:
    """Share of the previous ``lookback`` values strictly below x[t] (ties count half)."""
    out = np.full(len(x), np.nan)
    min_n = max(10, lookback // 4)
    for i in range(len(x)):
        lo = max(0, i - lookback)
        window = x[lo:i]
        if len(window) >= min_n:
            out[i] = (np.sum(window < x[i]) + 0.5 * np.sum(window == x[i])) / len(window)
    return out


def _divergence(df: pd.DataFrame, p: OrderFlowParams) -> None:
    h, l = df["high"].to_numpy(), df["low"].to_numpy()
    cvd = df["cvd_total"].to_numpy()
    n = len(df)
    L, R = p.pivot_left, p.pivot_right
    piv_h = np.zeros(n, dtype=bool)
    piv_l = np.zeros(n, dtype=bool)
    bear = np.zeros(n, dtype=bool)
    bull = np.zeros(n, dtype=bool)
    detail = [None] * n
    last_ph: tuple[float, float] | None = None
    last_pl: tuple[float, float] | None = None
    for t in range(L + R, n):
        c = t - R  # candidate pivot bar; confirmed now at t
        win_h = h[c - L:t + 1]
        win_l = l[c - L:t + 1]
        if h[c] == win_h.max() and np.argmax(win_h) == L:
            piv_h[t] = True
            if last_ph is not None and not np.isnan(cvd[c]) and h[c] > last_ph[0] and cvd[c] < last_ph[1]:
                bear[t] = True
                detail[t] = {"type": "bearish", "price_prev": last_ph[0], "price_now": float(h[c]),
                             "cvd_prev": last_ph[1], "cvd_now": float(cvd[c])}
            last_ph = (float(h[c]), float(cvd[c]))
        if l[c] == win_l.min() and np.argmin(win_l) == L:
            piv_l[t] = True
            if last_pl is not None and not np.isnan(cvd[c]) and l[c] < last_pl[0] and cvd[c] > last_pl[1]:
                bull[t] = True
                detail[t] = {"type": "bullish", "price_prev": last_pl[0], "price_now": float(l[c]),
                             "cvd_prev": last_pl[1], "cvd_now": float(cvd[c])}
            last_pl = (float(l[c]), float(cvd[c]))
    df["pivot_high"] = piv_h
    df["pivot_low"] = piv_l
    df["bear_div"] = bear
    df["bull_div"] = bull
    df["div_detail"] = detail


def _exhaustion(df: pd.DataFrame, p: OrderFlowParams) -> None:
    N = p.exh_lookback
    prior_high = df["high"].shift(1).rolling(N, min_periods=N).max()
    prior_low = df["low"].shift(1).rolling(N, min_periods=N).min()
    rng = (df["high"] - df["low"]).replace(0, np.nan)
    clv = (df["close"] - df["low"]) / rng
    dp_mean = df["delta_pct"].shift(1).rolling(3, min_periods=3).mean()
    df["exhaustion_up"] = (df["high"] > prior_high) & (df["delta_pct"] < dp_mean) & (df["rel_volume"] < 1.0) & (clv < 0.5)
    df["exhaustion_down"] = (df["low"] < prior_low) & (df["delta_pct"] > dp_mean) & (df["rel_volume"] < 1.0) & (clv > 0.5)


def aggression_summary(df: pd.DataFrame, bars: int = 50) -> dict:
    tail = df.tail(bars)
    if tail.empty or tail["buy_volume"].isna().all():
        return {"available": False, "reason": "No aggressor-side data in this frame."}
    buy, sell = float(tail["buy_volume"].sum()), float(tail["sell_volume"].sum())
    signs = np.sign(tail["delta"].to_numpy())
    streak = 0
    for s in signs[::-1]:
        if s == 0 or (streak and np.sign(streak) != s):
            break
        streak += int(s)
    return {
        "available": True, "bars": int(len(tail)), "buy_volume": buy, "sell_volume": sell,
        "net_delta": buy - sell, "buy_share": buy / (buy + sell) if buy + sell else None,
        "bars_buy_dominant": int((tail["delta"] > 0).sum()), "bars_sell_dominant": int((tail["delta"] < 0).sum()),
        "current_streak": streak, "source": str(tail["flow_source"].iloc[-1]) if "flow_source" in tail else "",
    }
