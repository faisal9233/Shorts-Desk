import numpy as np
import pandas as pd
import pytest

from bamt.backtest.engine import BacktestConfig, _split_bounds, run_backtest, run_symbol
from bamt.backtest.metrics import compute_metrics
from bamt.marketdata.bars import atr
from bamt.pipeline import FeatureConfig, build_features
from bamt.strategies import library
from bamt.strategies.base import LONG, SHORT, Condition, Strategy
from tests.conftest import make_bars, random_bars

FILTERS = {"T": {"step_size": 0.001, "min_qty": 0.001, "min_notional": 1.0}}


class OnceStrategy(Strategy):
    """Test-only strategy: signals once at a given bar index."""
    key = "test_once"
    name = "test"
    default_regimes = ("balanced",)
    signal_bar = 10
    side = LONG
    stop = 95.0
    target = 110.0

    def _evaluate(self, df, i, row, atr, d):
        hit = i == self.signal_bar
        self._decide(d, self.side, [Condition("bar", hit, "fixture")], float(row["close"]), self.stop, self.target)


def _features(closes, highs=None, lows=None, opens=None):
    df = make_bars(closes, spread=0.1, volume=100.0)
    if highs:
        for i, v in highs.items():
            df.loc[i, "high"] = v
    if lows:
        for i, v in lows.items():
            df.loc[i, "low"] = v
    if opens:
        for i, v in opens.items():
            df.loc[i, "open"] = v
    df["atr"] = 1.0
    df["regime"] = "balanced"
    return df


@pytest.fixture
def once(monkeypatch):
    monkeypatch.setitem(library.STRATEGY_CLASSES, "test_once", OnceStrategy)
    OnceStrategy.signal_bar, OnceStrategy.side, OnceStrategy.stop, OnceStrategy.target = 10, LONG, 95.0, 110.0
    return OnceStrategy


def _cfg(**kw):
    base = dict(symbols=["T"], interval="5m", strategies=["test_once"], warmup_bars=5, taker_fee_bps=5.0,
                slippage_bps=10.0, funding_mode="none", symbol_filters=FILTERS,
                risk={"risk_per_trade_pct": 1.0, "max_leverage": 10, "min_risk_reward": 1.0})
    base.update(kw)
    return BacktestConfig.from_dict(base)


def test_entry_next_open_fee_slippage_and_take_profit(once):
    closes = [100.0] * 30
    feats = _features(closes, highs={15: 111.0})
    res = run_symbol(None, _cfg(), "T", 10_000.0, features=feats)
    [t] = res["trades"]
    fill = 100.0 * 1.001  # next bar open (100) + 10bps slippage
    assert t["entry_price"] == pytest.approx(fill)
    assert t["entry_ts"] == int(feats["open_time"].iloc[11])
    qty = round(int(100 / (fill - 95.0) * 1000) / 1000, 3)  # 1% of 10k / stop distance, rounded down
    assert t["qty"] == pytest.approx(qty)
    exit_px = 110.0 * (1 - 0.001)
    assert t["exit_reason"] == "take_profit" and t["exit_price"] == pytest.approx(exit_px)
    fees = (fill + exit_px) * qty * 0.0005
    assert t["pnl"] == pytest.approx((exit_px - fill) * qty - fees)
    assert res["final_equity"] == pytest.approx(10_000 + t["pnl"])


def test_same_bar_stop_and_target_assumes_stop_first(once):
    feats = _features([100.0] * 30, highs={14: 111.0}, lows={14: 94.0})
    t = run_symbol(None, _cfg(), "T", 10_000.0, features=feats)["trades"][0]
    assert t["exit_reason"].startswith("stop_loss") and "stop assumed before target" in t["exit_reason"]
    assert t["exit_price"] == pytest.approx(95.0 * 0.999)


def test_gap_through_stop_fills_at_open(once):
    feats = _features([100.0] * 30, opens={14: 90.0}, lows={14: 89.0})
    t = run_symbol(None, _cfg(), "T", 10_000.0, features=feats)["trades"][0]
    assert "gap" in t["exit_reason"] and t["exit_price"] == pytest.approx(90.0 * 0.999)


def test_short_trade_and_max_holding(once, monkeypatch):
    once.side, once.stop, once.target = SHORT, 105.0, 80.0
    feats = _features([100.0] * 80)
    cfg = _cfg(strategy_params={"test_once": {"max_holding_bars": 5}})
    t = run_symbol(None, cfg, "T", 10_000.0, features=feats)["trades"][0]
    assert t["side"] == SHORT and t["exit_reason"] == "max_holding_period"
    assert t["bars_held"] == 6  # decided at close of bar 5 held, filled next open


def test_entry_skipped_when_open_gaps_beyond_stop(once):
    feats = _features([100.0] * 30, opens={11: 94.0}, lows={11: 93.5})
    res = run_symbol(None, _cfg(), "T", 10_000.0, features=feats)
    assert not res["trades"] and res["skipped"][0]["reason"].startswith("gap")


def test_constant_funding_long_pays(once):
    feats = _features([100.0] * 300)
    feats["open_time"] = 1_700_006_400_000 - 10 * 300_000 + np.arange(300) * 300_000  # crosses funding times
    cfg = _cfg(funding_mode="constant", constant_funding_rate=0.001, strategy_params={"test_once": {"max_holding_bars": 200}})
    t = run_symbol(None, cfg, "T", 10_000.0, features=feats)["trades"][0]
    assert t["funding"] > 0 and t["pnl"] < -t["fees"] + 1e-9


def test_metrics_known_values():
    trades = [{"pnl": p, "entry_ts": i * 3_600_000, "exit_ts": i * 3_600_000 + 1_800_000, "planned_rr": 2.0,
               "r_multiple": p / 10} for i, p in enumerate([10, -5, -5, 20, -10, 15])]
    eq = 1000 + np.cumsum([0] + [t["pnl"] for t in trades])
    curve = pd.DataFrame({"ts": np.arange(len(eq)) * 86_400_000, "equity": eq})
    m = compute_metrics(trades, curve, 1000)
    assert m["total_trades"] == 6 and m["net_profit"] == 25
    assert m["gross_profit"] == 45 and m["gross_loss"] == 20 and m["profit_factor"] == pytest.approx(2.25)
    assert m["win_rate"] == pytest.approx(50.0)
    assert m["max_consecutive_losses"] == 2 and m["max_consecutive_wins"] == 1
    assert m["max_drawdown"] == pytest.approx(10.0)
    assert m["expectancy"] == pytest.approx(25 / 6)
    assert m["avg_trade_duration_min"] == pytest.approx(30)
    assert not m["statistically_meaningful"] and m["warnings"]


def test_full_pipeline_no_lookahead():
    bars = random_bars(900, seed=5)
    full, _ = build_features(bars, FeatureConfig(), "5m")
    cols = ["dpoc", "prev_vah", "cvd", "rel_volume", "vol_rank", "abs_bull_score", "abs_bear_confirmed", "bear_div",
            "bull_div", "exhaustion_up", "regime", "er", "atr_rank", "failed_auction_low", "auction_state"]
    for cut in (350, 600, 899):
        part, _ = build_features(bars.iloc[:cut], FeatureConfig(), "5m")
        for c in cols:
            a, b = full.iloc[cut - 1][c], part.iloc[-1][c]
            if isinstance(a, float) and np.isnan(a):
                assert isinstance(b, float) and np.isnan(b), c
            elif isinstance(a, float):
                assert a == pytest.approx(b, rel=1e-9), c
            else:
                assert a == b, (c, a, b)


def test_split_bounds_chronological():
    b = _split_bounds(np.array([0, 100]), (0.6, 0.2, 0.2))
    assert [x[0] for x in b] == ["train", "validation", "out_of_sample"]
    assert b[0][2] == b[1][1] == 60 and b[1][2] == b[2][1] == 80


def test_run_backtest_report_shape_and_guards():
    bars = random_bars(1500, seed=9)
    cfg = BacktestConfig.from_dict(dict(symbols=["T"], interval="5m", symbol_filters=FILTERS))
    rep = run_backtest(cfg, {"T": bars})
    for k in ("metrics", "splits", "equity_curve", "trades", "strategy_comparison", "data_provenance", "assumptions"):
        assert k in rep
    assert set(rep["splits"]) == {"train", "validation", "out_of_sample"}
    assert rep["strategy_comparison"][-1]["strategy"] == "COMBINED"
    assert rep["data_provenance"]["T"]["flow_source"].startswith("observed")
    with pytest.raises(ValueError):
        run_backtest(cfg, {"T": bars.iloc[:100]})
    with pytest.raises(ValueError):
        BacktestConfig.from_dict({"split": (0.5, 0.5, 0.5)})
