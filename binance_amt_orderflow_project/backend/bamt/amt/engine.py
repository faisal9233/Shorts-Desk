"""Auction Market Theory feature engine.

Every per-bar column at row ``t`` is computed only from bars ``<= t`` (closed bars),
so features cannot repaint and backtests cannot see the future. The test-suite checks
this by recomputing features on truncated data and comparing.

Per-bar columns
---------------
session_start, elapsed_min       session the bar belongs to (see amt.sessions)
s_high, s_low                    session high/low so far
ib_high, ib_low, ib_complete     Initial Balance: range of the first ``ib_minutes`` of the session
dpoc, dval, dvah                 developing POC / value area from session start to this bar
vwap                             session VWAP (typical price weighted by volume)
prev_poc, prev_val, prev_vah     previous *completed* session's volume profile levels
prev_high, prev_low              previous completed session's extremes
prev_excess_high/low, prev_poor_high/low   previous session tails (TPO)
pdh, pdl                         previous local calendar day high/low (session time zone)
pwh, pwl                         previous local week (Mon-Sun) high/low
va_migration                     developing VA vs previous VA (higher/lower/overlapping_*/inside/outside)
va_overlap                       share of developing VA overlapping previous VA
accept_above_vah / accept_below_val       last ``accept_bars`` closes beyond previous VAH / VAL
reject_above_vah / reject_below_val       probe beyond previous VAH/VAL and close back inside
poc_reject_bull / poc_reject_bear         test of previous POC rejected
failed_auction_high / failed_auction_low  break of previous session extreme without acceptance, then close back inside (event bar only)
auction_state                    balance / imbalance_up / imbalance_down / transition
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd

from ..marketdata.bars import INTERVAL_MS, atr
from .profile import (
    classify_va_migration,
    poc_index,
    tpo_profile,
    value_area_indices,
    va_overlap_ratio,
    volume_profile_from_bars,
)
from .sessions import SessionConfig, assign_sessions


@dataclass
class AMTParams:
    bucket: float = 0.0  # 0 -> auto from price
    accept_bars: int = 3
    failed_auction_lookback: int = 6
    level_tolerance_atr: float = 0.15
    balance_overlap: float = 0.5
    min_excess_buckets: int = 2

    def to_dict(self) -> dict:
        return asdict(self)


def auto_bucket(price: float) -> float:
    from ..marketdata.bars import suggest_bucket

    return suggest_bucket(price) * 2.5  # ~0.05% of price for session profiles


def _va_from_slice(vols: np.ndarray, base: float, bucket: float, pct: float):
    nz = np.flatnonzero(vols > 0)
    if nz.size == 0:
        return None
    a, b = nz[0], nz[-1]
    sub = vols[a:b + 1]
    p = poc_index(sub)
    lo, hi = value_area_indices(sub, pct)  # type: ignore[misc]
    return (base + (a + lo) * bucket, base + (a + p + 0.5) * bucket, base + (a + hi + 1) * bucket)


def compute_amt_features(bars: pd.DataFrame, cfg: SessionConfig, params: AMTParams | None = None,
                         interval: str | None = None) -> tuple[pd.DataFrame, list[dict]]:
    params = params or AMTParams()
    df = bars.reset_index(drop=True).copy()
    n = len(df)
    if n == 0:
        return df, []
    bucket = params.bucket or auto_bucket(float(df["close"].iloc[0]))
    sess = assign_sessions(df["open_time"], cfg)
    df = pd.concat([df, sess], axis=1)
    df["atr"] = atr(df, 14)
    bar_ms = INTERVAL_MS.get(interval or "", None) or (int(np.median(np.diff(df["open_time"]))) if n > 1 else 60_000)

    cols = {c: np.full(n, np.nan) for c in (
        "s_high", "s_low", "ib_high", "ib_low", "dpoc", "dval", "dvah", "vwap", "prev_poc", "prev_val", "prev_vah",
        "prev_high", "prev_low", "pdh", "pdl", "pwh", "pwl", "va_overlap")}
    ib_complete = np.zeros(n, dtype=bool)
    migration = np.array(["unknown"] * n, dtype=object)
    prev_tails = {k: np.zeros(n, dtype=bool) for k in ("prev_excess_high", "prev_excess_low", "prev_poor_high", "prev_poor_low")}

    sessions: list[dict] = []
    prev_summary: dict | None = None
    session_ids = df["session_start"].to_numpy()
    valid = ~np.isnan(session_ids)
    # group contiguous runs of the same session id
    order = np.flatnonzero(valid)
    groups: list[np.ndarray] = []
    if order.size:
        breaks = np.flatnonzero(np.diff(session_ids[order]) != 0) + 1
        groups = np.split(order, breaks)

    highs, lows, closes = df["high"].to_numpy(), df["low"].to_numpy(), df["close"].to_numpy()
    vols = df["volume"].to_numpy()
    typical = (highs + lows + closes) / 3.0
    for idx in groups:
        s_start = int(session_ids[idx[0]])
        g_lo, g_hi = lows[idx].min(), highs[idx].max()
        base = np.floor(g_lo / bucket + 1e-9) * bucket
        nb = int(np.floor(g_hi / bucket + 1e-9) - np.floor(g_lo / bucket + 1e-9)) + 1
        acc = np.zeros(nb)
        ib_end = s_start + cfg.ib_minutes * 60_000
        ib_h, ib_l = -np.inf, np.inf
        sh, sl = -np.inf, np.inf
        pv, vv = 0.0, 0.0
        for i in idx:
            sh, sl = max(sh, highs[i]), min(sl, lows[i])
            cols["s_high"][i], cols["s_low"][i] = sh, sl
            if df["open_time"].iat[i] < ib_end:
                ib_h, ib_l = max(ib_h, highs[i]), min(ib_l, lows[i])
            cols["ib_high"][i], cols["ib_low"][i] = ib_h, ib_l
            ib_complete[i] = df["open_time"].iat[i] + bar_ms >= ib_end
            i0 = max(int(np.floor((lows[i] - base) / bucket + 1e-9)), 0)
            i1 = min(int(np.floor((highs[i] - base) / bucket + 1e-9)), nb - 1)
            if vols[i] > 0 and i1 >= i0:
                acc[i0:i1 + 1] += vols[i] / (i1 - i0 + 1)
            va = _va_from_slice(acc, base, bucket, cfg.value_area_pct)
            if va:
                cols["dval"][i], cols["dpoc"][i], cols["dvah"][i] = va
            pv += typical[i] * vols[i]
            vv += vols[i]
            cols["vwap"][i] = pv / vv if vv > 0 else typical[i]
            if prev_summary:
                cols["prev_poc"][i] = prev_summary["poc"]
                cols["prev_val"][i] = prev_summary["val"]
                cols["prev_vah"][i] = prev_summary["vah"]
                cols["prev_high"][i] = prev_summary["high"]
                cols["prev_low"][i] = prev_summary["low"]
                prev_tails["prev_excess_high"][i] = prev_summary["tpo"]["excess_high"] is not None
                prev_tails["prev_excess_low"][i] = prev_summary["tpo"]["excess_low"] is not None
                prev_tails["prev_poor_high"][i] = prev_summary["tpo"]["poor_high"]
                prev_tails["prev_poor_low"][i] = prev_summary["tpo"]["poor_low"]
                if va and prev_summary["val"] is not None:
                    migration[i] = classify_va_migration(
                        (prev_summary["val"], prev_summary["poc"], prev_summary["vah"]), va)
                    cols["va_overlap"][i] = va_overlap_ratio((prev_summary["val"], prev_summary["vah"]), (va[0], va[2]))
        seg = df.iloc[idx]
        vp = volume_profile_from_bars(seg, bucket, cfg.value_area_pct)
        tpo = tpo_profile(seg, s_start, bucket, cfg.tpo_minutes, bar_ms, cfg.value_area_pct, params.min_excess_buckets)
        complete = int(seg["open_time"].iloc[-1]) + bar_ms >= s_start + cfg.duration_minutes * 60_000
        summary = {
            "session_start": s_start, "local_date": seg["local_date"].iloc[0], "bars": int(len(seg)),
            "complete": bool(complete), "open": float(seg["open"].iloc[0]), "close": float(seg["close"].iloc[-1]),
            "high": float(sh), "low": float(sl), "ib_high": float(ib_h), "ib_low": float(ib_l),
            "poc": vp.poc, "vah": vp.vah, "val": vp.val, "volume": float(seg["volume"].sum()),
            "delta": float(seg["delta"].sum()) if seg["delta"].notna().all() else None,
            "profile_method": vp.method,
            "tpo": {k: v for k, v in tpo.to_dict().items() if k != "rows"},
        }
        if prev_summary:
            summary["va_migration"] = classify_va_migration(
                (prev_summary["val"], prev_summary["poc"], prev_summary["vah"]), (vp.val, vp.poc, vp.vah))
            summary["va_overlap"] = va_overlap_ratio((prev_summary["val"], prev_summary["vah"]), (vp.val, vp.vah))
            summary["auction_type"] = ("balance" if summary["va_overlap"] >= params.balance_overlap
                                       else "imbalance")
        sessions.append(summary)
        if complete:
            prev_summary = summary

    for k, v in cols.items():
        if k not in ("pdh", "pdl", "pwh", "pwl"):
            df[k] = v
    df["ib_complete"] = ib_complete
    df["va_migration"] = migration
    for k, v in prev_tails.items():
        df[k] = v

    # Previous local day / week extremes (completed periods only)
    for key, hi_col, lo_col in (("local_date", "pdh", "pdl"), ("week_start", "pwh", "pwl")):
        g = df.groupby(key, sort=True).agg(h=("high", "max"), l=("low", "min"))
        prev = g.shift(1)
        df[hi_col] = df[key].map(prev["h"])
        df[lo_col] = df[key].map(prev["l"])

    _add_events(df, params)
    return df, sessions


def _add_events(df: pd.DataFrame, p: AMTParams) -> None:
    c, h, l, o = df["close"], df["high"], df["low"], df["open"]
    tol = (df["atr"] * p.level_tolerance_atr).fillna(0)
    vah, val, poc = df["prev_vah"], df["prev_val"], df["prev_poc"]
    above = (c > vah).astype(int)
    below = (c < val).astype(int)
    df["accept_above_vah"] = above.rolling(p.accept_bars, min_periods=p.accept_bars).sum() == p.accept_bars
    df["accept_below_val"] = below.rolling(p.accept_bars, min_periods=p.accept_bars).sum() == p.accept_bars
    df["reject_above_vah"] = (h > vah + tol) & (c < vah) & ~df["accept_above_vah"].shift(1, fill_value=False)
    df["reject_below_val"] = (l < val - tol) & (c > val) & ~df["accept_below_val"].shift(1, fill_value=False)
    df["poc_reject_bull"] = (o > poc) & (l <= poc + tol) & (c > poc + tol) & (c > o)
    df["poc_reject_bear"] = (o < poc) & (h >= poc - tol) & (c < poc - tol) & (c < o)

    L = p.failed_auction_lookback
    ref_h, ref_l = df["prev_high"], df["prev_low"]
    broke_h = (h > ref_h).astype(int).rolling(L, min_periods=1).max() > 0
    broke_l = (l < ref_l).astype(int).rolling(L, min_periods=1).max() > 0
    closes_above = (c > ref_h).astype(int).rolling(L, min_periods=1).sum()
    closes_below = (c < ref_l).astype(int).rolling(L, min_periods=1).sum()
    fa_h = broke_h & (closes_above < p.accept_bars) & (c < ref_h) & (h.rolling(2, min_periods=1).max() > ref_h)
    fa_l = broke_l & (closes_below < p.accept_bars) & (c > ref_l) & (l.rolling(2, min_periods=1).min() < ref_l)
    df["failed_auction_high"] = fa_h & ~fa_h.shift(1, fill_value=False)
    df["failed_auction_low"] = fa_l & ~fa_l.shift(1, fill_value=False)

    inside_prev_va = (c >= val) & (c <= vah)
    state = np.where(df["accept_above_vah"], "imbalance_up",
             np.where(df["accept_below_val"], "imbalance_down",
             np.where(inside_prev_va & (df["va_overlap"] >= p.balance_overlap), "balance", "transition")))
    state = np.where(vah.isna(), "unknown", state)
    df["auction_state"] = state


def amt_levels_snapshot(features: pd.DataFrame) -> dict:
    """Latest bar's reference levels for display/overlays."""
    if features.empty:
        return {}
    r = features.iloc[-1]
    keys = ["s_high", "s_low", "ib_high", "ib_low", "ib_complete", "dpoc", "dval", "dvah", "vwap", "prev_poc",
            "prev_val", "prev_vah", "prev_high", "prev_low", "pdh", "pdl", "pwh", "pwl", "va_migration",
            "va_overlap", "auction_state", "accept_above_vah", "accept_below_val"]
    out = {}
    for k in keys:
        v = r.get(k)
        if isinstance(v, (np.bool_, bool)):
            out[k] = bool(v)
        elif isinstance(v, (float, np.floating)):
            out[k] = None if np.isnan(v) else float(v)
        else:
            out[k] = v
    return out
