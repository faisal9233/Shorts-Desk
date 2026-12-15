# Known limitations

Read this before relying on the platform, even on demo.

## Not verified against the real Binance demo API

The build environment's network policy blocked `demo-fapi.binance.com` and `demo-fstream.binance.com`. Everything
was tested against an in-process fake exchange written from the documented API (see TESTING_REPORT.md).
**The first real connection is untested.** Run the checklist in DEMO_SETUP.md, staying in `signals_only` mode and
using the smallest risk settings, before you rely on demo orders. These assumptions are the most likely to need
adjustment:

* **Protective orders.** The client first uses the algo conditional-order endpoint
  (`POST /fapi/v1/algoOrder`, `algoType=CONDITIONAL`, `triggerPrice`, `closePosition=true`, `clientAlgoId`;
  `GET /fapi/v1/openAlgoOrders`; `DELETE /fapi/v1/algoOpenOrders`). If that endpoint returns 404, it falls back to
  classic `STOP_MARKET` / `TAKE_PROFIT_MARKET` on `/fapi/v1/order`. Error `-4120` (algo required) is handled.
  Parameter names and the response fields used to confirm placement should be checked on the first real run.
* **v3 account endpoints** (`/fapi/v3/account`, `/balance`, `/positionRisk`), with a v2 fallback on 404. The v3 account
  response may not include `canTrade`. The preflight then treats it as tradable and relies on the signed request
  succeeding.
* **Demo key permissions can't be listed.** The futures API has no endpoint that reports a key's permissions.
  The preflight proves that signed `USER_DATA` requests work. The ability to trade is only proven by the first order.
* **WebSocket paths.** Combined streams at `wss://demo-fstream.binance.com/stream?streams=...`.
* **Demo market data** may differ from the live market (liquidity, trade frequency, prices). Analytics on demo data
  describe the demo market.

## Data and analytics

* **No historical order book.** Backtests can't use order book features. The absorption book component is
  excluded and its weight renormalised, so absorption is backtested on 90% of its definition.
* **The candle-based volume profile is an estimate** (volume spread evenly across each bar's range). The
  aggTrade-based footprint and profile are observed but only cover the recent window (live stream since the bot
  started, or ≤ 5000 REST aggTrades).
* **TPO profiles need bars no longer than the TPO period**; otherwise they're flagged `reliable: false`.
* **aggTrades merge fills** of one taker order at one price, so "large trades" are large aggregated trades.
* **Absorption, exhaustion, divergence and regime are heuristics** with documented, configurable thresholds. They
  are **not calibrated** on real data in this repository. Use Strategy Lab → Calibrate and the train/validation splits.
* **Bar-level backtesting** can't see the order of events inside a bar. The same-bar stop/target case is resolved
  stop-first (pessimistic), and fills at the next open approximate market-order execution.
* **Liquidation is not simulated.** With the default leverage and stops, a stop should trigger long before
  liquidation, but extreme gaps aren't modelled beyond filling at the open.

## Execution

* **One-way position mode only.** Hedge mode is detected and refused.
* **Order tracking is by REST polling and reconciliation** every monitor cycle (default 5 s), not by the user-data
  WebSocket (the listenKey methods exist in the client but aren't used yet). Fills and stop-outs therefore show up
  in the UI with up to one monitor cycle of delay. Protection itself is exchange-side and doesn't depend on this.
* **Market entries only** (no limit-order entries), so slippage applies.
* **Up to 5 symbols** per bot, one interval per bot.
* Only HMAC keys are supported. Ed25519/RSA are not.

## Platform

* **Single user.** Locally there is no login (the backend binds 127.0.0.1). Hosted deployments must set
  `BAMT_ADMIN_PASSWORD`. That gives one password with signed session cookies and lockout, but no user accounts,
  roles or 2FA for the dashboard itself.
* **Render free plan** (docs/DEPLOY_RENDER.md): the disk is wiped and the bot stops whenever the service sleeps or
  restarts. It isn't suitable for unattended trading.
* **SQLite.** That's fine for one user. Corruption is detected at startup and the file moved aside, but the old data
  isn't migrated automatically.
* **The master key file is required** to decrypt stored credentials. If it is lost, reconnect with your demo key.
* Strategy performance: **unknown.** No strategy here has demonstrated profitability, and none is claimed to.
