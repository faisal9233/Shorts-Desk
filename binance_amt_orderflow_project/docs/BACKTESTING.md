# Backtesting

The backtester (`backend/bamt/backtest/engine.py`) is event-driven over closed bars and uses **the same feature
pipeline, strategies, combiner and risk engine as the live bot**.

## Data sources (no fabricated data)

| Source | How | Notes |
|---|---|---|
| Binance demo REST | Backtesting page → Download (`/fapi/v1/klines`, `/fapi/v1/fundingRate`) | Demo market data |
| Public archive | `data.binance.vision` monthly/daily kline zips | Free, no key. Live-market history, useful for long samples. Verified against the published `.CHECKSUM` file. |
| CSV import | Binance kline CSV layout | Without a taker-buy column, order-flow features are NaN and the strategies that need them do not trade. |

Every report includes `data_provenance` (bars, range, flow source) and states that **no historical order book**
exists, so the absorption book component is excluded and renormalised.

## Realism rules

* **No look-ahead.** The decision at bar *i* sees bars ≤ *i*. Tests run the full pipeline on truncated data
  and require identical features.
* **Entry** at the **open of bar i+1** plus adverse slippage (default 2 bps), paying the taker fee (default 5 bps).
  If that open has already gapped beyond the stop, the trade is skipped and logged in `skipped_signals`.
* **Sizing** from the slippage-adjusted expected entry, so the risk budget holds after slippage.
* **Stops and targets** behave like exchange-side STOP_MARKET / TAKE_PROFIT_MARKET orders, checked on each later bar's
  high/low. If the bar opens beyond a level, it fills at the open (gap). **If both the stop and the target are inside
  one bar, the stop fills first**, the conservative choice, because bars can't tell which came first.
* **Exits** pay the taker fee and slippage. Time-stops and invalidation exits are decided at a close and filled at
  the next open.
* **Funding** at each 8-hour funding timestamp while a position is open: `qty × price × rate` (longs pay positive
  rates). The rates are historical when downloaded, otherwise a configured constant or none. The report says which.
* **Risk limits** match live trading: daily loss, drawdown halt, consecutive losses, trades per day, cooldown,
  leverage cap and one position per symbol.
* **Multi-symbol**: equity is split equally into independent per-symbol accounts. The report states this.

## Splits

The timeline is split chronologically into **train 60% / validation 20% / out-of-sample 20%** (configurable).
Metrics are reported for each split and overall. Tune on train, check on validation, and look at out-of-sample
**once**. If you keep re-tuning until out-of-sample looks good, it stops being out-of-sample.

## Metrics

Net profit (absolute and %), gross profit, gross loss, total trades, win rate, profit factor, average win/loss
ratio, expectancy (per trade and in R), average R multiple, average planned R:R, max drawdown (absolute and %),
Sharpe and Sortino (daily returns, annualised with √365; not computed with < 10 daily returns), max consecutive
wins and losses, average trade duration, total fees, total funding and trading days. Each strategy also gets its own comparison row
(see STRATEGIES.md).

## Statistical honesty

* Below **30 trades**, `statistically_meaningful = false` and the report carries a warning. The UI shows it
  prominently.
* No result in this repository is presented as evidence of profitability. The test suite runs on synthetic
  random-walk data only to check the mechanics (fills, fees, funding, ordering). Strategies are **expected** to
  lose money on random data, and they do.
* Past performance on demo or archive data doesn't predict future results. Fees, slippage, liquidity and funding
  differ in live markets.

## Exports

`/api/backtests/{id}/trades.csv` and `/api/backtests/{id}/report.json` (buttons on the Backtesting page).
