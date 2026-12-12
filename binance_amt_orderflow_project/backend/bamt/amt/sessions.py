"""Configurable trading sessions.

Crypto trades 24/7, so there is no single correct "session". A session is defined by
an IANA time zone, a local start time and a duration. Examples:

* UTC day:            timezone="UTC", start="00:00", duration=1440
* Malaysia day:       timezone="Asia/Kuala_Lumpur", start="00:00", duration=1440 (= 16:00 UTC)
* Malaysia business:  timezone="Asia/Kuala_Lumpur", start="09:00", duration=480
* London cash-like:   timezone="Europe/London", start="08:00", duration=510 (DST handled by zoneinfo)

Each bar is assigned to the session whose window contains the bar's *open* time.
Bars outside a partial-day session get ``session_start = NaN`` and are excluded from
session statistics.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd


@dataclass
class SessionConfig:
    name: str = "UTC Daily"
    timezone: str = "UTC"
    start: str = "00:00"
    duration_minutes: int = 1440
    ib_minutes: int = 60
    tpo_minutes: int = 30
    value_area_pct: float = 0.70

    def __post_init__(self) -> None:
        ZoneInfo(self.timezone)  # raises for unknown zones
        hh, mm = self.start.split(":")
        if not (0 <= int(hh) < 24 and 0 <= int(mm) < 60):
            raise ValueError("start must be HH:MM")
        if not (15 <= self.duration_minutes <= 1440):
            raise ValueError("duration_minutes must be between 15 and 1440")
        if not (5 <= self.ib_minutes <= self.duration_minutes):
            raise ValueError("ib_minutes must be between 5 and the session duration")
        if not (0.5 <= self.value_area_pct < 1.0):
            raise ValueError("value_area_pct must be in [0.5, 1.0)")

    @property
    def start_minutes(self) -> int:
        hh, mm = self.start.split(":")
        return int(hh) * 60 + int(mm)

    def to_dict(self) -> dict:
        return asdict(self)


PRESETS = {
    "utc_daily": SessionConfig(),
    "malaysia_daily": SessionConfig(name="Malaysia Daily (MYT)", timezone="Asia/Kuala_Lumpur"),
    "malaysia_business": SessionConfig(name="Malaysia 09:00-17:00 MYT", timezone="Asia/Kuala_Lumpur",
                                       start="09:00", duration_minutes=480),
    "london": SessionConfig(name="London 08:00-16:30", timezone="Europe/London", start="08:00",
                            duration_minutes=510),
    "new_york": SessionConfig(name="New York 09:30-16:00", timezone="America/New_York", start="09:30",
                              duration_minutes=390, ib_minutes=60),
}


def assign_sessions(open_time_ms: pd.Series, cfg: SessionConfig) -> pd.DataFrame:
    """Return columns: session_start (UTC ms, float with NaN outside), local_date, week_start (UTC ms of local Monday)."""
    tz = ZoneInfo(cfg.timezone)
    ts = pd.to_datetime(open_time_ms.astype("int64"), unit="ms", utc=True).dt.tz_convert(tz)
    shifted = ts - pd.Timedelta(minutes=cfg.start_minutes)
    session_date = shifted.dt.normalize()  # local midnight (tz-aware) of the session's anchor date
    # Rebuild the local session start at wall-clock time (DST-correct).
    naive_start = session_date.dt.tz_localize(None) + pd.Timedelta(minutes=cfg.start_minutes)
    session_start = naive_start.dt.tz_localize(tz, ambiguous="NaT", nonexistent="shift_forward")
    elapsed_min = (ts - session_start).dt.total_seconds() / 60.0
    inside = (elapsed_min >= 0) & (elapsed_min < cfg.duration_minutes)
    # Unit-independent conversion (pandas may store ms/us/ns resolution).
    epoch = pd.Timestamp(0, tz="UTC")
    start_ms = (session_start.dt.tz_convert("UTC") - epoch) // pd.Timedelta(milliseconds=1)
    start_ms = start_ms.astype("float64").where(inside & session_start.notna(), np.nan)
    local_date = session_date.dt.tz_localize(None)
    week_start_local = local_date - pd.to_timedelta(local_date.dt.weekday, unit="D")
    return pd.DataFrame({
        "session_start": start_ms.values,
        "local_date": local_date.dt.strftime("%Y-%m-%d").values,
        "week_start": week_start_local.dt.strftime("%Y-%m-%d").values,
        "elapsed_min": elapsed_min.where(inside).values,
    }, index=open_time_ms.index)
