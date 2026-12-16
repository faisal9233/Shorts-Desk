# Architecture

```
 Browser (Next.js dashboard, 16 pages)          only symbol/interval in localStorage; never credentials
        │  /api/*  (Next rewrite → 127.0.0.1:8000)
        ▼
 FastAPI app  (bamt.api.app)  ─────────────── AppContext (bamt.services): wiring, caches, logging
        │
        ├── ConnectionManager (bot.connection) ── CredentialCipher (AES-256-GCM, key outside DB)
        │        └── BinanceDemoClient (binance.rest)  ── HTTPS ──►  demo-fapi.binance.com
        │
        ├── BotEngine (bot.engine) ── state machine, preflight, execution, reconciliation
        │        ├── MarketDataService (marketdata.live) ── WSS ──►  demo-fstream.binance.com
        │        │        klines + aggTrades (footprint) + depth@100ms (synchronised OrderBook)
        │        ├── build_features (pipeline)  ◄── same causal pipeline as the backtester
        │        ├── strategies A–H + combiner
        │        └── RiskManager (risk) ── independent veto + sizing, persisted state
        │
        ├── Backtester (backtest.engine) ── data from demo REST / data.binance.vision / CSV
        └── Database (db, SQLite WAL) ── audit log, orders, trades, signals, settings, candles …
```

## Packages (`backend/bamt`)

| Module | Responsibility |
|---|---|
| `config` | `DEMO_ONLY` constant, demo host allow-list, URL guards, `Settings` from env |
| `security.crypto`, `security.redaction` | Authenticated encryption of credentials, key file handling, secret masking in logs |
| `db` | SQLite schema, integrity check and recovery, idempotent order intents, redacted log and audit writes |
| `binance.rest` | Signed REST client, time sync, retries, rate-limit tracking, order reconciliation, symbol filters |
| `binance.ws` | Combined-stream WebSocket client with ping, exponential-backoff reconnect and an `on_reconnect` hook |
| `binance.orderbook` | Local order book synchronised by the official diff-depth procedure |
| `binance.archive` | Downloader for the public `data.binance.vision` kline archive |
| `marketdata.bars` | Kline parsing, aggTrade footprint bars, resampling, ATR, price buckets |
| `marketdata.live` | Live per-symbol state: bars, footprints, book, staleness, bar-close callbacks |
| `amt.sessions` / `amt.profile` / `amt.engine` | Sessions and time zones, volume and TPO profiles, per-bar AMT features |
| `orderflow.features` / `footprint` / `absorption` | Delta, CVD, divergence, exhaustion, imbalances, absorption scoring |
| `regime` | Per-bar regime classification with a risk multiplier |
| `pipeline` | `build_features`: AMT → order flow → absorption → regime, the single source of features |
| `strategies.*` | Strategy base class, explainable decisions, the 8 strategies, combiner |
| `risk` | RiskConfig with hard caps, sizing, entry checks, halts, emergency stop |
| `backtest.*` | Data acquisition, event-driven backtester, metrics, splits, comparison |
| `bot.connection` / `bot.engine` | Credential lifecycle, the bot state machine and order execution |
| `api.app` | HTTP API (≈50 routes) and the error-to-status mapping |

## Safety design

* **Demo-only by construction.** `DEMO_ONLY = True` is a module constant. The environment can't turn it off: a
  `DEMO_ONLY=false` value makes startup fail. Every REST and WS URL passes `assert_demo_url`, which accepts only
  `https://demo-fapi.binance.com` and `wss://demo-fstream.binance.com` (exact host, no userinfo, TLS only).
  The client is checked again at construction. There is no code path for withdrawals, transfers or `sapi`, and a
  test greps the client for them.
* **Live keys don't work.** A key is stored only after a signed demo call succeeds, and live keys don't
  authenticate on the demo host.
* **Two separate gates** before any demo order: (1) the user types `ENABLE DEMO TRADING` in Settings, which is
  audited; (2) the bot mode is `demo_orders`. Preflight re-checks both.
* **The risk engine is independent.** Strategies propose and the risk engine approves and sizes. Hard caps
  can't be configured away (risk per trade ≤ 2%, leverage ≤ 10x, ≤ 5 positions). The stop-loss is mandatory.
  The size multiplier is clamped to ≤ 1. Pyramiding into an open position is refused, so there is no
  averaging down and no martingale.
* **Exchange-side protection.** Every entry gets a `STOP_MARKET` with `closePosition=true` on the exchange.
  If the stop can't be placed, the bot flattens the position at once. Protection survives a bot or
  backend crash.
* **Idempotency.** `clientOrderId = "bamt-" + sha256(intent)[:26]`, deterministic for a symbol, bar,
  strategy and role. The database's UNIQUE constraint suppresses duplicate intents. A POST with an
  unknown outcome is resolved by querying that ID; it is never blindly re-sent. An order whose status
  stays unknown triggers an emergency stop.

## Bot lifecycle

```
STOPPED ──start(preflight ok, ≥100 bars)──► RUNNING ⇄ PAUSED
   ▲                                          │
   └────────────────stop──────────────────────┘
any ──emergency_stop──► EMERGENCY_STOPPED ──clear-emergency──► STOPPED
```

* **On bar close** (from the market data service): build features → evaluate strategies → combiner → risk
  check → record an explained signal → execute (in `demo_orders` mode).
* **Monitor loop** (every `monitor_interval_s`): staleness and API health, reconciliation with the exchange
  (positions, open orders, algo orders, user trades), time-stop and invalidation exits, and risk state
  persistence.
* **WebSocket reconnect** → resynchronise the order book and backfill missed bars over REST before trading
  continues.

## Order book synchronisation

This follows Binance's documented procedure for USDⓈ-M diff depth:

1. Open the `depth@100ms` stream and buffer the events.
2. GET `/fapi/v1/depth?limit=1000` to get `lastUpdateId`.
3. Drop buffered events with `u < lastUpdateId`.
4. The first applied event must satisfy `U ≤ lastUpdateId ≤ u`.
5. Every later event must have `pu ==` the previous event's `u`. Otherwise the book is marked unsynced and rebuilt from step 2.

Order book metrics are only used while `synced` is true.

## Database (SQLite, WAL)

Tables: `meta`, `credentials` (masked key plus two ciphertexts), `connection_events`, `settings`, `strategy_configs`,
`signals` (every decision with its full explanation), `orders` (`client_order_id` UNIQUE, intent → exchange
status), `trades`, `position_snapshots`, `risk_events`, `backtests`, `performance_snapshots`, `logs`, `audit_log`,
`candles`, `funding_rates`.

At startup `PRAGMA integrity_check` runs. A corrupt file is renamed `*.corrupt-<timestamp>`, a fresh database is
created and the dashboard shows a warning. Log and audit text passes through the redactor before it is written.

## Frontend

Next.js App Router (client components) with lightweight-charts v5. Pages: Overview, Binance Connection, Live
Market, AMT Analysis, Order Flow, Footprint, Market Profile, Strategy Laboratory, Backtesting, Automated Bot, Open
Positions, Trade History, Performance, Risk Management, Settings, System Logs. A permanent **DEMO TRADING**
badge is in the top bar. Security headers are set in `next.config.ts`. The frontend never sees a secret.
