"""Local order book kept in sync with Binance USDⓈ-M diff-depth streams.

Synchronisation procedure (Binance USDⓈ-M "How to manage a local order book correctly"):

1. Open ``<symbol>@depth@100ms`` (or @500ms) and buffer events.
2. Fetch a snapshot from ``GET /fapi/v1/depth?limit=1000``.
3. Drop buffered events whose final update id ``u`` < snapshot ``lastUpdateId``.
4. The first applied event must satisfy ``U <= lastUpdateId AND u >= lastUpdateId``.
5. Every later event's ``pu`` must equal the previous event's ``u``; otherwise the book
   is out of sync and must be re-initialised from step 2.
6. Quantities are absolute; quantity 0 removes the level.

Every metric derived from this book is *directly observed* resting liquidity at the
time of the update. Resting orders can be cancelled (spoofed), so liquidity zones are
evidence, not guarantees.
"""

from __future__ import annotations

import statistics
import time
from dataclasses import dataclass, field


class OrderBookOutOfSync(RuntimeError):
    pass


@dataclass
class OrderBook:
    symbol: str
    bids: dict[float, float] = field(default_factory=dict)
    asks: dict[float, float] = field(default_factory=dict)
    last_update_id: int | None = None
    synced: bool = False
    buffer: list[dict] = field(default_factory=list)
    resync_count: int = 0
    last_event_ts: float | None = None
    max_buffer: int = 10_000

    # ------------------------------------------------------------------ sync
    def reset(self) -> None:
        self.bids.clear()
        self.asks.clear()
        self.last_update_id = None
        self.synced = False
        self.buffer.clear()

    def on_event(self, event: dict) -> bool:
        """Feed a raw depthUpdate event. Returns True if it was applied to the book.

        Raises OrderBookOutOfSync when a gap is detected; the caller must call
        :meth:`reset`, re-fetch a snapshot and call :meth:`apply_snapshot`.
        """
        self.last_event_ts = time.time()
        if not self.synced:
            self.buffer.append(event)
            if len(self.buffer) > self.max_buffer:
                self.buffer = self.buffer[-self.max_buffer:]
            return False
        if int(event["pu"]) != self.last_update_id:
            self.synced = False
            self.resync_count += 1
            raise OrderBookOutOfSync(
                f"{self.symbol}: gap detected (pu={event['pu']} != last u={self.last_update_id})")
        self._apply(event)
        return True

    def apply_snapshot(self, snapshot: dict) -> int:
        """Load a REST snapshot and replay valid buffered events. Returns events replayed."""
        last_id = int(snapshot["lastUpdateId"])
        self.bids = {float(p): float(q) for p, q in snapshot["bids"] if float(q) > 0}
        self.asks = {float(p): float(q) for p, q in snapshot["asks"] if float(q) > 0}
        self.last_update_id = last_id
        pending = [e for e in self.buffer if int(e["u"]) >= last_id]
        self.buffer.clear()
        replayed = 0
        first = True
        for event in pending:
            if first:
                if not (int(event["U"]) <= last_id <= int(event["u"])):
                    # Snapshot is older than the earliest buffered event: cannot bridge the gap.
                    self.synced = False
                    self.resync_count += 1
                    raise OrderBookOutOfSync(
                        f"{self.symbol}: first event U={event['U']} u={event['u']} does not bracket "
                        f"lastUpdateId={last_id}")
                first = False
            elif int(event["pu"]) != self.last_update_id:
                self.synced = False
                self.resync_count += 1
                raise OrderBookOutOfSync(f"{self.symbol}: gap while replaying buffer")
            self._apply(event)
            replayed += 1
        self.synced = True
        return replayed

    def _apply(self, event: dict) -> None:
        for p, q in event.get("b", []):
            price, qty = float(p), float(q)
            if qty == 0:
                self.bids.pop(price, None)
            else:
                self.bids[price] = qty
        for p, q in event.get("a", []):
            price, qty = float(p), float(q)
            if qty == 0:
                self.asks.pop(price, None)
            else:
                self.asks[price] = qty
        self.last_update_id = int(event["u"])

    # ------------------------------------------------------------------ views + metrics
    def top(self, n: int = 20) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
        bids = sorted(self.bids.items(), key=lambda x: -x[0])[:n]
        asks = sorted(self.asks.items(), key=lambda x: x[0])[:n]
        return bids, asks

    def best_bid(self) -> float | None:
        return max(self.bids) if self.bids else None

    def best_ask(self) -> float | None:
        return min(self.asks) if self.asks else None

    def mid(self) -> float | None:
        bb, ba = self.best_bid(), self.best_ask()
        return (bb + ba) / 2 if bb is not None and ba is not None else None

    def imbalance(self, levels: int = 10) -> float | None:
        """Order book imbalance in [-1, 1]: (bidQty - askQty) / (bidQty + askQty) over top N levels."""
        bids, asks = self.top(levels)
        b = sum(q for _, q in bids)
        a = sum(q for _, q in asks)
        return (b - a) / (b + a) if (a + b) > 0 else None

    def depth_within(self, pct: float) -> tuple[float, float]:
        """Total bid and ask quantity within ``pct`` (e.g. 0.002 = 0.2%) of mid."""
        mid = self.mid()
        if mid is None:
            return 0.0, 0.0
        lo, hi = mid * (1 - pct), mid * (1 + pct)
        return (sum(q for p, q in self.bids.items() if p >= lo), sum(q for p, q in self.asks.items() if p <= hi))

    def liquidity_zones(self, levels: int = 100, multiple: float = 4.0) -> list[dict]:
        """Resting levels whose size is >= ``multiple`` x the median level size (observed, may be spoofed)."""
        bids, asks = self.top(levels)
        sizes = [q for _, q in bids + asks]
        if len(sizes) < 5:
            return []
        median = statistics.median(sizes)
        zones = [{"side": "bid", "price": p, "qty": q, "x_median": q / median} for p, q in bids if q >= multiple * median]
        zones += [{"side": "ask", "price": p, "qty": q, "x_median": q / median} for p, q in asks if q >= multiple * median]
        return sorted(zones, key=lambda z: -z["qty"])

    def snapshot_metrics(self, levels: int = 20) -> dict:
        bids, asks = self.top(levels)
        near_bid, near_ask = self.depth_within(0.002)
        return {
            "symbol": self.symbol, "synced": self.synced, "last_update_id": self.last_update_id,
            "best_bid": self.best_bid(), "best_ask": self.best_ask(), "mid": self.mid(),
            "imbalance_10": self.imbalance(10), "bid_depth_0_2pct": near_bid, "ask_depth_0_2pct": near_ask,
            "bids": bids, "asks": asks, "liquidity_zones": self.liquidity_zones()[:10],
            "resync_count": self.resync_count, "source": "observed: Binance diff-depth stream + REST snapshot",
        }
