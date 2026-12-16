"""Historical data acquisition and caching.

Sources (all real exchange data; nothing is synthesised):

* ``demo_rest``: ``GET /fapi/v1/klines`` on demo-fapi.binance.com, paged 1500 bars per call.
  The demo environment's history may be shorter than production's; the coverage
  actually obtained is stored and reported.
* ``archive``: monthly/daily kline ZIPs from data.binance.vision (public, read-only,
  checksum-verified). Includes delisted symbols, which helps avoid survivorship bias.
* ``csv``: user-supplied files in Binance kline CSV format.

Funding history comes from ``GET /fapi/v1/fundingRate`` (public) on the demo host.
"""

from __future__ import annotations

import asyncio
import datetime as dt
import logging

import pandas as pd

from ..binance import archive
from ..binance.rest import BinanceDemoClient
from ..db import Database
from ..marketdata.bars import INTERVAL_MS, bars_from_klines

log = logging.getLogger("bamt.data")


async def download_demo_klines(client: BinanceDemoClient, db: Database, symbol: str, interval: str,
                               start_ms: int, end_ms: int, progress=None) -> dict:
    ms = INTERVAL_MS[interval]
    cursor = start_ms
    total = 0
    while cursor < end_ms:
        batch = await client.klines(symbol, interval, limit=1500, start_time=cursor, end_time=end_ms)
        now_ms = int(dt.datetime.now(dt.timezone.utc).timestamp() * 1000)
        closed = [k for k in batch if k["close_time"] < now_ms]  # never store a still-forming bar
        if closed:
            db.upsert_candles(symbol, interval, closed, "demo_rest")
            total += len(closed)
        if len(batch) < 1500:
            break
        cursor = batch[-1]["open_time"] + ms
        if progress:
            progress(total)
        await asyncio.sleep(0.25)  # stay well inside request-weight limits
    return {"symbol": symbol, "interval": interval, "source": "demo_rest", "bars": total}


def _months(start: dt.date, end: dt.date) -> list[str]:
    out, y, m = [], start.year, start.month
    while (y, m) <= (end.year, end.month):
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m > 12:
            y, m = y + 1, 1
    return out


async def download_archive_klines(db: Database, symbol: str, interval: str, start: dt.date, end: dt.date) -> dict:
    """Monthly files for complete past months, daily files for the current month."""
    total, missing = 0, []
    today = dt.datetime.now(dt.timezone.utc).date()
    import httpx

    async with httpx.AsyncClient(timeout=120) as http:
        for month in _months(start, end):
            y, m = map(int, month.split("-"))
            if (y, m) < (today.year, today.month):
                try:
                    text = await archive.fetch_zip_csv(archive.kline_url(symbol, interval, "monthly", month), http)
                    rows = [r for r in archive.parse_kline_csv(text)]
                    db.upsert_candles(symbol, interval, rows, "archive")
                    total += len(rows)
                    continue
                except FileNotFoundError:
                    pass
            # daily fallback
            day = dt.date(y, m, 1)
            while day.month == m and day <= min(end, today - dt.timedelta(days=1)):
                if day >= start:
                    try:
                        text = await archive.fetch_zip_csv(
                            archive.kline_url(symbol, interval, "daily", day.isoformat()), http)
                        rows = archive.parse_kline_csv(text)
                        db.upsert_candles(symbol, interval, rows, "archive")
                        total += len(rows)
                    except FileNotFoundError:
                        missing.append(day.isoformat())
                day += dt.timedelta(days=1)
    return {"symbol": symbol, "interval": interval, "source": "archive", "bars": total, "missing_days": missing[:50]}


async def download_funding(client: BinanceDemoClient, db: Database, symbol: str, start_ms: int, end_ms: int) -> int:
    cursor, total = start_ms, 0
    while cursor < end_ms:
        rows = await client.funding_rate_history(symbol, start_time=cursor, end_time=end_ms, limit=1000)
        if not rows:
            break
        db.upsert_funding(symbol, [(int(r["fundingTime"]), float(r["fundingRate"])) for r in rows])
        total += len(rows)
        if len(rows) < 1000:
            break
        cursor = int(rows[-1]["fundingTime"]) + 1
        await asyncio.sleep(0.25)
    return total


def import_kline_csv(db: Database, symbol: str, interval: str, text: str) -> int:
    rows = archive.parse_kline_csv(text)
    if not rows:
        raise ValueError("No kline rows found. Expected Binance kline CSV columns.")
    db.upsert_candles(symbol, interval, rows, "csv_import")
    return len(rows)


def load_bars(db: Database, symbol: str, interval: str, start_ms: int | None = None, end_ms: int | None = None) -> pd.DataFrame:
    rows = db.load_candles(symbol, interval, start_ms, end_ms)
    df = bars_from_klines(rows)
    return check_gaps(df, interval)


def check_gaps(df: pd.DataFrame, interval: str) -> pd.DataFrame:
    if len(df) > 1:
        gaps = (df["open_time"].diff().dropna() != INTERVAL_MS[interval]).sum()
        df.attrs["gaps"] = int(gaps)
    return df
