# Demo trading setup guide

The bot has two modes:

| Mode | What it does |
|---|---|
| `signals_only` (default) | Forward test. It runs live data and strategies and records every decision with its explanation. **No orders are sent.** |
| `demo_orders` | Sends orders to your Binance **Demo Trading** account. This needs explicit enabling. |

There is no live mode. `DEMO_ONLY` is a code constant, not a setting.

## Recommended path

1. **Connect** a demo key ([API_CONNECTION.md](API_CONNECTION.md)).
2. **Backtest** on the Backtesting page. Download demo or archive data, run strategies, and read the train,
   validation and **out-of-sample** results and the warnings. Fewer than 30 trades means the result proves nothing.
3. **Calibrate** absorption in the Strategy Laboratory if you use the absorption strategy. The default threshold
   is not calibrated.
4. **Forward test** with `signals_only` for a meaningful period and compare it with the backtest.
5. Only then **enable demo orders**:
   1. **Settings → Demo trading**: type the phrase `ENABLE DEMO TRADING` and confirm. This is recorded in the audit log.
   2. **Automated Bot**: set the mode to `demo_orders`, then pick symbols, the interval and strategies.
   3. On Binance Demo Trading, set the account to **one-way position mode**. Hedge mode is refused.
   4. Click **Preflight**. Every check must pass.
   5. Click **Start**.

## Preflight checks

`demo_only_environment`, `credentials_present`, `demo_connection_and_api_permissions`, `account_can_trade`,
`account_has_balance`, `one_way_position_mode`, `risk_settings_valid`, `bot_configuration`, `strategies_selected`,
`position_limits`, `emergency_stop_clear`, `market_data_connection` (on start it needs ≥ 100 closed bars) and, in
`demo_orders` mode, `demo_trading_explicitly_enabled` plus a check that each symbol is TRADING.

## What the bot does for each trade (demo_orders)

1. The decision is made on a **closed** bar, using the same causal pipeline as the backtester.
2. The independent risk engine checks every limit and sizes the position. Sizes round **down** to the lot step.
3. It sets leverage (the risk-engine maximum, never raised automatically).
4. It sends a MARKET entry with a deterministic `clientOrderId`. A duplicate intent is suppressed by a UNIQUE
   constraint in the database.
5. It **verifies the fill** with an order query and uses the executed quantity. Partial fills are handled.
6. It places an **exchange-side** `STOP_MARKET` (closePosition) stop. **If the stop cannot be placed, the position
   is flattened immediately.** Then it places a `TAKE_PROFIT_MARKET`.
7. Every monitor cycle reconciles with the exchange. It closes local trades whose position is gone (from
   `userTrades`), cancels orphan protective orders, and re-arms missing stops.
8. Time stops (max hold) and invalidation exits use reduce-only MARKET orders.

## Controls

* **Pause** stops new entries. Open positions keep their exchange-side protection and are still monitored.
* **Stop** stops the bot. Open positions keep their exchange-side stop and take-profit orders.
* **Emergency stop** blocks all entries, cancels all orders and flattens every position on the configured symbols
  (`flatten_on_emergency`, default true). The bot stays locked until you click **Clear emergency**.
* The risk engine also halts entries by itself on daily loss, drawdown, consecutive losses or API failures.
  **Reset halt** on the Risk page clears that.

## First-run verification checklist (do this once)

The demo connection has only been tested against a simulated exchange (see KNOWN_LIMITATIONS.md). On your first
run against the real demo API, verify:

- [ ] The connection page shows "Verified against Binance DEMO" and your demo balance.
- [ ] Live Market shows candles. The bot page shows the market data connected and the order book synced.
- [ ] Footprint shows the source "live aggTrade stream" after the bot has run for a few minutes.
- [ ] With the **smallest** risk settings, run one `demo_orders` trade and check on the Binance Demo Trading UI that
      the entry filled, **the stop-loss order exists on the exchange**, and the take-profit exists.
- [ ] Click **Emergency stop** while that position is open and confirm on Binance that it closed and all orders were cancelled.
- [ ] Check System Logs: no errors, and no credentials in any log line.

If any step fails, stay in `signals_only` and check System Logs. The most likely spot is the protective-order
endpoint (algo orders vs classic conditional orders).
