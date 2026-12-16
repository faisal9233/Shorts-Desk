import numpy as np
import pandas as pd
import pytest

from bamt.amt.engine import AMTParams, compute_amt_features
from bamt.amt.profile import (Profile, classify_va_migration, finalize, poc_index, tpo_profile, value_area_indices,
                              va_overlap_ratio, volume_profile_from_bars, volume_profile_from_levels)
from bamt.amt.sessions import PRESETS, SessionConfig, assign_sessions
from tests.conftest import make_bars, random_bars


def test_poc_simple_max():
    assert poc_index(np.array([1, 5, 9, 2, 0.0])) == 2


def test_poc_tie_prefers_middle_then_lower():
    # buckets 1 and 4 tie; midpoint of non-zero range (0..5) is 2.5 -> index 1 (dist 1.5) vs 4 (1.5) -> lower
    assert poc_index(np.array([1, 7, 1, 1, 7, 1.0])) == 1
    assert poc_index(np.array([7, 1, 7, 1, 1.0])) == 2 or poc_index(np.array([7, 1, 7, 1, 1.0])) in (0, 2)
    assert poc_index(np.array([1, 7, 1, 7, 1, 1, 1.0])) == 3  # midpoint 3


def test_value_area_two_row_method_hand_computed():
    #           idx: 0  1  2  3   4   5  6  7  8
    v = np.array([1, 2, 3, 10, 20, 15, 5, 2, 1.0])  # total 59, 70% = 41.3
    # start at POC idx4 (20). up pair (5,6)=20, down pair (3,2)=13 -> add up: acc=40, hi=6
    # next: up (7,8)=3, down (3,2)=13 -> add down: acc=53 >= 41.3, lo=2
    assert value_area_indices(v, 0.70) == (2, 6)


def test_value_area_tie_adds_both_sides():
    v = np.array([1, 5, 5, 20, 5, 5, 1.0])  # total 42, target 29.4; up(4,5)=10 == down(2,1)=10 -> both -> acc 40
    assert value_area_indices(v, 0.70) == (1, 5)


def test_value_area_edges():
    v = np.array([30, 1, 1, 1.0])
    lo, hi = value_area_indices(v, 0.7)
    assert lo == 0 and v[lo:hi + 1].sum() >= 0.7 * v.sum()


def test_value_area_contains_target_share_random():
    rng = np.random.default_rng(0)
    for _ in range(50):
        v = rng.gamma(2, 1, 60)
        lo, hi = value_area_indices(v, 0.7)
        assert v[lo:hi + 1].sum() >= 0.7 * v.sum() - 1e-9
        assert lo <= poc_index(v) <= hi


def test_candle_profile_conserves_volume_and_labels_estimate():
    bars = make_bars([100, 101, 102, 101, 100], spread=0.5, volume=10.0)
    prof = volume_profile_from_bars(bars, 0.5)
    assert prof.total == pytest.approx(50.0)
    assert prof.method.startswith("estimated")
    assert prof.val <= prof.poc <= prof.vah


def test_trade_profile_observed():
    prof = volume_profile_from_levels({100.0: 5, 100.5: 20, 101.0: 4}, 0.5)
    assert prof.method.startswith("observed")
    assert prof.poc == pytest.approx(100.75)  # bucket [100.5, 101) midpoint
    assert prof.total == 29


def test_tpo_excess_and_single_prints():
    # Session of 30m periods, 5m bars: period A spikes to a high tail, later periods rotate low.
    s0 = 1_700_006_400_000
    rows = []
    def bar(i, lo, hi):
        rows.append({"open_time": s0 + i * 300_000, "low": lo, "high": hi, "open": lo, "close": hi, "volume": 1})
    bar(0, 109, 112)  # period A covers 109..112 (tail 110-112 only in A)
    for i in range(6, 30):  # periods B..E rotate between 100 and 109.5
        bar(i, 100, 109.5)
    df = pd.DataFrame(rows)
    t = tpo_profile(df, s0, 1.0, 30, 300_000)
    assert t.reliable
    assert t.excess_high is not None and t.excess_high["buckets"] >= 2
    assert t.excess_low is None and t.poor_low  # rotation low touched by several periods


def test_tpo_unreliable_with_coarse_bars():
    df = pd.DataFrame([{"open_time": 0, "low": 1, "high": 2, "open": 1, "close": 2, "volume": 1},
                       {"open_time": 3_600_000, "low": 1, "high": 2, "open": 1, "close": 2, "volume": 1}])
    assert not tpo_profile(df, 0, 1.0, 30, 3_600_000).reliable


def test_migration_and_overlap():
    assert classify_va_migration((100, 105, 110), (111, 115, 120)) == "higher"
    assert classify_va_migration((100, 105, 110), (90, 92, 99)) == "lower"
    assert classify_va_migration((100, 105, 110), (102, 104, 108)) == "inside"
    assert classify_va_migration((100, 105, 110), (95, 104, 115)) == "outside"
    assert classify_va_migration((100, 105, 110), (104, 108, 114)) == "overlapping_higher"
    assert va_overlap_ratio((100, 110), (105, 115)) == pytest.approx(0.5)


def test_sessions_utc_and_malaysia():
    t = pd.Series([pd.Timestamp("2024-01-02 15:55", tz="UTC").value // 10**6,
                   pd.Timestamp("2024-01-02 16:00", tz="UTC").value // 10**6])
    utc = assign_sessions(t, PRESETS["utc_daily"])
    assert utc["session_start"].iloc[0] == utc["session_start"].iloc[1]
    my = assign_sessions(t, PRESETS["malaysia_daily"])  # MYT midnight = 16:00 UTC
    assert my["session_start"].iloc[1] == pd.Timestamp("2024-01-02 16:00", tz="UTC").value // 10**6
    assert my["session_start"].iloc[0] != my["session_start"].iloc[1]


def test_partial_session_and_dst():
    cfg = SessionConfig(name="London", timezone="Europe/London", start="08:00", duration_minutes=510)
    summer = pd.Series([pd.Timestamp("2024-07-01 07:00", tz="UTC").value // 10**6,   # 08:00 BST -> inside
                        pd.Timestamp("2024-07-01 06:55", tz="UTC").value // 10**6])  # 07:55 BST -> outside
    out = assign_sessions(summer, cfg)
    assert not np.isnan(out["session_start"].iloc[0]) and np.isnan(out["session_start"].iloc[1])
    winter = pd.Series([pd.Timestamp("2024-01-15 08:00", tz="UTC").value // 10**6])  # 08:00 GMT
    assert not np.isnan(assign_sessions(winter, cfg)["session_start"].iloc[0])


def test_session_config_validation():
    with pytest.raises(Exception):
        SessionConfig(timezone="Not/AZone")
    with pytest.raises(ValueError):
        SessionConfig(start="25:00")


def test_features_ib_prev_levels_and_dev_poc():
    bars = random_bars(288 * 3)
    df, sessions = compute_amt_features(bars, PRESETS["utc_daily"], AMTParams(), "5m")
    assert len(sessions) >= 3
    first = df[df["session_start"] == sessions[1]["session_start"]]
    # IB = first 60 min (12 bars) high/low, frozen afterwards
    ib = first.iloc[:12]
    assert first["ib_high"].iloc[-1] == pytest.approx(ib["high"].max())
    assert first["ib_low"].iloc[-1] == pytest.approx(ib["low"].min())
    assert first["ib_complete"].iloc[11] and not first["ib_complete"].iloc[10]
    # previous session levels on day 2 equal day-1 summary
    assert first["prev_poc"].iloc[0] == pytest.approx(sessions[0]["poc"])
    assert first["prev_high"].iloc[0] == pytest.approx(sessions[0]["high"])
    # developing POC at the last bar equals the completed session POC
    assert first["dpoc"].iloc[-1] == pytest.approx(sessions[1]["poc"])
    assert first["dvah"].iloc[-1] == pytest.approx(sessions[1]["vah"])
    # session high is running max
    assert (first["s_high"].diff().dropna() >= 0).all()
    # previous day high on day 2
    assert first["pdh"].iloc[0] == pytest.approx(df[df["session_start"] == sessions[0]["session_start"]]["high"].max())


def test_amt_features_have_no_lookahead():
    bars = random_bars(288 * 3, seed=11)
    full, _ = compute_amt_features(bars, PRESETS["malaysia_daily"], AMTParams(bucket=25.0), "5m")
    cols = ["dpoc", "dvah", "dval", "prev_poc", "prev_vah", "ib_high", "s_high", "vwap", "pdh", "accept_above_vah",
            "reject_above_vah", "failed_auction_high", "failed_auction_low", "auction_state", "va_migration"]
    for cut in (400, 577, 700, len(bars)):
        part, _ = compute_amt_features(bars.iloc[:cut], PRESETS["malaysia_daily"], AMTParams(bucket=25.0), "5m")
        a = full.iloc[cut - 1][cols]
        b = part.iloc[-1][cols]
        for c in cols:
            if isinstance(a[c], float) and np.isnan(a[c]):
                assert np.isnan(b[c]), c
            else:
                assert a[c] == b[c], (cut, c, a[c], b[c])


def _scenario_with_prev_session(tail):
    """Day 1: oscillation 100..110 (value ~100-110). Day 2: custom closes."""
    day1 = [100 + 10 * abs(np.sin(i / 7)) for i in range(288)]
    return make_bars(day1 + tail, spread=0.3, volume=100.0)


def test_acceptance_rejection_failed_auction_events():
    base = [105.0] * 20
    tail = base + [109.0, 112.5, 109.0] + [105.0] * 10   # probe above VAH and back -> rejection
    tail += [111.0, 111.5, 112.0, 112.2] + [112.0] * 5   # 3+ closes above VAH -> acceptance
    df, sess = compute_amt_features(_scenario_with_prev_session(tail), PRESETS["utc_daily"], AMTParams(bucket=0.5), "5m")
    vah = df["prev_vah"].iloc[-1]
    assert not np.isnan(vah)
    day2 = df.iloc[288:]
    assert day2["accept_above_vah"].any()
    rej = day2[day2["reject_above_vah"]]
    assert len(rej) >= 1
    assert (rej["close"] < rej["prev_vah"]).all() and (rej["high"] > rej["prev_vah"]).all()


def test_failed_auction_high():
    tail = [105.0] * 20 + [109.0, 110.8, 111.0, 108.0] + [106.0] * 5
    df, _ = compute_amt_features(_scenario_with_prev_session(tail), PRESETS["utc_daily"], AMTParams(bucket=0.5), "5m")
    day2 = df.iloc[288:]
    fa = day2[day2["failed_auction_high"]]
    assert len(fa) == 1  # emitted once
    assert fa["close"].iloc[0] < fa["prev_high"].iloc[0]
