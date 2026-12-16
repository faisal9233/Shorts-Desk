# Strategies

> Generated from the code by `backend/scripts/gen_strategy_docs.py`. Do not edit by hand.

Every strategy is **research only until it is validated** with the backtester on out-of-sample data.
No strategy in this project is claimed to be profitable. Each strategy reads only causal features (bar *t*
and earlier); orders are simulated or sent at the **next** bar.

Common to all strategies (`StrategyParams`):

* **Regime filter**: the strategy only fires in its `allowed_regimes` (defaults listed per strategy). In an
  `unclear` regime nothing trades.
* **Stops**: always set. Placed beyond the structural level plus `stop_atr_buffer x ATR`. Stops cannot be disabled.
* **Targets**: `target_mode = level` (the next AMT level) or `rr` (`rr_target x risk`). The trade is skipped if the
  reward:risk is below `min_rr`.
* **Sizing**: by the independent risk engine (fixed fractional risk per trade, multiplied by the regime risk
  multiplier, which is never above 1).
* **Max hold**: `max_holding_bars`. **Cooldown**: `cooldown_bars` after a trade on the same symbol.
* **Explanation**: every evaluation returns WHY LONG / WHY SHORT / WHY NO TRADE with each condition, its value
  and whether it passed.

## A. POC Rejection (`poc_rejection`)

Price returns to the previous session's Point of Control, is rejected there and closes back away from it with supporting delta. Rotational trade toward the VA edge.

**Default regimes:** balanced, contracting_auction, low_volatility

**Entry**

* Long: bar opened above prev POC, low touched POC (+tol), closed above POC+tol and up; close inside prev VA.
* Short: mirrored below POC.
* Confirmation: bar delta in trade direction.

**Exit**

* Target: prev VAH (long) / prev VAL (short); stop beyond the bar extreme/POC by stop_atr_buffer x ATR.
* Time stop: max_holding_bars.

**Invalidation**

* Exit if a bar closes beyond the POC by 0.5 ATR against the trade (acceptance through POC).

**Parameters (defaults)**

| Parameter | Default |
|---|---|
| `enabled` | `True` |
| `allowed_regimes` | `None` |
| `stop_atr_buffer` | `0.25` |
| `target_mode` | `level` |
| `rr_target` | `2.0` |
| `min_rr` | `1.2` |
| `max_holding_bars` | `48` |
| `cooldown_bars` | `6` |
| `require_delta_confirmation` | `True` |
| `min_rel_volume` | `1.2` |
| `level_tolerance_atr` | `0.25` |

## B. VAH / VAL Reversal (`va_reversal`)

Probe beyond the previous value area edge fails (close back inside, no acceptance) with opposing aggression or absorption -> rotate back to POC.

**Default regimes:** balanced, contracting_auction, low_volatility

**Entry**

* Short: high > prev VAH + tol and close < prev VAH, no acceptance above VAH on the previous bar.
* Long: low < prev VAL - tol and close > prev VAL.
* Confirmation (any one): delta against the probe, absorption candidate, or exhaustion.

**Exit**

* Target: prev POC. Stop: probe extreme + stop_atr_buffer x ATR.

**Invalidation**

* Exit if price is accepted back beyond the edge (close beyond VAH/VAL + 0.5 ATR).

**Parameters (defaults)**

| Parameter | Default |
|---|---|
| `enabled` | `True` |
| `allowed_regimes` | `None` |
| `stop_atr_buffer` | `0.25` |
| `target_mode` | `level` |
| `rr_target` | `2.0` |
| `min_rr` | `1.2` |
| `max_holding_bars` | `48` |
| `cooldown_bars` | `6` |
| `require_delta_confirmation` | `True` |
| `min_rel_volume` | `1.2` |
| `level_tolerance_atr` | `0.25` |

## C. Failed Auction Reversal (`failed_auction`)

Price breaks the previous session high/low but cannot get acceptance (fewer than accept_bars closes beyond) and closes back inside: the auction failed -> fade toward value.

**Default regimes:** balanced, contracting_auction, low_volatility, volatile, expanding_auction

**Entry**

* Short: failed_auction_high event (break of prev session high, no acceptance, close back below).
* Long: failed_auction_low event.
* Confirmation: delta in trade direction.

**Exit**

* Target: prev POC (fallback: developing POC). Stop: extreme of the last lookback bars + buffer.

**Invalidation**

* Exit if price closes back beyond the failed extreme.

**Parameters (defaults)**

| Parameter | Default |
|---|---|
| `enabled` | `True` |
| `allowed_regimes` | `None` |
| `stop_atr_buffer` | `0.25` |
| `target_mode` | `level` |
| `rr_target` | `2.0` |
| `min_rr` | `1.2` |
| `max_holding_bars` | `48` |
| `cooldown_bars` | `6` |
| `require_delta_confirmation` | `True` |
| `min_rel_volume` | `1.2` |
| `level_tolerance_atr` | `0.25` |

## D. Absorption Reversal (`absorption_reversal`)

Confirmed absorption at a reference level: aggressive selling absorbed at support (long) or aggressive buying absorbed at resistance (short).

**Default regimes:** balanced, contracting_auction, low_volatility, volatile

**Entry**

* Long: abs_bull_confirmed and the absorption bar's low is within tol of prev VAL / prev low / PDL / IB low / session low.
* Short: mirrored at prev VAH / prev high / PDH / IB high / session high.

**Exit**

* Target: prev POC when on the profitable side, else rr_target x risk. Stop: absorption bar extreme + buffer.

**Invalidation**

* Exit if price trades through the absorption bar extreme on a closing basis.

**Parameters (defaults)**

| Parameter | Default |
|---|---|
| `enabled` | `True` |
| `allowed_regimes` | `None` |
| `stop_atr_buffer` | `0.25` |
| `target_mode` | `level` |
| `rr_target` | `2.0` |
| `min_rr` | `1.2` |
| `max_holding_bars` | `48` |
| `cooldown_bars` | `6` |
| `require_delta_confirmation` | `True` |
| `min_rel_volume` | `1.2` |
| `level_tolerance_atr` | `0.25` |

## E. CVD Divergence (`cvd_divergence`)

Confirmed swing high (low) makes a new extreme while cumulative delta does not, at a meaningful location (outside value or at a session/day extreme).

**Default regimes:** balanced, contracting_auction, low_volatility, expanding_auction

**Entry**

* Short: bear_div confirmed; pivot high >= prev VAH or within tol of PDH / session high; close below pivot.
* Long: bull_div mirrored.

**Exit**

* Target: prev POC or developing POC. Stop: pivot extreme + buffer.

**Invalidation**

* Exit if price closes beyond the pivot extreme.

**Parameters (defaults)**

| Parameter | Default |
|---|---|
| `enabled` | `True` |
| `allowed_regimes` | `None` |
| `stop_atr_buffer` | `0.25` |
| `target_mode` | `level` |
| `rr_target` | `2.0` |
| `min_rr` | `1.2` |
| `max_holding_bars` | `48` |
| `cooldown_bars` | `6` |
| `require_delta_confirmation` | `True` |
| `min_rel_volume` | `1.2` |
| `level_tolerance_atr` | `0.25` |

## F. Initial Balance Breakout (`ib_breakout`)

After the Initial Balance completes, first close beyond the IB with aggression and volume in a trending/expanding regime.

**Default regimes:** trending, expanding_auction

**Entry**

* Long: IB complete; close > IB high and previous close <= IB high (first break); delta>0; rel_volume >= min_rel_volume; trend not down.
* Short: mirrored at IB low.

**Exit**

* Target: 1x IB range extension. Stop: back inside IB by 0.5 ATR (min) beyond the IB edge.

**Invalidation**

* Exit if price closes back inside the IB by more than 25% of the IB range.

**Parameters (defaults)**

| Parameter | Default |
|---|---|
| `enabled` | `True` |
| `allowed_regimes` | `None` |
| `stop_atr_buffer` | `0.25` |
| `target_mode` | `level` |
| `rr_target` | `2.0` |
| `min_rr` | `1.2` |
| `max_holding_bars` | `48` |
| `cooldown_bars` | `6` |
| `require_delta_confirmation` | `True` |
| `min_rel_volume` | `1.2` |
| `level_tolerance_atr` | `0.25` |

## G. Value Area Acceptance Breakout (`va_acceptance`)

Price is accepted outside the previous value area (N consecutive closes) while value migrates the same way and CVD agrees.

**Default regimes:** trending, expanding_auction

**Entry**

* Long: accept_above_vah becomes true on this bar; VA migration higher/overlapping_higher; CVD rising over the acceptance bars.
* Short: mirrored below VAL.

**Exit**

* Target: VA edge + one previous VA width. Stop: back inside value (VAH - buffer for longs).

**Invalidation**

* Exit if a bar closes back inside the previous value area.

**Parameters (defaults)**

| Parameter | Default |
|---|---|
| `enabled` | `True` |
| `allowed_regimes` | `None` |
| `stop_atr_buffer` | `0.25` |
| `target_mode` | `level` |
| `rr_target` | `2.0` |
| `min_rr` | `1.2` |
| `max_holding_bars` | `48` |
| `cooldown_bars` | `6` |
| `require_delta_confirmation` | `True` |
| `min_rel_volume` | `1.2` |
| `level_tolerance_atr` | `0.25` |

## H. Liquidity Sweep and Rejection (`liquidity_sweep`)

Price runs the stops beyond an obvious level (PDH/PDL, previous session extreme or 20-bar swing) on high relative volume and closes back inside the same bar.

**Default regimes:** balanced, contracting_auction, low_volatility, volatile, expanding_auction

**Entry**

* Short: high > level and close < level; rel_volume >= 1.5; close in lower half of bar.
* Long: mirrored below a low level.

**Exit**

* Target: prev POC / developing POC when on the profitable side, else rr_target x risk. Stop: sweep extreme + buffer.

**Invalidation**

* Exit if price closes beyond the sweep extreme.

**Parameters (defaults)**

| Parameter | Default |
|---|---|
| `enabled` | `True` |
| `allowed_regimes` | `None` |
| `stop_atr_buffer` | `0.25` |
| `target_mode` | `level` |
| `rr_target` | `2.0` |
| `min_rr` | `1.2` |
| `max_holding_bars` | `48` |
| `cooldown_bars` | `6` |
| `require_delta_confirmation` | `True` |
| `min_rel_volume` | `1.2` |
| `level_tolerance_atr` | `0.25` |

## Combination engine

Signals are never blindly combined. For each bar the combiner:

1. Returns NO TRADE when the regime is `unclear`.
2. Evaluates every enabled strategy; each applies its own regime filter.
3. Returns NO TRADE when one strategy wants LONG and another wants SHORT on the same bar.
4. Mode `best` (default): ranks signals by the regime's priority list, then confidence, then R:R, and takes the first. Mode `consensus`: requires at least `min_agree` (default 2) strategies on the same side; the highest-ranked one supplies stop and target.

Regime priority used by `best` mode:

* `balanced`: va_reversal, poc_rejection, failed_auction, absorption_reversal, liquidity_sweep, cvd_divergence
* `contracting_auction`: va_reversal, poc_rejection, absorption_reversal, failed_auction, liquidity_sweep, cvd_divergence
* `low_volatility`: poc_rejection, va_reversal, absorption_reversal, failed_auction, liquidity_sweep, cvd_divergence
* `trending`: va_acceptance, ib_breakout
* `expanding_auction`: va_acceptance, ib_breakout, failed_auction, liquidity_sweep, cvd_divergence
* `volatile`: failed_auction, liquidity_sweep, absorption_reversal

## Comparison report

When a backtest runs more than one strategy, the result contains `strategy_comparison`: each strategy run on its own (same data, costs and risk rules) plus the COMBINED row, with total trades, net profit, win rate, profit factor, max drawdown %, Sharpe, expectancy and `statistically_meaningful` (false below 30 trades).
