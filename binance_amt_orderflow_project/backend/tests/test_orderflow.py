import numpy as np
import pandas as pd
import pytest

from bamt.binance.orderbook import OrderBook, OrderBookOutOfSync
from bamt.marketdata.bars import bars_from_klines, build_footprint_bars, footprint_bars_to_df
from bamt.marketdata.bars import atr as calc_atr
from bamt.orderflow.absorption import AbsorptionParams, calibrate_threshold, compute_absorption, explain_bar
from bamt.orderflow.features import OrderFlowParams, compute_orderflow_features
from bamt.orderflow.footprint import FootprintParams, analyze_footprint_bar, large_trade_threshold
from tests.conftest import make_bars, random_bars


# ----------------------------------------------------------------- delta / CVD
def test_kline_delta_is_observed_taker_buy():
    bars = bars_from_klines([{"open_time": 0, "open": 1, "high": 2, "low": 0.5, "close": 1.5, "volume": 100,
                              "close_time": 59_999, "taker_buy_volume": 70, "trades": 5}])
    r = bars.iloc[0]
    assert r["buy_volume"] == 70 and r["sell_volume"] == 30 and r["delta"] == 40
    assert r["flow_source"].startswith("observed")


def test_missing_taker_volume_is_not_invented():
    bars = bars_from_klines([{"open_time": 0, "open": 1, "high": 2, "low": 0.5, "close": 1.5, "volume": 100,
                              "close_time": 59_999, "taker_buy_volume": None, "trades": 5}])
    assert np.isnan(bars.iloc[0]["delta"]) and bars.iloc[0]["flow_source"] == "unavailable"


def test_aggtrade_aggressor_side_mapping():
    trades = [{"p": 100.0, "q": 2.0, "m": False, "T": 1000},   # buyer aggressive -> ask volume
              {"p": 100.0, "q": 3.0, "m": True, "T": 2000},    # seller aggressive -> bid volume
              {"p": 100.5, "q": 1.0, "m": False, "T": 3000}]
    [bar] = build_footprint_bars(trades, "1m", 0.5)
    assert bar.buy_volume == 3.0 and bar.sell_volume == 3.0 and bar.delta == 0
    assert bar.levels[100.0] == [3.0, 2.0]  # [bid(sell aggr), ask(buy aggr)]
    assert bar.open == 100.0 and bar.close == 100.5 and bar.high == 100.5
    df = footprint_bars_to_df([bar])
    assert df["flow_source"].iloc[0].startswith("observed: aggTrade")


def test_cvd_resets_each_session():
    df = make_bars([100] * 6, buy_share=0.75, volume=10.0)
    df["session_start"] = [1, 1, 1, 2, 2, 2]
    out = compute_orderflow_features(df)
    assert list(out["cvd"]) == [5, 10, 15, 5, 10, 15]
    assert out["cvd_total"].iloc[-1] == 30


def test_bearish_divergence_confirmed_without_repaint():
    # Two swing highs: second higher in price but with selling (lower CVD).
    closes = [100, 101, 102, 103, 104, 103, 102, 101, 102, 103, 104, 105, 104.5, 103, 102, 101]
    share = [0.8] * 5 + [0.5] * 3 + [0.2] * 8
    df = make_bars(closes, buy_share=share, volume=10.0, spread=0.1)
    out = compute_orderflow_features(df, OrderFlowParams(pivot_left=3, pivot_right=2))
    hits = out.index[out["bear_div"]].tolist()
    assert hits, "expected a bearish divergence"
    t = hits[0]
    assert out["div_detail"][t]["price_now"] > out["div_detail"][t]["price_prev"]
    # confirmation bar is 2 bars after the pivot (index 11) -> 13; truncated data must give same answer
    assert t == 13
    part = compute_orderflow_features(df.iloc[: t + 1], OrderFlowParams(pivot_left=3, pivot_right=2))
    assert bool(part["bear_div"].iloc[-1])
    early = compute_orderflow_features(df.iloc[: t], OrderFlowParams(pivot_left=3, pivot_right=2))
    assert not early["bear_div"].any()


# ----------------------------------------------------------------- footprint
def test_diagonal_and_stacked_imbalances():
    trades = []
    T = 0
    for i, price in enumerate([100.0, 100.5, 101.0, 101.5]):
        trades.append({"p": price, "q": 10.0, "m": False, "T": T + i})   # ask volume 10 at each
        trades.append({"p": price, "q": 1.0, "m": True, "T": T + i})     # bid volume 1 at each
    [bar] = build_footprint_bars(trades, "1m", 0.5)
    res = analyze_footprint_bar(bar, 0.5, FootprintParams(ratio=3.0, stack=3))
    buys = [i for i in res["imbalances"] if i["side"] == "buy"]
    assert len(buys) == 4  # ask[p] 10 >= 3 * bid[p-0.5] 1 (and bottom level vs 0)
    assert res["stacked_imbalances"] and res["stacked_imbalances"][0]["levels"] == 4
    assert res["source"].startswith("observed")


def test_large_trade_threshold_needs_history():
    assert large_trade_threshold([1.0] * 50) is None
    qs = [1.0] * 990 + [50.0] * 10
    assert large_trade_threshold(qs) >= 1.0


# ----------------------------------------------------------------- order book sync
def _ev(U, u, pu, b=(), a=()):
    return {"e": "depthUpdate", "U": U, "u": u, "pu": pu, "b": list(b), "a": list(a)}


def test_orderbook_sync_happy_path():
    ob = OrderBook("BTCUSDT")
    ob.on_event(_ev(90, 95, 89, b=[("99", "5")]))       # older than snapshot -> dropped
    ob.on_event(_ev(98, 102, 95, b=[("100", "2")]))     # brackets lastUpdateId=100
    ob.on_event(_ev(103, 105, 102, a=[("101", "0")]))   # removes level
    replayed = ob.apply_snapshot({"lastUpdateId": 100, "bids": [["100", "1"], ["99", "1"]], "asks": [["101", "1"], ["102", "3"]]})
    assert replayed == 2 and ob.synced and ob.last_update_id == 105
    assert ob.bids[100.0] == 2.0 and 101.0 not in ob.asks and ob.best_ask() == 102.0
    assert ob.on_event(_ev(106, 107, 105, b=[("99", "0")]))
    assert 99.0 not in ob.bids


def test_orderbook_gap_detected():
    ob = OrderBook("BTCUSDT")
    ob.on_event(_ev(99, 101, 98))
    ob.apply_snapshot({"lastUpdateId": 100, "bids": [], "asks": []})
    with pytest.raises(OrderBookOutOfSync):
        ob.on_event(_ev(110, 112, 109))  # pu != 101
    assert not ob.synced and ob.resync_count == 1


def test_orderbook_snapshot_older_than_buffer():
    ob = OrderBook("BTCUSDT")
    ob.on_event(_ev(150, 160, 149))
    with pytest.raises(OrderBookOutOfSync):
        ob.apply_snapshot({"lastUpdateId": 100, "bids": [], "asks": []})


def test_orderbook_metrics():
    ob = OrderBook("BTCUSDT")
    ob.apply_snapshot({"lastUpdateId": 1, "bids": [[str(100 - i), "1"] for i in range(1, 20)] + [["95", "50"]],
                       "asks": [[str(100 + i), "1"] for i in range(1, 20)]})
    assert ob.imbalance(10) > 0  # 95 has 50 within top 10 bids
    zones = ob.liquidity_zones(100, 4.0)
    assert zones[0]["price"] == 95.0 and zones[0]["side"] == "bid"


# ----------------------------------------------------------------- absorption
def _abs_frame(last_buy_share, last_close_delta, last_vol, with_book=None):
    closes = [100 + 0.2 * np.sin(i) for i in range(150)]
    vols = [100.0] * 150
    share = [0.5] * 150
    closes += [closes[-1] + last_close_delta, closes[-1] + last_close_delta + 0.6]
    vols += [last_vol, 100.0]
    share += [last_buy_share, 0.5]
    df = make_bars(closes, volume=vols, buy_share=share, spread=0.3)
    df["atr"] = calc_atr(df)
    if with_book is not None:
        df["book_imbalance"] = with_book
        df["bid_depth_change"] = 1.0
        df["ask_depth_change"] = -1.0
    df = compute_orderflow_features(df)
    return compute_absorption(df, AbsorptionParams())


def test_bullish_absorption_scores_high_and_confirms_next_bar():
    df = _abs_frame(0.15, 0.0, 400.0)   # heavy selling, price unchanged
    cand = df.iloc[-2]
    assert cand["abs_bull_score"] >= 0.65 and cand["abs_bull_candidate"]
    assert cand["abs_bear_score"] == 0  # no buy aggression
    assert not cand["abs_bull_confirmed"]          # not confirmed on its own bar (no repaint)
    assert df.iloc[-1]["abs_bull_confirmed"]       # confirmed on the next bar
    exp = explain_bar(cand, "bull", AbsorptionParams())
    assert exp["side"] == "bullish" and not exp["threshold_calibrated"] and exp["components"]["aggression"] > 0.9


def test_selling_that_moves_price_is_not_absorption():
    df = _abs_frame(0.15, -3.0, 400.0)  # heavy selling AND price fell a lot
    assert df.iloc[-2]["abs_bull_score"] < 0.65


def test_book_component_renormalised_when_missing():
    no_book = _abs_frame(0.15, 0.0, 400.0).iloc[-2]
    assert not bool(no_book["abs_book_confirmed_bull"])
    with_book = _abs_frame(0.15, 0.0, 400.0, with_book=0.8).iloc[-2]
    assert bool(with_book["abs_book_confirmed_bull"])
    assert with_book["abs_bull_book"] == pytest.approx(0.9)


def test_absorption_unavailable_without_aggressor_data():
    df = make_bars([100.0] * 50)
    df["delta"] = np.nan
    df["atr"] = 1.0
    out = compute_absorption(compute_orderflow_features(df))
    assert not out["abs_available"].any() and out["abs_bull_score"].isna().all()


def test_calibration_report_structure():
    df = random_bars(1200)
    df["atr"] = calc_atr(df)
    df = compute_absorption(compute_orderflow_features(df))
    rep = calibrate_threshold(df, "bull", 6)
    assert len(rep["table"]) == 9 and "selected_threshold" in rep and rep["baseline_hit_rate"] is not None
