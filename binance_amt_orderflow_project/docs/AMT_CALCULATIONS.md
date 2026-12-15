# Calculation methods: AMT, order flow, absorption, regime

All per-bar features are **causal**. The value at bar *t* uses bars ≤ *t* only, and only **closed** bars in live
trading. Tests recompute the features on truncated data and require identical values, so nothing repaints.
The code docstrings (`amt/profile.py`, `amt/engine.py`, `orderflow/*.py`, `regime.py`) are the authoritative,
line-level description. This document summarises them.

## Data provenance labels

| Label | Meaning |
|---|---|
| **observed** | Reported by Binance: OHLCV, kline taker-buy volume, aggTrades with the aggressor flag, depth snapshots and diffs |
| **estimated** | An approximation of something Binance does not report. Mainly volume-at-price built from candles. |
| **derived** | A model output computed from observed inputs (scores, divergences, regimes) |

When a needed input is missing (for example a CSV without taker-buy volume), the dependent columns are **NaN**
and the UI says the metric is unavailable. Values are never invented.

## Sessions (`amt/sessions.py`)

A session is a start time plus a duration in an IANA time zone, so DST is handled. Presets: `utc_daily`
(00:00 UTC, 24 h), `malaysia_daily` (00:00 Asia/Kuala_Lumpur), `malaysia_business` (09:00 MYT), `london` and
`new_york`. A custom session is any time zone, start, duration and IB length. Bars outside a session (for
sessions shorter than 24 h) belong to no session.

## Volume profile and value area (`amt/profile.py`)

* **Price buckets**: by default ≈ 0.02% of price rounded to a 1/2/5 step (`suggest_bucket`). Configurable per symbol.
* **Volume at price**
  * From trades (**observed**): each aggTrade's quantity goes to its bucket.
  * From candles (**estimated**): each candle's volume is spread uniformly over the buckets between its low and high.
* **POC**: the bucket with the most volume. Ties go to the bucket nearest the profile's range midpoint, then the lower price.
* **Value area (70%, CBOT two-row method)**: start at the POC. Compare the summed volume of the next two buckets
  above with the next two below, add the larger pair, and repeat until ≥ 70% of total volume is included. If the
  pairs are equal, both are added. At the profile edge, the single remaining bucket (or none) is used. VAH is the
  upper bound of the highest included bucket and VAL the lower bound of the lowest.
* **Developing POC/VAH/VAL** (`dpoc`, `dvah`, `dval`): the same calculation on the session's bars up to *t*.
* **VWAP**: the session's cumulative (typical price × volume) / cumulative volume, where typical = (H+L+C)/3.

## Market profile, TPO (`tpo_profile`)

The session is cut into `tpo_minutes` periods (letters A, B, …). A bucket gets one TPO per period in which any
bar's [low, high] covered it. The result is only marked `reliable` when the bars are no longer than the TPO period.

* **Single prints**: interior runs of ≥ `min_single_print_buckets` buckets with exactly one TPO.
* **Excess high/low**: a single-TPO run touching the session extreme, of ≥ `min_excess_buckets` buckets. It is an
  auction tail.
* **Poor high/low**: a session extreme with ≥ 2 TPOs and no tail (an unfinished auction).

## Levels and events (`amt/engine.py`)

| Feature | Definition |
|---|---|
| Initial Balance | High/low of the first `ib_minutes` of the session. `ib_complete` after that. |
| `prev_poc/vah/val`, `prev_high/low` | From the previous **completed** session |
| PDH/PDL | Previous calendar day high/low in the session time zone |
| PWH/PWL | Previous Monday–Sunday week high/low in the session time zone |
| VA migration | Developing VA vs previous VA: higher, lower, overlapping higher/lower, inside, outside. `va_overlap` = share overlapping |
| Acceptance above VAH / below VAL | The last `accept_bars` closes are all beyond the previous VAH/VAL |
| Rejection | The bar probes beyond the previous VAH/VAL and closes back inside the value area |
| POC rejection | The bar tests the previous POC and closes away from it in the opposite direction |
| Failed auction high/low | A break of the previous session extreme **without** acceptance, followed by a close back inside. Stamped on the event bar. |
| `auction_state` | `imbalance_up/down` when acceptance above the previous VAH / below the previous VAL; `balance` when the close is inside the previous VA and `va_overlap` ≥ 0.5; `transition` otherwise; `unknown` before a previous VA exists |

## Order flow (`orderflow/features.py`, `footprint.py`)

* **Buy/sell volume**: **observed**. From kline taker-buy base volume (buy = taker buy, sell = volume − taker buy)
  or from aggTrades, where `m = true` means the buyer was the maker, so the aggressor sold (it hits the bid).
* **Delta** = buy − sell. **delta_pct** = delta / volume. **CVD** = cumulative delta, reset each session.
* **CVD divergence** (derived): swing highs and lows are confirmed `right` bars later (pivot), and the signal is
  stamped on the confirmation bar. Bearish: a higher swing high with a lower CVD than the previous swing high.
  Bullish: mirrored.
* **Exhaustion** (derived heuristic): a new `exh_lookback` extreme on fading aggression (delta_pct below its 3-bar
  mean in the move's direction, rel_volume < 1) with the close in the opposite half of the bar.
* **Footprint** (observed, from aggTrades): bid × ask volume per price bucket per bar.
  * **Diagonal imbalance**: buy when ask[p] ≥ 3 × bid[p − 1 bucket]; sell when bid[p] ≥ 3 × ask[p + 1 bucket].
  * **Stacked imbalance**: ≥ 3 consecutive imbalanced levels on one side.
  * **Volume cluster**: a level with ≥ 2.5 × the bar's mean level volume.
  * **Large trades**: quantity ≥ the 99.5th percentile of recent trade sizes. This needs ≥ 200 trades of history;
    otherwise none are flagged, rather than using an arbitrary size.
* **Order book** (observed, only while synchronised): best bid/ask, imbalance `(bid − ask)/(bid + ask)` over the top
  10 levels, depth within 0.2% of mid, depth change between bars, and **liquidity zones**: resting levels ≥ 4 × the
  median level size among the top 100 per side. Resting liquidity can be pulled or spoofed, so zones are context,
  not signals.

## Absorption (`orderflow/absorption.py`)

Absorption means heavy aggression on one side fails to move price because passive liquidity absorbs it.
Bullish: aggressive **selling** is absorbed by bids. Bearish: aggressive **buying** is absorbed by offers.

Components, each normalised to [0, 1]:

| Component | Weight | Bull definition (bear mirrored) |
|---|---|---|
| volume | 0.25 | Percentile rank of bar volume over the previous `rank_lookback` bars |
| aggression | 0.25 | `clip(−delta_pct / 0.35, 0, 1)` |
| resistance | 0.25 | `(1 − clip(max(0, open−close)/(0.5·ATR), 0, 1)) · (0.5 + 0.5·CLV)`, with CLV = (close−low)/(high−low) |
| relative_volume | 0.15 | `clip((rel_volume − 1)/(3 − 1), 0, 1)` |
| book | 0.10 | `clip(0.5 + 0.5·book_imbalance, 0, 1)` if bid depth did not shrink. **Only with recorded book data**; otherwise excluded and the weights renormalised (`book_confirmed = false`). |

`score = Σ wᵢcᵢ / Σ wᵢ` over the available components. Two gates encode the definition: zero aggression gives a
score of 0, and if resistance < 0.5 the score is multiplied by `resistance / 0.5`, because price moved with the
aggression, so nothing was absorbed.

* **Candidate**: score ≥ threshold. **Confirmed**: on the next bar (`confirm_bars`), a bull signal needs a close above
  the candidate's close without trading below its low (bear mirrored). Confirmation is stamped on the confirming
  bar, so it never repaints.
* **Strength**: weak ≥ 0.65, moderate ≥ 0.75, strong ≥ 0.85. Each signal lists every component's value, its
  weight and whether the book component was available.
* **Threshold validation**: the default 0.65 is **not calibrated**. `calibrate_threshold` (Strategy Lab →
  Calibrate) runs a forward-return study on **training** data. For each threshold in 0.50–0.90 it reports the event
  count, mean sign-adjusted forward return and hit rate. It picks the lowest threshold with ≥ 30 events, a
  positive mean and a hit rate > 50%, or reports that **no threshold is supported by the data**. Check the chosen
  value on validation data before you use it.
* Backtests have no historical order book, so the book component is excluded and the report says so.

## Market regime (`regime.py`)

| Metric | Definition |
|---|---|
| `atr_rank` | Percentile of ATR/close over the previous 200 bars |
| `er` | Kaufman efficiency ratio over 20 bars |
| `vwap_slope` | (VWAPₜ − VWAPₜ₋₁₀) / ATRₜ |
| `range_ratio` | Range of the last 20 bars / range of the 20 before them |
| `vol_expansion` | Mean volume of the last 10 bars / mean of the previous 40 |

Priority (the first match is the primary regime; all matches are reported):

1. **volatile**: atr_rank ≥ 0.85, so risk is halved.
2. **trending**: er ≥ 0.35, |vwap_slope| ≥ 0.5 in the direction of the price change, and value migrating that way or
   the auction is imbalanced that way.
3. **expanding_auction**: range_ratio ≥ 1.3 and vol_expansion ≥ 1.2.
4. **contracting_auction**: range_ratio ≤ 0.7.
5. **low_volatility**: atr_rank ≤ 0.15.
6. **balanced**: er ≤ 0.25 and the auction is in balance, or the VA migration is inside or overlapping.
7. **unclear**: none of the above. **No strategy trades.**

These thresholds are documented defaults, not optimised values, and they are configurable on the Settings page.
