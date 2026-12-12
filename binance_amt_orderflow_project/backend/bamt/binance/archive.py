"""Read-only downloader for Binance's public historical archive (data.binance.vision).

This client cannot sign requests, never receives credentials and can only fetch from
``https://data.binance.vision``. It is used for backtesting history beyond what the
demo REST endpoints return. Files are verified against the published ``.CHECKSUM``
(SHA-256) when available.

Paths (USDⓈ-M futures):
    data/futures/um/daily/klines/{SYMBOL}/{INTERVAL}/{SYMBOL}-{INTERVAL}-{YYYY-MM-DD}.zip
    data/futures/um/monthly/klines/{SYMBOL}/{INTERVAL}/{SYMBOL}-{INTERVAL}-{YYYY-MM}.zip
    data/futures/um/daily/aggTrades/{SYMBOL}/{SYMBOL}-aggTrades-{YYYY-MM-DD}.zip
"""

from __future__ import annotations

import csv
import hashlib
import io
import zipfile

import httpx

from ..config import ARCHIVE_HOST, assert_archive_url

BASE = f"https://{ARCHIVE_HOST}/data/futures/um"


def kline_url(symbol: str, interval: str, period: str, date: str) -> str:
    return assert_archive_url(f"{BASE}/{period}/klines/{symbol}/{interval}/{symbol}-{interval}-{date}.zip")


def agg_trades_url(symbol: str, date: str) -> str:
    return assert_archive_url(f"{BASE}/daily/aggTrades/{symbol}/{symbol}-aggTrades-{date}.zip")


def parse_kline_csv(text: str) -> list[dict]:
    rows = []
    for rec in csv.reader(io.StringIO(text)):
        if not rec or not rec[0].strip().lstrip("-").isdigit():
            continue  # header row (newer archive files have one)
        rows.append({
            "open_time": int(rec[0]), "open": float(rec[1]), "high": float(rec[2]), "low": float(rec[3]),
            "close": float(rec[4]), "volume": float(rec[5]), "close_time": int(rec[6]),
            "quote_volume": float(rec[7]), "trades": int(rec[8]), "taker_buy_volume": float(rec[9]),
        })
    return rows


def parse_agg_trades_csv(text: str) -> list[dict]:
    """Columns: agg_trade_id, price, quantity, first_trade_id, last_trade_id, transact_time, is_buyer_maker."""
    rows = []
    for rec in csv.reader(io.StringIO(text)):
        if not rec or not rec[0].strip().isdigit():
            continue
        rows.append({"a": int(rec[0]), "p": float(rec[1]), "q": float(rec[2]), "T": int(rec[5]),
                     "m": rec[6].strip().lower() == "true"})
    return rows


async def fetch_zip_csv(url: str, client: httpx.AsyncClient | None = None, verify_checksum: bool = True) -> str:
    assert_archive_url(url)
    own = client is None
    client = client or httpx.AsyncClient(timeout=60)
    try:
        resp = await client.get(url)
        if resp.status_code == 404:
            raise FileNotFoundError(url)
        resp.raise_for_status()
        blob = resp.content
        if verify_checksum:
            chk = await client.get(url + ".CHECKSUM")
            if chk.status_code == 200:
                expected = chk.text.split()[0].strip().lower()
                actual = hashlib.sha256(blob).hexdigest()
                if expected != actual:
                    raise ValueError(f"Checksum mismatch for {url}")
        with zipfile.ZipFile(io.BytesIO(blob)) as zf:
            name = zf.namelist()[0]
            return zf.read(name).decode()
    finally:
        if own:
            await client.aclose()
