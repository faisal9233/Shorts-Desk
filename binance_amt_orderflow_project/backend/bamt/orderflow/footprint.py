"""Footprint analytics from observed aggTrade data (never from candles).

Diagonal imbalance (the convention used by most footprint tools):
    * Buy (ask) imbalance at price p: ask_volume[p] >= ratio * bid_volume[p - bucket]
    * Sell (bid) imbalance at price p: bid_volume[p] >= ratio * ask_volume[p + bucket]
    Both sides also need at least ``min_volume``. A zero opposite side counts as an
    imbalance when the side itself meets ``min_volume``.
Stacked imbalance: ``stack`` or more consecutive buckets with same-side imbalances.
Volume cluster: bucket whose total volume >= ``cluster_mult`` x mean bucket volume of the bar.
Large trades: aggTrades with quantity >= the rolling ``large_quantile`` of recent trade sizes
(and >= ``large_min_qty``). Note an aggTrade can merge several fills of one taker order.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np

from ..marketdata.bars import FootprintBar


@dataclass
class FootprintParams:
    ratio: float = 3.0
    min_volume: float = 0.0
    stack: int = 3
    cluster_mult: float = 2.5
    large_quantile: float = 0.995
    large_min_qty: float = 0.0

    def to_dict(self) -> dict:
        return asdict(self)


def analyze_footprint_bar(bar: FootprintBar, bucket: float, p: FootprintParams | None = None) -> dict:
    p = p or FootprintParams()
    levels = {round(k, 10): v for k, v in bar.levels.items()}
    prices = sorted(levels)
    imbalances = []
    for price in prices:
        bid, ask = levels[price]
        below = levels.get(round(price - bucket, 10), [0.0, 0.0])
        above = levels.get(round(price + bucket, 10), [0.0, 0.0])
        if ask >= max(p.min_volume, 1e-12) and ask >= p.ratio * below[0]:
            imbalances.append({"price": price, "side": "buy", "ask": ask, "bid_diag": below[0]})
        if bid >= max(p.min_volume, 1e-12) and bid >= p.ratio * above[1]:
            imbalances.append({"price": price, "side": "sell", "bid": bid, "ask_diag": above[1]})
    stacked = []
    for side in ("buy", "sell"):
        ps = sorted(i["price"] for i in imbalances if i["side"] == side)
        run = [ps[0]] if ps else []
        for a, b in zip(ps, ps[1:]):
            if abs(b - a - bucket) < bucket * 1e-6:
                run.append(b)
            else:
                if len(run) >= p.stack:
                    stacked.append({"side": side, "from": run[0], "to": run[-1], "levels": len(run)})
                run = [b]
        if len(run) >= p.stack:
            stacked.append({"side": side, "from": run[0], "to": run[-1], "levels": len(run)})
    totals = np.array([sum(levels[x]) for x in prices]) if prices else np.zeros(0)
    clusters = []
    if totals.size:
        mean = totals.mean()
        clusters = [{"price": prices[i], "volume": float(totals[i])} for i in range(len(prices))
                    if totals[i] >= p.cluster_mult * mean]
    poc = prices[int(np.argmax(totals))] if totals.size else None
    return {
        "open_time": bar.open_time, "open": bar.open, "high": bar.high, "low": bar.low, "close": bar.close,
        "volume": bar.volume, "delta": bar.delta, "buy_volume": bar.buy_volume, "sell_volume": bar.sell_volume,
        "poc": poc, "levels": bar.footprint(), "imbalances": imbalances, "stacked_imbalances": stacked,
        "volume_clusters": clusters, "large_trades": bar.large_trades,
        "source": "observed: aggTrade aggressor side",
    }


def large_trade_threshold(quantities: list[float], p: FootprintParams | None = None) -> float | None:
    p = p or FootprintParams()
    if len(quantities) < 200:
        return None  # not enough history to define "large" without an arbitrary number
    return max(float(np.quantile(quantities, p.large_quantile)), p.large_min_qty)
