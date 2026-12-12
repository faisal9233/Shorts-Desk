"""Bar construction with explicit data-provenance labels.

Two sources produce bars:

* **Klines** (``/fapi/v1/klines`` or archive). Binance reports *taker buy base volume*
  per candle, so per-bar buy (aggressive buying) and sell (aggressive selling) volume
  and therefore per-bar delta are **observed aggregates**. Klines do NOT say at which
  prices that volume traded, so klines cannot produce a footprint. Volume-at-price from
  klines is an **estimate** (see ``amt.profile``).
* **Aggregate trades** (``@aggTrade`` stream, ``/fapi/v1/aggTrades``, archive). Each
  aggTrade has price, quantity and ``m`` (buyer is maker). ``m == True`` means the
  seller was the aggressor (market sell hitting the bid) -> *bid volume*.
  ``m == False`` means the buyer was the aggressor (market buy lifting the ask) ->
  *ask volume*. This produces an **observed** footprint.
"""

from __future__ import annotations

import math
from collections import defaultdict
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

INTERVAL_MS = {
    "1m": 60_000, "3m": 180_000, "5m": 300_000, "15m": 900_000, "30m": 1_800_000, "1h": 3_600_000,
    "2h": 7_200_000, "4h": 14_400_000, "6h": 21_600_000, "8h": 28_800_000, "12h": 43_200_000, "1d": 86_400_000,
}

BAR_COLUMNS = ["open_time", "open", "high", "low", "close", "volume", "buy_volume", "sell_volume", "delta",
               "trades", "close_time"]


def bars_from_klines(klines: list[dict]) -> pd.DataFrame:
    if not klines:
        return pd.DataFrame(columns=BAR_COLUMNS + ["flow_source"])
    df = pd.DataFrame(klines)
    df = df.sort_values("open_time").drop_duplicates("open_time", keep="last").reset_index(drop=True)
    if "taker_buy_volume" in df and df["taker_buy_volume"].notna().all():
        df["buy_volume"] = df["taker_buy_volume"].astype(float)
        df["flow_source"] = "observed: kline taker-buy aggregate"
    else:
        df["buy_volume"] = np.nan
        df["flow_source"] = "unavailable"
    df["sell_volume"] = df["volume"] - df["buy_volume"]
    df["delta"] = df["buy_volume"] - df["sell_volume"]
    if "trades" not in df:
        df["trades"] = 0
    return df[BAR_COLUMNS + ["flow_source"]].astype({"open_time": "int64", "close_time": "int64"})


@dataclass
class FootprintBar:
    open_time: int
    close_time: int
    open: float = math.nan
    high: float = -math.inf
    low: float = math.inf
    close: float = math.nan
    volume: float = 0.0
    buy_volume: float = 0.0
    sell_volume: float = 0.0
    trades: int = 0
    # price bucket -> [bid volume (aggressive sells), ask volume (aggressive buys)]
    levels: dict[float, list[float]] = field(default_factory=lambda: defaultdict(lambda: [0.0, 0.0]))
    large_trades: list[dict] = field(default_factory=list)

    def add(self, price: float, qty: float, buyer_is_maker: bool, bucket: float, ts: int,
            large_threshold: float | None = None) -> None:
        if math.isnan(self.open):
            self.open = price
        self.high = max(self.high, price)
        self.low = min(self.low, price)
        self.close = price
        self.volume += qty
        self.trades += 1
        key = bucket_price(price, bucket)
        if buyer_is_maker:
            self.sell_volume += qty
            self.levels[key][0] += qty
        else:
            self.buy_volume += qty
            self.levels[key][1] += qty
        if large_threshold is not None and qty >= large_threshold:
            self.large_trades.append({"ts": ts, "price": price, "qty": qty,
                                      "side": "sell" if buyer_is_maker else "buy"})

    @property
    def delta(self) -> float:
        return self.buy_volume - self.sell_volume

    def to_row(self) -> dict:
        return {"open_time": self.open_time, "open": self.open, "high": self.high, "low": self.low,
                "close": self.close, "volume": self.volume, "buy_volume": self.buy_volume,
                "sell_volume": self.sell_volume, "delta": self.delta, "trades": self.trades,
                "close_time": self.close_time, "flow_source": "observed: aggTrade aggressor side"}

    def footprint(self) -> list[dict]:
        return [{"price": p, "bid_volume": v[0], "ask_volume": v[1], "delta": v[1] - v[0]}
                for p, v in sorted(self.levels.items(), key=lambda x: -x[0])]


def bucket_price(price: float, bucket: float) -> float:
    return round(math.floor(price / bucket + 1e-9) * bucket, 10)


def build_footprint_bars(trades: list[dict], interval: str, bucket: float,
                         large_threshold: float | None = None) -> list[FootprintBar]:
    """Aggregate aggTrades (dicts with keys p, q, m, T) into footprint bars."""
    ms = INTERVAL_MS[interval]
    bars: dict[int, FootprintBar] = {}
    for t in sorted(trades, key=lambda x: x["T"]):
        start = int(t["T"]) // ms * ms
        bar = bars.get(start)
        if bar is None:
            bar = bars[start] = FootprintBar(open_time=start, close_time=start + ms - 1)
        bar.add(float(t["p"]), float(t["q"]), bool(t["m"]), bucket, int(t["T"]), large_threshold)
    return [bars[k] for k in sorted(bars)]


def footprint_bars_to_df(bars: list[FootprintBar]) -> pd.DataFrame:
    if not bars:
        return pd.DataFrame(columns=BAR_COLUMNS + ["flow_source"])
    return pd.DataFrame([b.to_row() for b in bars])


def resample_bars(df: pd.DataFrame, interval: str) -> pd.DataFrame:
    """Aggregate fine bars into a coarser interval (only complete-source data)."""
    ms = INTERVAL_MS[interval]
    g = df.assign(_k=(df["open_time"] // ms) * ms).groupby("_k", sort=True)
    out = pd.DataFrame({
        "open_time": g["open_time"].first().index.astype("int64"),
        "open": g["open"].first().values, "high": g["high"].max().values, "low": g["low"].min().values,
        "close": g["close"].last().values, "volume": g["volume"].sum().values,
        "buy_volume": g["buy_volume"].sum(min_count=1).values, "sell_volume": g["sell_volume"].sum(min_count=1).values,
        "trades": g["trades"].sum().values,
    })
    out["delta"] = out["buy_volume"] - out["sell_volume"]
    out["close_time"] = out["open_time"] + ms - 1
    out["flow_source"] = df["flow_source"].iloc[0] if "flow_source" in df and len(df) else "unavailable"
    return out[BAR_COLUMNS + ["flow_source"]]


def atr(df: pd.DataFrame, n: int = 14) -> pd.Series:
    """Wilder ATR using only data up to each bar (no look-ahead)."""
    prev_close = df["close"].shift(1)
    tr = pd.concat([df["high"] - df["low"], (df["high"] - prev_close).abs(), (df["low"] - prev_close).abs()],
                   axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()


def suggest_bucket(price: float) -> float:
    """Default price bucket ≈ 0.02% of price rounded to a 1/2/5 step (configurable per symbol)."""
    raw = price * 0.0002
    exp = 10 ** math.floor(math.log10(raw))
    for m in (1, 2, 5, 10):
        if raw <= m * exp:
            return m * exp
    return 10 * exp
