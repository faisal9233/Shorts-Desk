import numpy as np
import pandas as pd
import pytest

from bamt.config import Settings
from bamt.marketdata.bars import bars_from_klines
from tests.fakes import FakeExchange


@pytest.fixture
def settings(tmp_path, monkeypatch):
    for name in ("BAMT_MASTER_KEY", "BAMT_ADMIN_PASSWORD", "BAMT_REQUIRE_AUTH", "BAMT_COOKIE_SECURE"):
        monkeypatch.delenv(name, raising=False)
    return Settings(data_dir=tmp_path / "data", key_file=tmp_path / "keys" / "master.key")


@pytest.fixture
def fake():
    return FakeExchange()


def make_bars(closes, start_ms=1_700_006_400_000, interval_ms=300_000, spread=0.5, volume=100.0, buy_share=0.5):
    """Deterministic bars from a close path. TEST FIXTURE ONLY."""
    rows = []
    prev = closes[0]
    for i, c in enumerate(closes):
        o = prev
        vol = volume[i] if hasattr(volume, "__len__") else volume
        bs = buy_share[i] if hasattr(buy_share, "__len__") else buy_share
        rows.append({"open_time": start_ms + i * interval_ms, "open": o, "high": max(o, c) + spread,
                     "low": min(o, c) - spread, "close": c, "volume": vol, "close_time": start_ms + (i + 1) * interval_ms - 1,
                     "taker_buy_volume": vol * bs, "trades": 10})
        prev = c
    return bars_from_klines(rows)


def random_bars(n=1500, seed=3, interval_ms=300_000, start_ms=1_700_006_400_000):
    rng = np.random.default_rng(seed)
    closes = 30000 * np.exp(np.cumsum(rng.normal(0, 0.002, n)))
    vols = np.abs(rng.normal(100, 30, n)) + 1
    share = rng.uniform(0.3, 0.7, n)
    return make_bars(list(closes), start_ms, interval_ms, spread=8.0, volume=vols, buy_share=share)
