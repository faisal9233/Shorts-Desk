import numpy as np
import pandas as pd
import pytest

from bamt.risk import RiskConfig, RiskManager, position_size
from bamt.strategies.base import LONG, NO_TRADE, SHORT, StrategyParams
from bamt.strategies.combiner import CombinerConfig, combine
from bamt.strategies.library import (STRATEGY_CLASSES, AbsorptionReversal, CVDDivergence, FailedAuction, IBBreakout,
                                     LiquiditySweep, POCRejection, VAAcceptance, VAReversal, all_strategy_docs)

BASE = dict(open_time=0, open=100.0, high=101.0, low=99.0, close=100.0, volume=100.0, delta=0.0, delta_pct=0.0,
            atr=2.0, regime="balanced", prev_poc=100.0, prev_vah=106.0, prev_val=94.0, prev_high=110.0, prev_low=90.0,
            dpoc=100.0, pdh=110.0, pdl=90.0, s_high=104.0, s_low=96.0, ib_high=103.0, ib_low=97.0, ib_complete=True,
            session_start=1.0, rel_volume=1.0, trend_dir=0.0, cvd_total=0.0, va_migration="inside")


def frame(rows):
    out = []
    for i, r in enumerate(rows):
        d = dict(BASE)
        d.update(r)
        d["open_time"] = i * 300_000
        out.append(d)
    return pd.DataFrame(out)


def last(strategy, rows):
    df = frame(rows)
    return strategy.evaluate(df, len(df) - 1)


def test_every_strategy_documents_rules():
    docs = all_strategy_docs()
    assert len(docs) == 8
    for d in docs:
        assert d["entry_rules"] and d["exit_rules"] and d["invalidation_rules"] and d["default_regimes"]
        for k in ("max_holding_bars", "cooldown_bars", "stop_atr_buffer", "min_rr"):
            assert k in d["params"]


def test_poc_rejection_long_with_explanation():
    d = last(POCRejection(), [{}] * 3 + [dict(open=101.0, low=100.2, high=102.5, close=102.0, poc_reject_bull=True, delta_pct=0.2)])
    assert d.action == LONG and d.headline() == "WHY LONG?"
    assert d.stop < 100.0 and d.take_profit == 106.0
    assert all(c.passed for c in d.conditions)
    assert d.to_dict()["evidence"]["prev_poc"] == 100.0


def test_poc_rejection_blocked_by_regime_and_explains():
    d = last(POCRejection(), [{}] * 3 + [dict(open=101.0, low=100.2, high=102.5, close=102.0, poc_reject_bull=True,
                                              delta_pct=0.2, regime="trending")])
    assert d.action == NO_TRADE and d.headline() == "WHY NO TRADE?"
    assert any(c.name == "regime_filter" and not c.passed for c in d.conditions)


def test_poc_rejection_needs_delta_confirmation():
    d = last(POCRejection(), [{}] * 3 + [dict(open=101.0, low=100.2, high=102.5, close=102.0, poc_reject_bull=True, delta_pct=-0.2)])
    assert d.action == NO_TRADE
    assert any(c.name == "delta_confirmation" and not c.passed for c in d.conditions)


def test_va_reversal_short():
    d = last(VAReversal(), [{}] * 3 + [dict(high=107.5, close=105.0, open=106.0, reject_above_vah=True, delta_pct=-0.3)])
    assert d.action == SHORT and d.stop > 107.5 and d.take_profit == 100.0


def test_failed_auction_long():
    d = last(FailedAuction(), [{}] * 6 + [dict(low=89.0, close=92.0, open=90.5, failed_auction_low=True, delta_pct=0.3)])
    assert d.action == LONG and d.stop < 89.0 and d.take_profit == 100.0


def test_absorption_reversal_requires_location():
    rows = [{}] * 4 + [dict(low=94.1, high=96.0, open=95.5, close=95.4), dict(close=96.5, abs_bull_confirmed=True, low=95.0, high=96.8)]
    d = last(AbsorptionReversal(), rows)
    assert d.action == LONG and "prev_val" in d.evidence["levels_hit"]
    rows2 = [{}] * 4 + [dict(low=98.0, high=99.5, close=99.0), dict(close=99.5, abs_bull_confirmed=True)]
    assert last(AbsorptionReversal(), rows2).action == NO_TRADE


def test_cvd_divergence_short_at_vah():
    det = {"type": "bearish", "price_prev": 106.0, "price_now": 107.0, "cvd_prev": 50.0, "cvd_now": 20.0}
    d = last(CVDDivergence(), [{}] * 3 + [dict(close=105.5, high=106.0, bear_div=True, div_detail=det)])
    assert d.action == SHORT and d.stop > 107.0


def test_ib_breakout_long_in_trend():
    rows = [dict(close=102.5, regime="trending")] * 3 + [dict(close=104.0, high=104.5, open=102.6, delta_pct=0.3,
                                                              rel_volume=1.6, trend_dir=1.0, regime="trending")]
    d = last(IBBreakout(), rows)
    assert d.action == LONG and d.take_profit == pytest.approx(109.0)
    rows[-1]["regime"] = "balanced"
    assert last(IBBreakout(), rows).action == NO_TRADE


def test_va_acceptance_long():
    rows = [dict(regime="trending", cvd_total=float(i)) for i in range(5)] + [
        dict(regime="trending", close=107.5, accept_above_vah=True, va_migration="overlapping_higher", cvd_total=10.0)]
    d = last(VAAcceptance(), rows)
    assert d.action == LONG and d.take_profit == pytest.approx(118.0)


def test_liquidity_sweep_short():
    rows = [dict(high=105.0, low=99.0)] * 25 + [dict(high=106.0, low=104.0, open=105.5, close=104.2, rel_volume=2.0)]
    d = last(LiquiditySweep(), rows)
    assert d.action == SHORT and d.stop > 106.0 and d.take_profit == 100.0


def test_min_rr_rejects_weak_structural_target():
    # VAH reversal where POC target is too close to give R:R >= 1.2
    d = last(VAReversal(), [{}] * 3 + [dict(high=120.0, close=101.0, open=106.0, reject_above_vah=True, delta_pct=-0.3)])
    assert d.action == NO_TRADE
    assert any(c.name == "min_risk_reward" and not c.passed for c in d.conditions)


def test_combiner_conflict_unclear_and_choice():
    long_row = dict(open=101.0, low=100.2, high=102.5, close=102.0, poc_reject_bull=True, delta_pct=0.2)
    df = frame([{}] * 3 + [long_row])
    cd = combine([POCRejection()], df, 3)
    assert cd.action == LONG and cd.to_dict()["headline"] == "WHY LONG?"
    df_u = frame([{}] * 3 + [dict(long_row, regime="unclear")])
    assert combine([POCRejection()], df_u, 3).action == NO_TRADE
    # conflict: POC long + VA reversal short on the same bar
    both = dict(long_row, high=107.5, reject_above_vah=True, close=102.0)
    both["delta_pct"] = 0.2
    df_c = frame([{}] * 3 + [both])
    s_short = VAReversal(StrategyParams(require_delta_confirmation=False))
    cd = combine([POCRejection(), s_short], df_c, 3)
    if all(d.is_trade for d in cd.decisions):
        assert cd.action == NO_TRADE and "Conflicting" in cd.reasons[0]
    assert combine([], df, 3).action == NO_TRADE
    assert combine([POCRejection()], df, 3, CombinerConfig(mode="consensus", min_agree=2)).action == NO_TRADE


# ----------------------------------------------------------------- risk
FILTERS = {"step_size": 0.001, "min_qty": 0.001, "min_notional": 100.0, "market_step_size": 0.001, "market_min_qty": 0.001}


def test_position_size_fixed_fractional_rounds_down():
    cfg = RiskConfig(risk_per_trade_pct=1.0, max_leverage=10)
    r = position_size(10_000, 30_000, 29_700, cfg, FILTERS)  # risk 100 / 300 = 0.3333 -> 0.333
    assert r.ok and r.qty == pytest.approx(0.333) and r.risk_amount <= 100.0


def test_position_size_leverage_cap():
    cfg = RiskConfig(risk_per_trade_pct=1.0, max_leverage=2)
    r = position_size(1_000, 30_000, 29_999, cfg, FILTERS)  # tiny stop -> huge qty -> capped to 2x
    assert r.ok and r.notional <= 2_000 + 1e-6 and "capped" in r.reasons[0]


def test_position_size_min_notional_rejects():
    r = position_size(100, 30_000, 29_000, RiskConfig(), FILTERS)
    assert not r.ok


def test_risk_multiplier_only_reduces():
    cfg = RiskConfig(risk_per_trade_pct=1.0, max_leverage=10)
    a = position_size(10_000, 100, 99, cfg, {}, 1.0)
    b = position_size(10_000, 100, 99, cfg, {}, 5.0)  # >1 is clamped to 1
    c = position_size(10_000, 100, 99, cfg, {}, 0.5)
    assert a.qty == b.qty and c.qty == pytest.approx(a.qty / 2)


def test_risk_config_validation():
    with pytest.raises(ValueError):
        RiskConfig(risk_per_trade_pct=5).validate()
    with pytest.raises(ValueError):
        RiskConfig(max_leverage=50).validate()
    with pytest.raises(ValueError):
        RiskConfig(require_stop_loss=False).validate()
    with pytest.raises(ValueError):
        RiskConfig(volatile_regime_risk_multiplier=2).validate()
    d = RiskConfig().to_dict()
    assert d["risk_per_trade_pct"] <= 1 and d["max_leverage"] <= 3  # conservative defaults


def _check(rm, **kw):
    args = dict(equity=10_000, side="BUY", entry=30_000, stop=29_700, take_profit=30_600, open_positions=[],
                symbol="BTCUSDT", filters=FILTERS, regime="balanced", now=1_700_000_000)
    args.update(kw)
    return rm.check_entry(**args)


def test_risk_approves_normal_trade():
    rc = _check(RiskManager())
    assert rc.approved and rc.size.qty > 0


def test_risk_blocks_pyramiding_and_wrong_stop_and_emergency():
    rm = RiskManager()
    assert not _check(rm, open_positions=[{"symbol": "BTCUSDT", "qty": 0.1}]).approved
    assert not _check(rm, stop=30_100).approved
    assert not _check(rm, stop=None).approved
    rm.emergency_stop("test")
    rc = _check(rm)
    assert not rc.approved and any("emergency" in r for r in rc.reasons)


def test_daily_loss_consecutive_losses_cooldown():
    rm = RiskManager(RiskConfig(max_daily_loss_pct=2.0, max_consecutive_losses=2, cooldown_after_loss_min=30))
    now = 1_699_920_000  # 2023-11-14 00:00 UTC
    _check(rm, now=now)
    rm.record_trade_result(-50, now=now)
    rc = _check(rm, now=now + 60)
    assert not rc.approved and any("loss_cooldown" in r for r in rc.reasons)
    rm.record_trade_result(-50, now=now)
    rc = _check(rm, now=now + 3600)
    assert any("max_consecutive_losses" in r for r in rc.reasons)
    rm.record_trade_result(-150, now=now)
    rc = _check(rm, now=now + 7200)
    assert any("max_daily_loss" in r for r in rc.reasons)
    # next UTC day: daily limits and consecutive-loss pause reset
    rc = _check(rm, now=now + 86400 * 2)
    assert rc.approved


def test_max_drawdown_halt_requires_manual_reset():
    rm = RiskManager(RiskConfig(max_drawdown_pct=5.0))
    _check(rm, equity=10_000)
    rc = _check(rm, equity=9_400, now=1_700_000_000 + 86400 * 3)
    assert not rc.approved and rm.state.halted_reason
    rm.reset_halt()
    assert rm.state.halted_reason is None


def test_stale_data_and_api_failures_block_entries():
    rm = RiskManager()
    assert not _check(rm, data_age_s=120).approved
    assert not _check(rm, api_failures=5).approved
    assert not _check(rm, regime="unclear").approved


def test_volatile_regime_halves_size():
    a = _check(RiskManager(), regime="balanced").size.qty
    b = _check(RiskManager(), regime="volatile").size.qty
    assert b == pytest.approx(round(a / 2, 3), abs=0.001)
