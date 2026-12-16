"""Volume Profile and Market Profile (TPO) calculations.

Calculation methods (also documented in docs/AMT_CALCULATIONS.md):

Volume at price
    * From trades/footprint (observed): each trade's quantity is added to its price bucket.
    * From candles (ESTIMATE): each candle's volume is spread uniformly over every bucket
      between its low and high. Candles do not report where volume traded; this is the
      standard approximation and is labelled ``estimated`` everywhere it is used.

Point of Control (POC)
    Bucket with the largest volume. Ties: the bucket closest to the midpoint of the
    profile's range; if still tied, the lower price.

Value Area (VA, default 70%)
    CBOT two-row method: start at the POC, compare the summed volume of the next two
    buckets above with the next two below, add the larger pair, repeat until the area
    holds >= 70% of total volume. Equal pairs: both are added. At an edge, a single
    available bucket (or nothing) is used for that side. VAH/VAL are the upper/lower
    bucket prices included in the area (bucket lower bound + bucket size for VAH).

TPO profile
    The session is cut into ``tpo_minutes`` periods (letters A, B, ...). A bucket gets one
    TPO for each period in which any bar's [low, high] covered it. Reliability requires
    bars no longer than the TPO period; otherwise ``reliable`` is False.

Single prints / excess
    Using TPO counts: runs of buckets with exactly one TPO. A run touching the session
    high (low) of at least ``min_excess_buckets`` buckets is *excess high (low)* — an
    auction tail showing the market rejected those prices aggressively. Interior runs of
    at least ``min_single_print_buckets`` buckets are *single prints*. A session extreme
    with >= 2 TPOs and no tail is a *poor high/low* (unfinished auction).
"""

from __future__ import annotations

import math
import string
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

TPO_LETTERS = string.ascii_uppercase + string.ascii_lowercase


@dataclass
class Profile:
    base: float  # lowest bucket lower bound
    bucket: float
    volumes: np.ndarray
    method: str
    poc: float | None = None
    vah: float | None = None
    val: float | None = None
    total: float = 0.0
    va_pct: float = 0.70

    @property
    def prices(self) -> np.ndarray:
        return self.base + np.arange(len(self.volumes)) * self.bucket

    def to_dict(self, max_rows: int = 400) -> dict:
        prices, vols = self.prices, self.volumes
        rows = [{"price": round(float(p), 10), "volume": float(v)} for p, v in zip(prices, vols) if v > 0]
        if len(rows) > max_rows:
            step = math.ceil(len(rows) / max_rows)
            rows = rows[::step]
        return {"poc": self.poc, "vah": self.vah, "val": self.val, "total_volume": self.total,
                "bucket": self.bucket, "method": self.method, "value_area_pct": self.va_pct, "rows": rows}


def _grid(low: float, high: float, bucket: float) -> tuple[float, int]:
    base = math.floor(low / bucket + 1e-9) * bucket
    n = int(math.floor(high / bucket + 1e-9) - math.floor(low / bucket + 1e-9)) + 1
    return base, max(n, 1)


def distribute_candle(volumes: np.ndarray, base: float, bucket: float, low: float, high: float, vol: float) -> None:
    """Add ``vol`` spread uniformly across buckets covering [low, high] (estimate)."""
    i0 = int(math.floor((low - base) / bucket + 1e-9))
    i1 = int(math.floor((high - base) / bucket + 1e-9))
    i0 = max(i0, 0)
    i1 = min(i1, len(volumes) - 1)
    if i1 < i0 or vol <= 0 or not math.isfinite(vol):
        return
    volumes[i0:i1 + 1] += vol / (i1 - i0 + 1)


def poc_index(volumes: np.ndarray) -> int | None:
    if volumes.size == 0 or volumes.max() <= 0:
        return None
    mx = volumes.max()
    candidates = np.flatnonzero(np.isclose(volumes, mx, rtol=1e-12, atol=0))
    nz = np.flatnonzero(volumes > 0)
    mid = (nz[0] + nz[-1]) / 2.0
    return int(min(candidates, key=lambda i: (abs(i - mid), i)))


def value_area_indices(volumes: np.ndarray, pct: float = 0.70) -> tuple[int, int] | None:
    p = poc_index(volumes)
    if p is None:
        return None
    total = float(volumes.sum())
    target = total * pct
    lo = hi = p
    acc = float(volumes[p])
    n = len(volumes)
    vols = volumes.tolist()
    while acc < target - 1e-12 and (lo > 0 or hi < n - 1):
        up_idx = [i for i in (hi + 1, hi + 2) if i < n]
        dn_idx = [i for i in (lo - 1, lo - 2) if i >= 0]
        up = sum(vols[i] for i in up_idx) if up_idx else -1.0
        dn = sum(vols[i] for i in dn_idx) if dn_idx else -1.0
        if up > dn:
            hi = up_idx[-1]
            acc += up
        elif dn > up:
            lo = dn_idx[-1]
            acc += dn
        else:  # tie (including both zero): take both sides
            if up_idx:
                hi = up_idx[-1]
                acc += max(up, 0.0)
            if dn_idx:
                lo = dn_idx[-1]
                acc += max(dn, 0.0)
    return lo, hi


def finalize(profile: Profile) -> Profile:
    profile.total = float(profile.volumes.sum())
    p = poc_index(profile.volumes)
    if p is None:
        return profile
    profile.poc = float(profile.base + (p + 0.5) * profile.bucket)
    lo, hi = value_area_indices(profile.volumes, profile.va_pct)  # type: ignore[misc]
    profile.val = float(profile.base + lo * profile.bucket)
    profile.vah = float(profile.base + (hi + 1) * profile.bucket)
    return profile


def volume_profile_from_bars(df: pd.DataFrame, bucket: float, va_pct: float = 0.70) -> Profile:
    """Estimated volume profile from candles (uniform distribution over each candle's range)."""
    if df.empty:
        return Profile(0.0, bucket, np.zeros(0), "estimated: candle range distribution", va_pct=va_pct)
    base, n = _grid(float(df["low"].min()), float(df["high"].max()), bucket)
    vols = np.zeros(n)
    for lo, hi, v in zip(df["low"].to_numpy(), df["high"].to_numpy(), df["volume"].to_numpy()):
        distribute_candle(vols, base, bucket, float(lo), float(hi), float(v))
    return finalize(Profile(base, bucket, vols, "estimated: candle range distribution", va_pct=va_pct))


def volume_profile_from_levels(levels: dict[float, float], bucket: float, va_pct: float = 0.70) -> Profile:
    """Observed volume profile from traded volume per price bucket."""
    if not levels:
        return Profile(0.0, bucket, np.zeros(0), "observed: traded volume at price", va_pct=va_pct)
    base, n = _grid(min(levels), max(levels), bucket)
    vols = np.zeros(n)
    for price, vol in levels.items():
        i = int(math.floor((price - base) / bucket + 1e-9))
        if 0 <= i < n:
            vols[i] += vol
    return finalize(Profile(base, bucket, vols, "observed: traded volume at price", va_pct=va_pct))


@dataclass
class TPOProfile:
    base: float
    bucket: float
    counts: np.ndarray
    letters: list[str]
    reliable: bool
    poc: float | None = None
    vah: float | None = None
    val: float | None = None
    excess_high: dict | None = None
    excess_low: dict | None = None
    single_prints: list[dict] = field(default_factory=list)
    poor_high: bool = False
    poor_low: bool = False
    note: str = ""

    def to_dict(self) -> dict:
        prices = self.base + np.arange(len(self.counts)) * self.bucket
        rows = [{"price": float(p), "tpo": int(c), "letters": l}
                for p, c, l in zip(prices, self.counts, self.letters) if c > 0]
        return {"poc": self.poc, "vah": self.vah, "val": self.val, "reliable": self.reliable,
                "excess_high": self.excess_high, "excess_low": self.excess_low,
                "single_prints": self.single_prints, "poor_high": self.poor_high, "poor_low": self.poor_low,
                "bucket": self.bucket, "note": self.note, "rows": rows[::-1]}


def tpo_profile(df: pd.DataFrame, session_start_ms: int, bucket: float, tpo_minutes: int = 30,
                bar_ms: int | None = None, va_pct: float = 0.70, min_excess_buckets: int = 2,
                min_single_print_buckets: int = 2) -> TPOProfile:
    if df.empty:
        return TPOProfile(0, bucket, np.zeros(0, dtype=int), [], False, note="no data")
    tpo_ms = tpo_minutes * 60_000
    if bar_ms is None and len(df) > 1:
        bar_ms = int(np.median(np.diff(df["open_time"].to_numpy())))
    reliable = bar_ms is not None and bar_ms <= tpo_ms
    base, n = _grid(float(df["low"].min()), float(df["high"].max()), bucket)
    marks: list[set[int]] = [set() for _ in range(n)]
    for ot, lo, hi in zip(df["open_time"].to_numpy(), df["low"].to_numpy(), df["high"].to_numpy()):
        period = int((int(ot) - session_start_ms) // tpo_ms)
        i0 = max(int(math.floor((lo - base) / bucket + 1e-9)), 0)
        i1 = min(int(math.floor((hi - base) / bucket + 1e-9)), n - 1)
        for i in range(i0, i1 + 1):
            marks[i].add(period)
    counts = np.array([len(m) for m in marks], dtype=int)
    letters = ["".join(TPO_LETTERS[p % len(TPO_LETTERS)] for p in sorted(m)) for m in marks]
    prof = TPOProfile(base, bucket, counts, letters, reliable,
                      note="" if reliable else "Bars are longer than the TPO period; TPO counts are not reliable.")
    vol_like = counts.astype(float)
    p = poc_index(vol_like)
    if p is not None:
        prof.poc = float(base + (p + 0.5) * bucket)
        lo_i, hi_i = value_area_indices(vol_like, va_pct)  # type: ignore[misc]
        prof.val = float(base + lo_i * bucket)
        prof.vah = float(base + (hi_i + 1) * bucket)
    # Tails (excess) and interior single prints
    top = n - 1
    run = 0
    while top - run >= 0 and counts[top - run] == 1:
        run += 1
    if run >= min_excess_buckets:
        prof.excess_high = {"from": float(base + (top - run + 1) * bucket), "to": float(base + n * bucket), "buckets": run}
    elif counts[top] >= 2:
        prof.poor_high = True
    run_lo = 0
    while run_lo < n and counts[run_lo] == 1:
        run_lo += 1
    if run_lo >= min_excess_buckets:
        prof.excess_low = {"from": float(base), "to": float(base + run_lo * bucket), "buckets": run_lo}
    elif counts[0] >= 2:
        prof.poor_low = True
    i = run_lo
    stop = n - (run if run else 0)
    while i < stop:
        if counts[i] == 1:
            j = i
            while j < stop and counts[j] == 1:
                j += 1
            if j - i >= min_single_print_buckets:
                prof.single_prints.append({"from": float(base + i * bucket), "to": float(base + j * bucket),
                                           "buckets": j - i})
            i = j
        else:
            i += 1
    return prof


def classify_va_migration(prev: tuple[float, float, float] | None, cur: tuple[float, float, float] | None) -> str:
    """Compare (val, poc, vah) of the current vs previous value area."""
    if not prev or not cur or None in prev or None in cur:
        return "unknown"
    pval, ppoc, pvah = prev
    cval, cpoc, cvah = cur
    if cval > pvah:
        return "higher"  # non-overlapping, value migrated up
    if cvah < pval:
        return "lower"
    if cval >= pval and cvah <= pvah:
        return "inside"
    if cval <= pval and cvah >= pvah:
        return "outside"
    return "overlapping_higher" if cpoc >= ppoc else "overlapping_lower"


def va_overlap_ratio(prev: tuple[float, float], cur: tuple[float, float]) -> float:
    """Share of the current VA width that overlaps the previous VA (0..1)."""
    lo, hi = max(prev[0], cur[0]), min(prev[1], cur[1])
    width = cur[1] - cur[0]
    return max(0.0, hi - lo) / width if width > 0 else 0.0
