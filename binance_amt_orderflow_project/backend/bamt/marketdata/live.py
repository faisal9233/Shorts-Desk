"""Live market data from the Binance demo stream host.

Per symbol it subscribes to:
    <symbol>@kline_<interval>   closed bars (``k.x == true``) incl. taker-buy volume ``k.V``
    <symbol>@aggTrade           aggressor-side trades -> live footprint, large trades
    <symbol>@depth@100ms        diff depth -> synchronised local order book

At start-up (and after reconnects) it back-fills recent closed klines over REST and
re-synchronises the order book from a REST snapshot. At each bar close it records the
book state (imbalance and near-touch depth change over the bar). These *observed*
book metrics feed the absorption model's order-book confirmation component live.
"""

from __future__ import annotations

import asyncio
import logging
import time
from collections import deque
from typing import Awaitable, Callable

import pandas as pd

from ..binance.orderbook import OrderBook, OrderBookOutOfSync
from ..binance.rest import BinanceDemoClient
from ..binance.ws import StreamClient
from .bars import INTERVAL_MS, FootprintBar, bars_from_klines, bucket_price, suggest_bucket

log = logging.getLogger("bamt.marketdata")

BarCloseHandler = Callable[[str], Awaitable[None]]


class SymbolState:
    def __init__(self, symbol: str, interval: str, max_bars: int = 1500):
        self.symbol = symbol
        self.interval = interval
        self.bars: list[dict] = []
        self.max_bars = max_bars
        self.book = OrderBook(symbol)
        self.footprints: deque[FootprintBar] = deque(maxlen=200)
        self.current_fp: FootprintBar | None = None
        self.bucket: float | None = None
        self.trade_sizes: deque[float] = deque(maxlen=5000)
        self.large_trades: deque[dict] = deque(maxlen=200)
        self.book_at_open: tuple[float, float] | None = None
        self.book_rows: dict[int, dict] = {}
        self.last_price: float | None = None
        self.last_trade_ts: float | None = None
        self.forming: dict | None = None

    def frame(self) -> pd.DataFrame:
        return bars_from_klines(self.bars)

    def book_frame(self) -> pd.DataFrame:
        if not self.book_rows:
            return pd.DataFrame()
        return pd.DataFrame(list(self.book_rows.values()))


class MarketDataService:
    def __init__(self, client: BinanceDemoClient, ws_base: str, on_bar_close: BarCloseHandler | None = None,
                 stream_factory=StreamClient):
        self.client = client
        self.ws_base = ws_base
        self.on_bar_close = on_bar_close
        self.stream_factory = stream_factory
        self.symbols: dict[str, SymbolState] = {}
        self.interval = "5m"
        self.stream: StreamClient | None = None
        self.running = False
        self.errors: deque[str] = deque(maxlen=50)
        self._resync_tasks: dict[str, asyncio.Task] = {}

    # ------------------------------------------------------------------ lifecycle
    async def start(self, symbols: list[str], interval: str) -> None:
        await self.stop()
        if interval not in INTERVAL_MS:
            raise ValueError(f"Unsupported interval {interval}")
        self.interval = interval
        self.symbols = {s.upper(): SymbolState(s.upper(), interval) for s in symbols}
        for st in self.symbols.values():
            await self._backfill(st)
        streams = []
        for s in self.symbols:
            lo = s.lower()
            streams += [f"{lo}@kline_{interval}", f"{lo}@aggTrade", f"{lo}@depth@100ms"]
        self.stream = self.stream_factory(streams, self._on_message, base_url=self.ws_base,
                                          on_reconnect=self._on_reconnect)
        self.stream.start()
        self.running = True
        for st in self.symbols.values():
            self._schedule_resync(st)

    async def stop(self) -> None:
        self.running = False
        if self.stream:
            await self.stream.stop()
            self.stream = None
        for t in self._resync_tasks.values():
            t.cancel()
        self._resync_tasks.clear()

    async def _backfill(self, st: SymbolState) -> None:
        kl = await self.client.klines(st.symbol, self.interval, limit=1000)
        now_ms = int(time.time() * 1000)
        st.bars = [k for k in kl if k["close_time"] < now_ms][-st.max_bars:]
        if st.bars:
            st.last_price = st.bars[-1]["close"]
            st.bucket = suggest_bucket(st.last_price)

    async def _on_reconnect(self) -> None:
        for st in self.symbols.values():
            try:
                await self._backfill(st)
            except Exception as exc:
                self.errors.append(f"backfill {st.symbol}: {exc}")
            st.book.reset()
            self._schedule_resync(st)

    def _schedule_resync(self, st: SymbolState) -> None:
        task = self._resync_tasks.get(st.symbol)
        if task and not task.done():
            return
        self._resync_tasks[st.symbol] = asyncio.create_task(self._resync(st))

    async def _resync(self, st: SymbolState) -> None:
        for attempt in range(5):
            await asyncio.sleep(1.0 + attempt)  # let some diff events buffer first
            try:
                snap = await self.client.depth(st.symbol, limit=1000)
                st.book.apply_snapshot(snap)
                return
            except OrderBookOutOfSync as exc:
                self.errors.append(str(exc))
            except Exception as exc:
                self.errors.append(f"depth snapshot {st.symbol}: {exc}")

    # ------------------------------------------------------------------ messages
    async def _on_message(self, stream: str, data: dict) -> None:
        etype = data.get("e")
        st = self.symbols.get(str(data.get("s", "")).upper())
        if st is None:
            return
        if etype == "depthUpdate":
            try:
                st.book.on_event(data)
            except OrderBookOutOfSync as exc:
                self.errors.append(str(exc))
                st.book.reset()
                st.book.on_event(data)  # buffer it for the next snapshot
                self._schedule_resync(st)
        elif etype == "aggTrade":
            self._on_trade(st, data)
        elif etype == "kline":
            await self._on_kline(st, data["k"])

    def _on_trade(self, st: SymbolState, t: dict) -> None:
        price, qty, ts = float(t["p"]), float(t["q"]), int(t["T"])
        st.last_price = price
        st.last_trade_ts = time.time()
        st.bucket = st.bucket or suggest_bucket(price)
        ms = INTERVAL_MS[self.interval]
        start = ts // ms * ms
        if st.current_fp is None or st.current_fp.open_time != start:
            if st.current_fp is not None:
                st.footprints.append(st.current_fp)
            st.current_fp = FootprintBar(open_time=start, close_time=start + ms - 1)
        threshold = None
        if len(st.trade_sizes) >= 200:
            sizes = sorted(st.trade_sizes)
            threshold = sizes[int(0.995 * (len(sizes) - 1))]
        st.current_fp.add(price, qty, bool(t["m"]), st.bucket, ts, threshold)
        if threshold is not None and qty >= threshold:
            st.large_trades.append({"ts": ts, "price": price, "qty": qty, "side": "sell" if t["m"] else "buy",
                                    "threshold": threshold})
        st.trade_sizes.append(qty)

    async def _on_kline(self, st: SymbolState, k: dict) -> None:
        bar = {"open_time": int(k["t"]), "close_time": int(k["T"]), "open": float(k["o"]), "high": float(k["h"]),
               "low": float(k["l"]), "close": float(k["c"]), "volume": float(k["v"]), "quote_volume": float(k["q"]),
               "trades": int(k["n"]), "taker_buy_volume": float(k["V"])}
        if st.book_at_open is None and st.book.synced:
            st.book_at_open = st.book.depth_within(0.002)
        if not k.get("x"):
            st.forming = bar
            return
        st.forming = None
        if st.bars and st.bars[-1]["open_time"] == bar["open_time"]:
            st.bars[-1] = bar
        else:
            st.bars.append(bar)
            st.bars = st.bars[-st.max_bars:]
        if st.book.synced:
            bid_now, ask_now = st.book.depth_within(0.002)
            b0, a0 = st.book_at_open or (bid_now, ask_now)
            st.book_rows[bar["open_time"]] = {
                "open_time": bar["open_time"], "book_imbalance": st.book.imbalance(10),
                "bid_depth_change": bid_now - b0, "ask_depth_change": ask_now - a0}
            if len(st.book_rows) > 2000:
                for key in sorted(st.book_rows)[:-2000]:
                    st.book_rows.pop(key, None)
        st.book_at_open = None
        if self.on_bar_close:
            try:
                await self.on_bar_close(st.symbol)
            except Exception as exc:
                log.exception("bar-close handler failed: %s", exc)
                self.errors.append(f"bar-close handler: {exc}")

    # ------------------------------------------------------------------ status
    def data_age_s(self, symbol: str | None = None) -> float | None:
        if not self.stream or not self.stream.last_message_ts:
            return None
        return time.time() - self.stream.last_message_ts

    def status(self) -> dict:
        return {
            "running": self.running, "interval": self.interval,
            "stream": self.stream.status() if self.stream else None,
            "symbols": {s: {"bars": len(st.bars), "last_price": st.last_price, "book_synced": st.book.synced,
                            "book_resyncs": st.book.resync_count, "bucket": st.bucket,
                            "footprint_bars": len(st.footprints) + (1 if st.current_fp else 0)}
                        for s, st in self.symbols.items()},
            "recent_errors": list(self.errors)[-10:],
        }

    def footprint(self, symbol: str, bars: int = 20) -> list[FootprintBar]:
        st = self.symbols.get(symbol.upper())
        if not st:
            return []
        out = list(st.footprints)[-bars:]
        if st.current_fp:
            out.append(st.current_fp)
        return out[-bars:]


__all__ = ["MarketDataService", "SymbolState", "bucket_price"]
