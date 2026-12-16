"""Absorption detection.

Absorption = heavy aggressive trading on one side that fails to move price because
passive (limit) liquidity on the other side soaks it up.

* **Bullish absorption**: aggressive SELLING is absorbed by bids (price holds/rises).
* **Bearish absorption**: aggressive BUYING is absorbed by offers (price holds/falls).

Components (each normalised to [0, 1], computed from bars <= t):

==================  =========================================================================
volume              percentile rank of bar volume among the previous ``rank_lookback`` bars
aggression          bull: clip(-delta_pct / agg_full, 0, 1); bear: clip(delta_pct / agg_full, 0, 1)
resistance          bull: (1 - clip(max(0, open-close) / (atr * resist_atr), 0, 1)) * (0.5 + 0.5 * CLV)
                    bear: (1 - clip(max(0, close-open) / (atr * resist_atr), 0, 1)) * (0.5 + 0.5 * (1-CLV))
                    CLV = (close-low)/(high-low)
relative_volume     clip((rel_volume - 1) / (rv_cap - 1), 0, 1)
book                bull: clip(0.5 + 0.5 * book_imbalance, 0, 1) when bid depth did not shrink
                    (bid_depth_change >= 0); bear mirrored. Only when order-book data was
                    recorded for the bar; otherwise excluded and the remaining weights are
                    renormalised (``book_confirmed`` = False is reported).
==================  =========================================================================

score = sum(w_i * c_i) / sum(w_i over available components), then two gates that
encode the definition of absorption:
    * aggression == 0  -> score 0 (no aggression, nothing was absorbed);
    * resistance < ``min_resistance`` -> score x resistance / min_resistance (price moved
      with the aggression, so it was NOT absorbed; a full move scores 0).

A *candidate* is a bar with score >= threshold. A signal is only *confirmed* on a later
bar (``confirm_bars``): bull needs a close above the candidate close without trading
below the candidate low; bear is mirrored. Confirmed signals are stamped on the
confirmation bar, so they never repaint.

The default threshold (0.65) is an UNCALIBRATED starting point. Use
:func:`calibrate_threshold` on training data and check it on validation data before
trusting it; the API and lab expose that calibration report.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field

import numpy as np
import pandas as pd


@dataclass
class AbsorptionParams:
    weights: dict = field(default_factory=lambda: {
        "volume": 0.25, "aggression": 0.25, "resistance": 0.25, "relative_volume": 0.15, "book": 0.10})
    agg_full: float = 0.35
    resist_atr: float = 0.5
    rv_cap: float = 3.0
    threshold: float = 0.65
    threshold_calibrated: bool = False
    confirm_bars: int = 1
    min_resistance: float = 0.5

    def to_dict(self) -> dict:
        return asdict(self)


def _components(df: pd.DataFrame, p: AbsorptionParams, side: str) -> dict[str, pd.Series]:
    rng = (df["high"] - df["low"]).replace(0, np.nan)
    clv = ((df["close"] - df["low"]) / rng).fillna(0.5)
    atr = df["atr"].replace(0, np.nan)
    vol = df["vol_rank"].clip(0, 1)
    rv = ((df["rel_volume"] - 1) / (p.rv_cap - 1)).clip(0, 1)
    if side == "bull":
        agg = (-df["delta_pct"] / p.agg_full).clip(0, 1)
        move = (df["open"] - df["close"]).clip(lower=0)
        res = (1 - (move / (atr * p.resist_atr)).clip(0, 1)) * (0.5 + 0.5 * clv)
    else:
        agg = (df["delta_pct"] / p.agg_full).clip(0, 1)
        move = (df["close"] - df["open"]).clip(lower=0)
        res = (1 - (move / (atr * p.resist_atr)).clip(0, 1)) * (0.5 + 0.5 * (1 - clv))
    comps = {"volume": vol, "aggression": agg, "resistance": res, "relative_volume": rv}
    if "book_imbalance" in df and "bid_depth_change" in df:
        obi = df["book_imbalance"]
        if side == "bull":
            book = (0.5 + 0.5 * obi).clip(0, 1).where(df["bid_depth_change"] >= 0, 0.0)
        else:
            book = (0.5 - 0.5 * obi).clip(0, 1).where(df["ask_depth_change"] >= 0, 0.0)
        comps["book"] = book.where(obi.notna())
    return comps


def _score(comps: dict[str, pd.Series], weights: dict, min_resistance: float = 0.5) -> tuple[pd.Series, pd.Series]:
    num = None
    den = None
    for name, series in comps.items():
        w = float(weights.get(name, 0.0))
        if w <= 0:
            continue
        avail = series.notna().astype(float) * w
        val = series.fillna(0) * w
        num = val if num is None else num + val
        den = avail if den is None else den + avail
    score = (num / den.replace(0, np.nan)).where(comps["aggression"] > 0, 0.0)
    if min_resistance > 0:
        score = score * (comps["resistance"] / min_resistance).clip(upper=1.0).fillna(0)
    book_ok = comps["book"].notna() if "book" in comps else pd.Series(False, index=score.index)
    return score, book_ok


def compute_absorption(df: pd.DataFrame, p: AbsorptionParams | None = None) -> pd.DataFrame:
    p = p or AbsorptionParams()
    df = df.copy()
    if df["delta"].isna().all():
        for c in ("abs_bull_score", "abs_bear_score"):
            df[c] = np.nan
        df["abs_bull_confirmed"] = False
        df["abs_bear_confirmed"] = False
        df["abs_available"] = False
        return df
    df["abs_available"] = True
    bull_c = _components(df, p, "bull")
    bear_c = _components(df, p, "bear")
    df["abs_bull_score"], df["abs_book_confirmed_bull"] = _score(bull_c, p.weights, p.min_resistance)
    df["abs_bear_score"], df["abs_book_confirmed_bear"] = _score(bear_c, p.weights, p.min_resistance)
    for name, s in bull_c.items():
        df[f"abs_bull_{name}"] = s
    for name, s in bear_c.items():
        df[f"abs_bear_{name}"] = s
    k = p.confirm_bars
    cand_bull = df["abs_bull_score"] >= p.threshold
    cand_bear = df["abs_bear_score"] >= p.threshold
    # Confirmation evaluated on bar t for a candidate at t-k (uses only data up to t).
    min_low_after = df["low"].rolling(k, min_periods=k).min()
    max_high_after = df["high"].rolling(k, min_periods=k).max()
    df["abs_bull_confirmed"] = (cand_bull.shift(k, fill_value=False)
                                & (df["close"] > df["close"].shift(k))
                                & (min_low_after >= df["low"].shift(k)))
    df["abs_bear_confirmed"] = (cand_bear.shift(k, fill_value=False)
                                & (df["close"] < df["close"].shift(k))
                                & (max_high_after <= df["high"].shift(k)))
    df["abs_bull_candidate"] = cand_bull
    df["abs_bear_candidate"] = cand_bear
    return df


def strength_label(score: float) -> str:
    if score is None or np.isnan(score):
        return "n/a"
    if score >= 0.85:
        return "strong"
    if score >= 0.75:
        return "moderate"
    if score >= 0.65:
        return "weak"
    return "none"


def explain_bar(row: pd.Series, side: str, p: AbsorptionParams) -> dict:
    names = ["volume", "aggression", "resistance", "relative_volume", "book"]
    comps = {n: (None if pd.isna(row.get(f"abs_{side}_{n}")) else round(float(row.get(f"abs_{side}_{n}")), 3))
             for n in names if f"abs_{side}_{n}" in row}
    score = row.get(f"abs_{side}_score")
    return {
        "side": "bullish" if side == "bull" else "bearish",
        "score": None if pd.isna(score) else round(float(score), 3),
        "strength": strength_label(score),
        "components": comps,
        "weights": p.weights,
        "book_confirmation": bool(row.get(f"abs_book_confirmed_{side}", False)),
        "confirmed": bool(row.get(f"abs_{side}_confirmed", False)),
        "threshold": p.threshold,
        "threshold_calibrated": p.threshold_calibrated,
        "evidence": {
            "volume": float(row["volume"]), "delta": float(row["delta"]), "delta_pct": float(row["delta_pct"]),
            "rel_volume": None if pd.isna(row["rel_volume"]) else float(row["rel_volume"]),
            "range": float(row["high"] - row["low"]), "body": float(row["close"] - row["open"]),
            "atr": None if pd.isna(row["atr"]) else float(row["atr"]),
        },
    }


def calibrate_threshold(df: pd.DataFrame, side: str = "bull", horizon: int = 6, min_samples: int = 30,
                        grid: tuple[float, ...] = (0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9)) -> dict:
    """Forward-return study of absorption scores on ``df`` (use TRAINING data only).

    For each threshold, take bars with score >= threshold and measure the sign-adjusted
    return ``horizon`` bars later (close-to-close). Returns a table and the lowest
    threshold with >= ``min_samples`` events, positive mean return and hit rate > 50%,
    or ``None`` if no threshold qualifies (i.e. the model is not supported by this data).
    """
    col = f"abs_{side}_score"
    fwd = df["close"].shift(-horizon) / df["close"] - 1
    if side == "bear":
        fwd = -fwd
    rows = []
    chosen = None
    for thr in grid:
        mask = (df[col] >= thr) & fwd.notna()
        n = int(mask.sum())
        r = fwd[mask]
        row = {"threshold": thr, "events": n,
               "mean_fwd_return": float(r.mean()) if n else None,
               "hit_rate": float((r > 0).mean()) if n else None}
        rows.append(row)
        if chosen is None and n >= min_samples and row["mean_fwd_return"] > 0 and row["hit_rate"] > 0.5:
            chosen = thr
    base = fwd.dropna()
    return {"side": side, "horizon_bars": horizon, "baseline_mean_fwd_return": float(base.mean()) if len(base) else None,
            "baseline_hit_rate": float((base > 0).mean()) if len(base) else None,
            "table": rows, "selected_threshold": chosen, "min_samples": min_samples,
            "note": "Selected on the supplied data only; confirm on a separate validation period."}
