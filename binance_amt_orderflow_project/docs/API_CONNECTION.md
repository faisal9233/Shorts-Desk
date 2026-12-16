# Binance API connection guide (DEMO only)

This application talks **only** to the Binance USDⓈ-M Futures demo environment:

| Purpose | Host |
|---|---|
| REST | `https://demo-fapi.binance.com` |
| WebSocket market and user streams | `wss://demo-fstream.binance.com` |
| Historical archive (public, optional) | `https://data.binance.vision` |

Any other Binance host, including `fapi.binance.com`, `fstream.binance.com`, `api.binance.com` and testnet hosts,
is rejected by `bamt.config.assert_demo_url` at startup and before every request.

## 1. Create a demo API key

1. Sign in to Binance and switch to **Demo Trading** (Binance's simulated trading environment).
2. In Demo Trading, open **API Management** and create an **HMAC (system-generated)** API key.
   Ed25519/RSA keys are not supported by this build.
3. Permissions: enable reading and futures trading. **Never enable withdrawals or transfers.** This application
   has no code that calls withdrawal, transfer or `sapi` endpoints. Demo funds are simulated either way.
4. Copy the API key and secret. Binance shows the secret only once.

Binance's menus change from time to time. If these steps don't match what you see, follow the current
Binance Demo Trading documentation. The rule stays the same: the key must be created **for Demo Trading**.
Keys from your live account do not authenticate on `demo-fapi.binance.com`, so the app rejects them.

This application will **never** ask for your Binance password or 2FA codes.

## 2. Connect

Open the dashboard and go to **Binance Connection**. Paste the API key and secret, then click **Verify & save**.

What happens:

1. Format check: 16–128 alphanumeric characters each, and key ≠ secret.
2. The backend makes signed demo calls (server time sync, account) **before saving anything**. If Binance rejects
   the key, nothing is stored and you see the Binance error code.
3. On success the key and secret are encrypted with **AES-256-GCM** (each with its own AAD label) and stored in
   the SQLite database. The 256-bit master key is **not** in the database: it lives in
   `~/.binance_amt_orderflow/master.key` (0600) or in `BAMT_MASTER_KEY`.
4. The secret is registered with the log redaction filter, so it is masked if it ever appears in log text.
   API responses only ever contain the **masked** key (for example `AbCd…wXyZ`). The secret is never returned.
5. The browser keeps the values in React state only until you submit, then clears them. Nothing goes into
   `localStorage`, `sessionStorage` or cookies. An automated browser test checks this.

## 3. Verify, disconnect, delete

* **Verify** re-checks the stored key against the demo API.
* **Disconnect & delete** closes the client, deletes the encrypted key and secret from the database,
  runs `VACUUM` so the deleted pages are not left in the file, and writes an audit entry. To also remove the
  master key, delete the key file.

## Endpoints used

All of these are documented Binance USDⓈ-M Futures endpoints. Nothing else is called.

* Public: `/fapi/v1/ping`, `/time`, `/exchangeInfo`, `/klines`, `/aggTrades`, `/depth`, `/premiumIndex`, `/fundingRate`
* Account (signed): `/fapi/v3/account`, `/fapi/v3/balance`, `/fapi/v3/positionRisk` (fall back to `v2` on 404),
  `/fapi/v1/positionSide/dual` (read only; the bot requires one-way mode), `/fapi/v1/leverage`, `/fapi/v1/userTrades`
* Orders (signed): `/fapi/v1/order` (POST/GET/DELETE), `/openOrders`, `/allOrders`, `/allOpenOrders`
* Protective orders: `/fapi/v1/algoOrder` (`algoType=CONDITIONAL`, `STOP_MARKET`/`TAKE_PROFIT_MARKET`,
  `closePosition=true`), `/fapi/v1/openAlgoOrders`, `/fapi/v1/algoOpenOrders`. If the algo endpoint returns 404, the
  client falls back to classic `STOP_MARKET`/`TAKE_PROFIT_MARKET` on `/fapi/v1/order`. See KNOWN_LIMITATIONS.md.
* User data stream: `/fapi/v1/listenKey` (create/keep-alive/close). Implemented in the client; the bot currently tracks orders by REST reconciliation, not by the user stream.
* WebSocket: combined streams `/stream?streams=<sym>@kline_<i>/<sym>@aggTrade/<sym>@depth@100ms`

## Request behaviour

* HMAC-SHA256 signature over the exact query string, `recvWindow` 5000 ms by default, with a server-time offset.
  A `-1021` error triggers a time resync and one retry.
* GET requests retry with backoff on network errors and 5xx. **Order POSTs are never re-sent blindly.** When the
  outcome is unknown, the client looks the order up by its deterministic `clientOrderId`
  (`bamt-<sha256 prefix>`) and only then decides.
* Rate-limit headers (`X-MBX-USED-WEIGHT-1M`) are tracked and shown on the connection page. HTTP 429/418 are
  surfaced as errors and are not retried in a tight loop.
