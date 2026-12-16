"""The eight AMT / order-flow strategies (A-H).

All references to "previous" value area / POC mean the last *completed* session's
volume profile. ``tol`` = ``level_tolerance_atr`` x ATR. The entry reference is the
close of the signal bar; execution happens on the next bar (backtest: next open +
slippage; live: market order right after the bar closes).
"""

from __future__ import annotations

import pandas as pd

from .base import LONG, SHORT, Condition, Decision, Strategy, flag, fmt, num


def _delta_check(p, row, side) -> Condition:
    dp = num(row, "delta_pct")
    if not p.require_delta_confirmation:
        return Condition("delta_confirmation", True, "disabled", "confirmation")
    if dp is None:
        return Condition("delta_confirmation", False, "no aggressor-side data", "confirmation")
    ok = dp > 0 if side == LONG else dp < 0
    return Condition("delta_confirmation", ok, f"delta%={dp:.3f} {'>' if side == LONG else '<'} 0", "confirmation")


# --------------------------------------------------------------------------- A
class POCRejection(Strategy):
    key = "poc_rejection"
    name = "A. POC Rejection"
    description = ("Price returns to the previous session's Point of Control, is rejected there "
                   "and closes back away from it with supporting delta. Rotational trade toward the VA edge.")
    default_regimes = ("balanced", "contracting_auction", "low_volatility")
    entry_rules = ("Long: bar opened above prev POC, low touched POC (+tol), closed above POC+tol and up; close inside prev VA.",
                   "Short: mirrored below POC.", "Confirmation: bar delta in trade direction.")
    exit_rules = ("Target: prev VAH (long) / prev VAL (short); stop beyond the bar extreme/POC by stop_atr_buffer x ATR.",
                  "Time stop: max_holding_bars.")
    invalidation_rules = ("Exit if a bar closes beyond the POC by 0.5 ATR against the trade (acceptance through POC).",)

    def _evaluate(self, df, i, row, atr, d):
        p = self.params
        poc, vah, val, c = num(row, "prev_poc"), num(row, "prev_vah"), num(row, "prev_val"), float(row["close"])
        if None in (poc, vah, val):
            d.conditions.append(Condition("previous_profile", False, "no completed previous session yet"))
            return
        d.evidence.update(prev_poc=poc, prev_vah=vah, prev_val=val, close=c, low=float(row["low"]), high=float(row["high"]))
        inside = val <= c <= vah
        for side, ev in ((LONG, "poc_reject_bull"), (SHORT, "poc_reject_bear")):
            checks = [Condition(ev, flag(row, ev), f"POC={fmt(poc)} low={fmt(row['low'])} high={fmt(row['high'])} close={fmt(c)}"),
                      Condition("close_inside_prev_value_area", inside, f"VAL={fmt(val)} <= close <= VAH={fmt(vah)}"),
                      _delta_check(p, row, side)]
            if side == LONG:
                stop = min(float(row["low"]), poc) - p.stop_atr_buffer * atr
                target = vah
            else:
                stop = max(float(row["high"]), poc) + p.stop_atr_buffer * atr
                target = val
            if flag(row, ev):
                self._decide(d, side, checks, c, stop, target)
                return
        d.conditions.append(Condition("poc_rejection_event", False, "no POC test rejected on this bar"))

    def invalidated(self, df, i, side, ctx):
        row = df.iloc[i]
        poc, atr = num(row, "prev_poc"), num(row, "atr") or 0
        if poc is None:
            return None
        if side == LONG and row["close"] < poc - 0.5 * atr:
            return f"closed {fmt(row['close'])} below POC {fmt(poc)} - 0.5 ATR"
        if side == SHORT and row["close"] > poc + 0.5 * atr:
            return f"closed {fmt(row['close'])} above POC {fmt(poc)} + 0.5 ATR"
        return None


# --------------------------------------------------------------------------- B
class VAReversal(Strategy):
    key = "va_reversal"
    name = "B. VAH / VAL Reversal"
    description = ("Probe beyond the previous value area edge fails (close back inside, no acceptance) "
                   "with opposing aggression or absorption -> rotate back to POC.")
    default_regimes = ("balanced", "contracting_auction", "low_volatility")
    entry_rules = ("Short: high > prev VAH + tol and close < prev VAH, no acceptance above VAH on the previous bar.",
                   "Long: low < prev VAL - tol and close > prev VAL.",
                   "Confirmation (any one): delta against the probe, absorption candidate, or exhaustion.")
    exit_rules = ("Target: prev POC. Stop: probe extreme + stop_atr_buffer x ATR.",)
    invalidation_rules = ("Exit if price is accepted back beyond the edge (close beyond VAH/VAL + 0.5 ATR).",)

    def _evaluate(self, df, i, row, atr, d):
        p = self.params
        poc, vah, val, c = num(row, "prev_poc"), num(row, "prev_vah"), num(row, "prev_val"), float(row["close"])
        if None in (poc, vah, val):
            d.conditions.append(Condition("previous_profile", False, "no completed previous session yet"))
            return
        d.evidence.update(prev_poc=poc, prev_vah=vah, prev_val=val, close=c, high=float(row["high"]), low=float(row["low"]),
                          delta_pct=num(row, "delta_pct"), abs_bull=num(row, "abs_bull_score"), abs_bear=num(row, "abs_bear_score"))
        if flag(row, "reject_above_vah"):
            conf = (num(row, "delta_pct") or 0) < 0 or flag(row, "abs_bear_candidate") or flag(row, "exhaustion_up")
            checks = [Condition("reject_above_vah", True, f"high {fmt(row['high'])} > VAH {fmt(vah)}, close {fmt(c)} < VAH"),
                      Condition("not_accepted_above_vah", not flag(row, "accept_above_vah"), "no 3-close acceptance", "invalidation"),
                      Condition("seller_response", conf, "delta<0 or bearish absorption or up-exhaustion", "confirmation")]
            self._decide(d, SHORT, checks, c, float(row["high"]) + p.stop_atr_buffer * atr, poc)
            return
        if flag(row, "reject_below_val"):
            conf = (num(row, "delta_pct") or 0) > 0 or flag(row, "abs_bull_candidate") or flag(row, "exhaustion_down")
            checks = [Condition("reject_below_val", True, f"low {fmt(row['low'])} < VAL {fmt(val)}, close {fmt(c)} > VAL"),
                      Condition("not_accepted_below_val", not flag(row, "accept_below_val"), "no 3-close acceptance", "invalidation"),
                      Condition("buyer_response", conf, "delta>0 or bullish absorption or down-exhaustion", "confirmation")]
            self._decide(d, LONG, checks, c, float(row["low"]) - p.stop_atr_buffer * atr, poc)
            return
        d.conditions.append(Condition("value_area_edge_rejection", False, "no probe-and-return at prev VAH/VAL on this bar"))

    def invalidated(self, df, i, side, ctx):
        row = df.iloc[i]
        vah, val, atr = num(row, "prev_vah"), num(row, "prev_val"), num(row, "atr") or 0
        if side == SHORT and vah is not None and row["close"] > vah + 0.5 * atr:
            return "accepted back above VAH"
        if side == LONG and val is not None and row["close"] < val - 0.5 * atr:
            return "accepted back below VAL"
        return None


# --------------------------------------------------------------------------- C
class FailedAuction(Strategy):
    key = "failed_auction"
    name = "C. Failed Auction Reversal"
    description = ("Price breaks the previous session high/low but cannot get acceptance (fewer than "
                   "accept_bars closes beyond) and closes back inside: the auction failed -> fade toward value.")
    default_regimes = ("balanced", "contracting_auction", "low_volatility", "volatile", "expanding_auction")
    entry_rules = ("Short: failed_auction_high event (break of prev session high, no acceptance, close back below).",
                   "Long: failed_auction_low event.", "Confirmation: delta in trade direction.")
    exit_rules = ("Target: prev POC (fallback: developing POC). Stop: extreme of the last lookback bars + buffer.",)
    invalidation_rules = ("Exit if price closes back beyond the failed extreme.",)

    def _evaluate(self, df, i, row, atr, d):
        p = self.params
        c = float(row["close"])
        lb = df.iloc[max(0, i - 6):i + 1]
        target = num(row, "prev_poc") or num(row, "dpoc")
        d.evidence.update(prev_high=num(row, "prev_high"), prev_low=num(row, "prev_low"), close=c, target=target)
        if flag(row, "failed_auction_high"):
            checks = [Condition("failed_auction_high", True, f"broke prev high {fmt(num(row, 'prev_high'))} and closed back below"),
                      _delta_check(p, row, SHORT)]
            self._decide(d, SHORT, checks, c, float(lb["high"].max()) + p.stop_atr_buffer * atr, target)
            return
        if flag(row, "failed_auction_low"):
            checks = [Condition("failed_auction_low", True, f"broke prev low {fmt(num(row, 'prev_low'))} and closed back above"),
                      _delta_check(p, row, LONG)]
            self._decide(d, LONG, checks, c, float(lb["low"].min()) - p.stop_atr_buffer * atr, target)
            return
        d.conditions.append(Condition("failed_auction_event", False, "no failed auction on this bar"))

    def invalidated(self, df, i, side, ctx):
        row = df.iloc[i]
        if side == SHORT and num(row, "prev_high") and row["close"] > row["prev_high"]:
            return "closed back above the failed high"
        if side == LONG and num(row, "prev_low") and row["close"] < row["prev_low"]:
            return "closed back below the failed low"
        return None


# --------------------------------------------------------------------------- D
class AbsorptionReversal(Strategy):
    key = "absorption_reversal"
    name = "D. Absorption Reversal"
    description = ("Confirmed absorption at a reference level: aggressive selling absorbed at support "
                   "(long) or aggressive buying absorbed at resistance (short).")
    default_regimes = ("balanced", "contracting_auction", "low_volatility", "volatile")
    entry_rules = ("Long: abs_bull_confirmed and the absorption bar's low is within tol of prev VAL / prev low / PDL / IB low / session low.",
                   "Short: mirrored at prev VAH / prev high / PDH / IB high / session high.")
    exit_rules = ("Target: prev POC when on the profitable side, else rr_target x risk. Stop: absorption bar extreme + buffer.",)
    invalidation_rules = ("Exit if price trades through the absorption bar extreme on a closing basis.",)

    def _evaluate(self, df, i, row, atr, d):
        p = self.params
        k = 1
        if i < k:
            return
        cand = df.iloc[i - k]
        c = float(row["close"])
        tol = p.level_tolerance_atr * atr
        poc = num(row, "prev_poc")
        if flag(row, "abs_bull_confirmed"):
            refs = {n: num(cand, n) for n in ("prev_val", "prev_low", "pdl", "ib_low", "s_low")}
            near = {n: v for n, v in refs.items() if v is not None and abs(float(cand["low"]) - v) <= tol}
            d.evidence.update(absorption_bar=int(cand["open_time"]), score=num(cand, "abs_bull_score"),
                              levels_checked=refs, levels_hit=near)
            checks = [Condition("bullish_absorption_confirmed", True, f"score={fmt(num(cand, 'abs_bull_score'))}", "entry"),
                      Condition("at_reference_support", bool(near), f"low {fmt(cand['low'])} within {fmt(tol)} of {list(near) or 'none'}")]
            target = poc if poc is not None and poc > c else None
            self._decide(d, LONG, checks, c, float(cand["low"]) - p.stop_atr_buffer * atr, target)
            return
        if flag(row, "abs_bear_confirmed"):
            refs = {n: num(cand, n) for n in ("prev_vah", "prev_high", "pdh", "ib_high", "s_high")}
            near = {n: v for n, v in refs.items() if v is not None and abs(float(cand["high"]) - v) <= tol}
            d.evidence.update(absorption_bar=int(cand["open_time"]), score=num(cand, "abs_bear_score"),
                              levels_checked=refs, levels_hit=near)
            checks = [Condition("bearish_absorption_confirmed", True, f"score={fmt(num(cand, 'abs_bear_score'))}", "entry"),
                      Condition("at_reference_resistance", bool(near), f"high {fmt(cand['high'])} within {fmt(tol)} of {list(near) or 'none'}")]
            target = poc if poc is not None and poc < c else None
            self._decide(d, SHORT, checks, c, float(cand["high"]) + p.stop_atr_buffer * atr, target)
            return
        d.conditions.append(Condition("confirmed_absorption", False,
                                      f"bull={fmt(num(row, 'abs_bull_score'))} bear={fmt(num(row, 'abs_bear_score'))}; none confirmed"))

    def invalidated(self, df, i, side, ctx):
        row = df.iloc[i]
        if side == LONG and row["close"] < ctx.get("signal_low", -1e18):
            return "closed below the absorption low"
        if side == SHORT and row["close"] > ctx.get("signal_high", 1e18):
            return "closed above the absorption high"
        return None


# --------------------------------------------------------------------------- E
class CVDDivergence(Strategy):
    key = "cvd_divergence"
    name = "E. CVD Divergence"
    description = ("Confirmed swing high (low) makes a new extreme while cumulative delta does not, "
                   "at a meaningful location (outside value or at a session/day extreme).")
    default_regimes = ("balanced", "contracting_auction", "low_volatility", "expanding_auction")
    entry_rules = ("Short: bear_div confirmed; pivot high >= prev VAH or within tol of PDH / session high; close below pivot.",
                   "Long: bull_div mirrored.")
    exit_rules = ("Target: prev POC or developing POC. Stop: pivot extreme + buffer.",)
    invalidation_rules = ("Exit if price closes beyond the pivot extreme.",)

    def _evaluate(self, df, i, row, atr, d):
        p = self.params
        c = float(row["close"])
        det = row.get("div_detail") or {}
        tol = p.level_tolerance_atr * atr
        target = num(row, "prev_poc") or num(row, "dpoc")
        if flag(row, "bear_div"):
            ph = det.get("price_now")
            vah, pdh, sh = num(row, "prev_vah"), num(row, "pdh"), num(row, "s_high")
            loc = (vah is not None and ph >= vah) or any(v is not None and abs(ph - v) <= tol for v in (pdh, sh))
            d.evidence.update(divergence=det, prev_vah=vah, pdh=pdh, session_high=sh)
            checks = [Condition("bearish_cvd_divergence", True, f"price HH {fmt(det.get('price_prev'))}->{fmt(ph)}, CVD LH {fmt(det.get('cvd_prev'))}->{fmt(det.get('cvd_now'))}"),
                      Condition("location_outside_value_or_extreme", bool(loc), "pivot >= VAH or at PDH/session high"),
                      Condition("close_below_pivot", c < ph, f"close {fmt(c)} < pivot {fmt(ph)}", "confirmation")]
            if target is not None and target >= c:
                target = None
            self._decide(d, SHORT, checks, c, ph + p.stop_atr_buffer * atr, target)
            return
        if flag(row, "bull_div"):
            pl = det.get("price_now")
            val, pdl, sl = num(row, "prev_val"), num(row, "pdl"), num(row, "s_low")
            loc = (val is not None and pl <= val) or any(v is not None and abs(pl - v) <= tol for v in (pdl, sl))
            d.evidence.update(divergence=det, prev_val=val, pdl=pdl, session_low=sl)
            checks = [Condition("bullish_cvd_divergence", True, f"price LL {fmt(det.get('price_prev'))}->{fmt(pl)}, CVD HL {fmt(det.get('cvd_prev'))}->{fmt(det.get('cvd_now'))}"),
                      Condition("location_outside_value_or_extreme", bool(loc), "pivot <= VAL or at PDL/session low"),
                      Condition("close_above_pivot", c > pl, f"close {fmt(c)} > pivot {fmt(pl)}", "confirmation")]
            if target is not None and target <= c:
                target = None
            self._decide(d, LONG, checks, c, pl - p.stop_atr_buffer * atr, target)
            return
        d.conditions.append(Condition("cvd_divergence", False, "no confirmed divergence on this bar"))

    def invalidated(self, df, i, side, ctx):
        row = df.iloc[i]
        if side == SHORT and row["close"] > ctx.get("stop_ref", 1e18):
            return "closed above divergence pivot"
        if side == LONG and row["close"] < ctx.get("stop_ref", -1e18):
            return "closed below divergence pivot"
        return None


# --------------------------------------------------------------------------- F
class IBBreakout(Strategy):
    key = "ib_breakout"
    name = "F. Initial Balance Breakout"
    description = "After the Initial Balance completes, first close beyond the IB with aggression and volume in a trending/expanding regime."
    default_regimes = ("trending", "expanding_auction")
    entry_rules = ("Long: IB complete; close > IB high and previous close <= IB high (first break); delta>0; rel_volume >= min_rel_volume; trend not down.",
                   "Short: mirrored at IB low.")
    exit_rules = ("Target: 1x IB range extension. Stop: back inside IB by 0.5 ATR (min) beyond the IB edge.",)
    invalidation_rules = ("Exit if price closes back inside the IB by more than 25% of the IB range.",)

    def _evaluate(self, df, i, row, atr, d):
        p = self.params
        if i < 1:
            return
        prev = df.iloc[i - 1]
        ibh, ibl, c = num(row, "ib_high"), num(row, "ib_low"), float(row["close"])
        complete = flag(row, "ib_complete") and flag(prev, "ib_complete")
        if ibh is None or ibl is None or not complete or prev.get("session_start") != row.get("session_start"):
            d.conditions.append(Condition("ib_complete", False, "Initial Balance not complete for this session"))
            return
        ib_range = ibh - ibl
        rv = num(row, "rel_volume")
        trend = num(row, "trend_dir") or 0
        d.evidence.update(ib_high=ibh, ib_low=ibl, ib_range=ib_range, close=c, rel_volume=rv, trend_dir=trend)
        rv_ok = Condition("relative_volume", rv is not None and rv >= p.min_rel_volume, f"rel_volume={fmt(rv)} >= {p.min_rel_volume}", "confirmation")
        if c > ibh and float(prev["close"]) <= ibh:
            checks = [Condition("first_close_above_ib", True, f"close {fmt(c)} > IBH {fmt(ibh)}"),
                      _delta_check(p, row, LONG), rv_ok,
                      Condition("trend_not_down", trend >= 0, f"trend_dir={trend}", "invalidation")]
            self._decide(d, LONG, checks, c, ibh - max(0.5 * atr, 0.25 * ib_range) - p.stop_atr_buffer * atr, ibh + ib_range)
            return
        if c < ibl and float(prev["close"]) >= ibl:
            checks = [Condition("first_close_below_ib", True, f"close {fmt(c)} < IBL {fmt(ibl)}"),
                      _delta_check(p, row, SHORT), rv_ok,
                      Condition("trend_not_up", trend <= 0, f"trend_dir={trend}", "invalidation")]
            self._decide(d, SHORT, checks, c, ibl + max(0.5 * atr, 0.25 * ib_range) + p.stop_atr_buffer * atr, ibl - ib_range)
            return
        d.conditions.append(Condition("ib_break", False, f"close {fmt(c)} inside IB [{fmt(ibl)}, {fmt(ibh)}] or not first break"))

    def invalidated(self, df, i, side, ctx):
        row = df.iloc[i]
        ibh, ibl = num(row, "ib_high"), num(row, "ib_low")
        if ibh is None or ibl is None:
            return None
        r = ibh - ibl
        if side == LONG and row["close"] < ibh - 0.25 * r:
            return "closed back inside IB"
        if side == SHORT and row["close"] > ibl + 0.25 * r:
            return "closed back inside IB"
        return None


# --------------------------------------------------------------------------- G
class VAAcceptance(Strategy):
    key = "va_acceptance"
    name = "G. Value Area Acceptance Breakout"
    description = "Price is accepted outside the previous value area (N consecutive closes) while value migrates the same way and CVD agrees."
    default_regimes = ("trending", "expanding_auction")
    entry_rules = ("Long: accept_above_vah becomes true on this bar; VA migration higher/overlapping_higher; CVD rising over the acceptance bars.",
                   "Short: mirrored below VAL.")
    exit_rules = ("Target: VA edge + one previous VA width. Stop: back inside value (VAH - buffer for longs).",)
    invalidation_rules = ("Exit if a bar closes back inside the previous value area.",)

    def _evaluate(self, df, i, row, atr, d):
        p = self.params
        vah, val, c = num(row, "prev_vah"), num(row, "prev_val"), float(row["close"])
        if None in (vah, val) or i < 4:
            d.conditions.append(Condition("previous_profile", False, "no completed previous session yet"))
            return
        prev = df.iloc[i - 1]
        width = vah - val
        mig = str(row.get("va_migration"))
        cvd_now, cvd_then = num(row, "cvd_total"), num(df.iloc[i - 3], "cvd_total")
        d.evidence.update(prev_vah=vah, prev_val=val, va_width=width, va_migration=mig, cvd_now=cvd_now, cvd_3_bars_ago=cvd_then)
        if flag(row, "accept_above_vah") and not flag(prev, "accept_above_vah"):
            checks = [Condition("acceptance_above_vah", True, f"3 closes > VAH {fmt(vah)}"),
                      Condition("value_migrating_up", mig in ("higher", "overlapping_higher"), f"va_migration={mig}"),
                      Condition("cvd_rising", cvd_now is not None and cvd_then is not None and cvd_now > cvd_then,
                                f"CVD {fmt(cvd_then)} -> {fmt(cvd_now)}", "confirmation")]
            self._decide(d, LONG, checks, c, vah - p.stop_atr_buffer * atr, vah + width)
            return
        if flag(row, "accept_below_val") and not flag(prev, "accept_below_val"):
            checks = [Condition("acceptance_below_val", True, f"3 closes < VAL {fmt(val)}"),
                      Condition("value_migrating_down", mig in ("lower", "overlapping_lower"), f"va_migration={mig}"),
                      Condition("cvd_falling", cvd_now is not None and cvd_then is not None and cvd_now < cvd_then,
                                f"CVD {fmt(cvd_then)} -> {fmt(cvd_now)}", "confirmation")]
            self._decide(d, SHORT, checks, c, val + p.stop_atr_buffer * atr, val - width)
            return
        d.conditions.append(Condition("new_acceptance", False, "no new acceptance outside previous value"))

    def invalidated(self, df, i, side, ctx):
        row = df.iloc[i]
        if side == LONG and num(row, "prev_vah") and row["close"] < row["prev_vah"]:
            return "closed back inside value"
        if side == SHORT and num(row, "prev_val") and row["close"] > row["prev_val"]:
            return "closed back inside value"
        return None


# --------------------------------------------------------------------------- H
class LiquiditySweep(Strategy):
    key = "liquidity_sweep"
    name = "H. Liquidity Sweep and Rejection"
    description = ("Price runs the stops beyond an obvious level (PDH/PDL, previous session extreme or "
                   "20-bar swing) on high relative volume and closes back inside the same bar.")
    default_regimes = ("balanced", "contracting_auction", "low_volatility", "volatile", "expanding_auction")
    entry_rules = ("Short: high > level and close < level; rel_volume >= 1.5; close in lower half of bar.",
                   "Long: mirrored below a low level.")
    exit_rules = ("Target: prev POC / developing POC when on the profitable side, else rr_target x risk. Stop: sweep extreme + buffer.",)
    invalidation_rules = ("Exit if price closes beyond the sweep extreme.",)

    def _evaluate(self, df, i, row, atr, d):
        p = self.params
        if i < 21:
            return
        c, h, l = float(row["close"]), float(row["high"]), float(row["low"])
        rng = max(h - l, 1e-12)
        clv = (c - l) / rng
        swing_hi = float(df["high"].iloc[i - 20:i].max())
        swing_lo = float(df["low"].iloc[i - 20:i].min())
        highs = {"pdh": num(row, "pdh"), "prev_high": num(row, "prev_high"), "swing_high_20": swing_hi}
        lows = {"pdl": num(row, "pdl"), "prev_low": num(row, "prev_low"), "swing_low_20": swing_lo}
        rv = num(row, "rel_volume")
        rv_ok = Condition("stop_run_volume", rv is not None and rv >= max(1.5, p.min_rel_volume), f"rel_volume={fmt(rv)} >= 1.5", "confirmation")
        swept_hi = {k: v for k, v in highs.items() if v is not None and h > v and c < v}
        swept_lo = {k: v for k, v in lows.items() if v is not None and l < v and c > v}
        target_ref = num(row, "prev_poc") or num(row, "dpoc")
        d.evidence.update(high=h, low=l, close=c, clv=clv, rel_volume=rv, high_levels=highs, low_levels=lows)
        if swept_hi and not swept_lo:
            checks = [Condition("swept_high_level", True, f"swept {swept_hi}"), rv_ok,
                      Condition("close_lower_half", clv < 0.5, f"CLV={clv:.2f} < 0.5", "confirmation")]
            tgt = target_ref if target_ref is not None and target_ref < c else None
            self._decide(d, SHORT, checks, c, h + p.stop_atr_buffer * atr, tgt)
            return
        if swept_lo and not swept_hi:
            checks = [Condition("swept_low_level", True, f"swept {swept_lo}"), rv_ok,
                      Condition("close_upper_half", clv > 0.5, f"CLV={clv:.2f} > 0.5", "confirmation")]
            tgt = target_ref if target_ref is not None and target_ref > c else None
            self._decide(d, LONG, checks, c, l - p.stop_atr_buffer * atr, tgt)
            return
        d.conditions.append(Condition("liquidity_sweep", False, "no single-sided sweep and close-back on this bar"))

    def invalidated(self, df, i, side, ctx):
        row = df.iloc[i]
        if side == SHORT and row["close"] > ctx.get("signal_high", 1e18):
            return "closed above sweep high"
        if side == LONG and row["close"] < ctx.get("signal_low", -1e18):
            return "closed below sweep low"
        return None


STRATEGY_CLASSES: dict[str, type[Strategy]] = {cls.key: cls for cls in (
    POCRejection, VAReversal, FailedAuction, AbsorptionReversal, CVDDivergence, IBBreakout, VAAcceptance, LiquiditySweep)}


def build_strategies(configs: dict[str, dict] | None = None, only: list[str] | None = None) -> list[Strategy]:
    from .base import StrategyParams

    configs = configs or {}
    out = []
    for key, cls in STRATEGY_CLASSES.items():
        if only is not None and key not in only:
            continue
        params = StrategyParams.from_dict(configs.get(key))
        if params.enabled:
            out.append(cls(params))
    return out


def all_strategy_docs(configs: dict[str, dict] | None = None) -> list[dict]:
    from .base import StrategyParams

    configs = configs or {}
    return [cls(StrategyParams.from_dict(configs.get(k))).doc() for k, cls in STRATEGY_CLASSES.items()]


__all__ = ["STRATEGY_CLASSES", "build_strategies", "all_strategy_docs", "Decision", "pd"]
