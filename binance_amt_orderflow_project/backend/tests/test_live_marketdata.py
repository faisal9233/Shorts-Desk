import time

import pytest

from bamt.binance.rest import BinanceDemoClient
from bamt.marketdata.live import MarketDataService, SymbolState


class NoStream:
    def __init__(self, *a, **k):
        self.last_message_ts = time.time()

    def start(self):
        pass

    async def stop(self):
        pass

    def status(self):
        return {}


@pytest.fixture
async def md(fake):
    closed = []

    async def on_close(sym):
        closed.append(sym)

    svc = MarketDataService(BinanceDemoClient(transport=fake.transport()), "wss://demo-fstream.binance.com", on_close,
                            stream_factory=NoStream)
    await svc.start(["BTCUSDT"], "5m")
    svc.closed = closed
    yield svc
    await svc.stop()


def _kline(t, closed, c=30000.0):
    return {"e": "kline", "s": "BTCUSDT", "k": {"t": t, "T": t + 299_999, "o": "30000", "h": "30010", "l": "29990",
                                               "c": str(c), "v": "10", "q": "300000", "n": 5, "V": "6", "x": closed}}


async def test_backfill_and_bar_close_callback(md):
    st = md.symbols["BTCUSDT"]
    n = len(st.bars)
    assert n > 100
    t = st.bars[-1]["open_time"] + 300_000
    await md._on_message("", _kline(t, False))
    assert len(st.bars) == n and md.closed == []      # forming bar is not a closed bar
    await md._on_message("", _kline(t, True, 30005))
    assert len(st.bars) == n + 1 and st.bars[-1]["taker_buy_volume"] == 6.0 and md.closed == ["BTCUSDT"]


async def test_depth_buffer_snapshot_and_resync(md):
    st: SymbolState = md.symbols["BTCUSDT"]
    st.book.reset()
    await md._on_message("", {"e": "depthUpdate", "s": "BTCUSDT", "U": 99, "u": 101, "pu": 98, "b": [["29999", "3"]], "a": []})
    st.book.apply_snapshot({"lastUpdateId": 100, "bids": [["29999", "1"]], "asks": [["30001", "1"]]})
    assert st.book.synced and st.book.bids[29999.0] == 3.0
    await md._on_message("", {"e": "depthUpdate", "s": "BTCUSDT", "U": 150, "u": 151, "pu": 149, "b": [], "a": []})
    assert not st.book.synced and st.book.resync_count == 1 and st.book.buffer  # gap -> buffered for resync
    assert "BTCUSDT" in md._resync_tasks


async def test_live_footprint_from_aggtrades(md):
    now = int(time.time() * 1000)
    for i, (p, q, m) in enumerate([(30000.0, 1.0, False), (30000.0, 2.0, True), (30010.0, 0.5, False)]):
        await md._on_message("", {"e": "aggTrade", "s": "BTCUSDT", "p": str(p), "q": str(q), "m": m, "T": now + i})
    [fp] = md.footprint("BTCUSDT", 5)
    assert fp.buy_volume == 1.5 and fp.sell_volume == 2.0 and fp.trades == 3
