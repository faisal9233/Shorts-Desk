# Testing report

Date of the last full run: 2026-12-15. Environment: Linux, Python 3.13, Node 22, Next.js 16.5.1.

## Summary

| Check | Result |
|---|---|
| Backend unit and integration tests (`pytest`) | **150 passed**, 0 failed (≈ 20 s) |
| Frontend type check (`tsc --noEmit`) | Pass |
| Frontend production build (`next build`) | Pass. 16 static routes, no warnings. |
| Browser end-to-end (Playwright, Chromium) | All 16 pages render with the DEMO badge and no console or HTTP errors |
| Launcher (`start.sh` → `run.py`) | Starts both servers, health OK, clean shutdown on SIGTERM with no orphan processes. Refuses `DEMO_ONLY=false`. |
| Backend refuses a production URL | `BINANCE_REST_BASE=https://fapi.binance.com` → `DemoOnlyViolation` at startup |
| Docker image (Render deployment) | Builds. Refuses to start without a password (exits in 2 s). With a password: health OK, `/api/*` returns 401 until login, Secure/HttpOnly/SameSite=Strict cookie, HSTS header, 16 pages behind login, logout works, password never in logs. `docker stop` shuts down cleanly. |
| **Real Render deployment** | **Not tested** (no Render access from here). |
| **Real Binance demo API** | **Not tested.** The demo hosts are blocked by the build environment's network policy. See KNOWN_LIMITATIONS.md. |

## How the exchange was tested

`backend/tests/fakes.py` contains `FakeExchange`, an in-process implementation of the USDⓈ-M endpoints the client
uses, mounted through `httpx.MockTransport`. It:

* **Verifies HMAC signatures** with the test secret and rejects unknown keys, bad signatures and stale timestamps
  with Binance's error codes (-2015 / -1102 / -1022 / -1021);
* Fills MARKET orders at the mark price, supports partial fills, keeps positions and open orders, and implements
  algo conditional orders (`/fapi/v1/algoOrder`) plus their trigger;
* Injects failures per endpoint: connection errors, lost responses (applied, then timed out), arbitrary HTTP/Binance
  errors (5xx, 429, rejections such as -2013/-4116/-4120), and a missing algo endpoint.

The fake is built from the documented API. Passing against it proves the logic is internally consistent. It does
**not** prove that the real demo API behaves the same way.

## Coverage by area (150 tests)

| File | Tests | What is covered |
|---|---|---|
| `test_security_config.py` | 21 | Production, testnet, http, look-alike-host and userinfo URLs rejected; `DEMO_ONLY` can't be disabled; AES-GCM round trip and **tamper detection**; key masking; log redaction (logger, DB log, audit); **DB corruption recovery**; idempotent order intents; credential deletion |
| `test_binance_client.py` | 19 | Signature accepted; bad secret and unknown key give auth errors; **-1021 resync and retry**; 429 handling; GET retries; persistent network failure; **lost order response reconciled, not re-sent**; duplicate clientOrderId; algo protective orders and **fallback to classic orders**; client refuses production; **no withdraw/transfer/sapi code**; format validation; step/tick rounding; WS reconnect and production refusal |
| `test_amt.py` | 18 | POC (including the tie rule), hand-computed CBOT value area, ties, edges; candle profile conserves volume and is labelled an estimate; TPO excess and single prints; sessions UTC/Malaysia, partial sessions and **DST**; IB, previous levels, developing POC; **no-lookahead truncation test**; acceptance, rejection and failed auction events |
| `test_orderflow.py` | 16 | Kline delta observed; **missing taker volume is not invented**; aggressor mapping; CVD per session; **divergence confirmed without repaint**; diagonal and stacked imbalances; large-trade history requirement; **order book sync happy path, gap detection, stale snapshot**; book metrics; absorption scores, confirmation, the "moved with aggression is not absorption" case, book renormalisation, unavailable without aggressor data; calibration report |
| `test_strategies_risk.py` | 24 | Every strategy documents its rules; each of A–H fires in a constructed scenario with an explanation; regime blocking; delta confirmation; min R:R; combiner conflict, unclear regime and choice; sizing rounds down; leverage cap; min notional; multipliers only reduce; config validation; **pyramiding, wrong-side stop and emergency stop blocked**; daily loss, consecutive losses, cooldown; drawdown needs a manual reset; stale data and API failures block |
| `test_backtest.py` | 10 | Next-open entry with fee, slippage and TP; **same-bar stop-first**; gap through stop; short and max hold; gap-skip; funding; metrics on known values; **full pipeline no-lookahead**; chronological splits; report shape and small-sample guard |
| `test_bot_api.py` | 27 | Credentials encrypted at rest and masked; **production/invalid keys rejected and not stored**; reload after restart; disconnect deletes; **preflight requires the explicit demo enable**; hedge mode refused; start/pause/resume/stop; signals_only records explained decisions; **entry with exchange-side SL and TP**; **partial fill**; rejected order recorded; **stop placement failure flattens**; reconcile records stop-outs and **re-arms a missing stop**; **emergency stop flattens and blocks**; **unknown order status triggers an emergency**; deterministic clientOrderId; API: health/badge, **credentials never returned**, demo-enable phrase, risk validation, analysis, backtest flow, bot controls, footprint fallback and empty-data errors |
| `test_auth.py` | 12 | Password minimum length; session tokens expire and resist tampering; password or master-key change invalidates sessions; constant-time check; lockout schedule; `BAMT_REQUIRE_AUTH` without a password refuses to start; no login locally by default; master keys generated by a host; every protected route returns 401 without a session; login/logout and cookie flags; audit entries without the password; lockout also blocks the right password; HTTP 451 explained |
| `test_live_marketdata.py` | 3 | Backfill and bar-close callback; depth buffering, snapshot and resync; live footprint from aggTrades |

## Browser end-to-end

The scratch harness ran the real FastAPI app against `FakeExchange` and the production Next build in headless Chromium:

* Entered a key pair through the real Connection form. Afterwards **the secret was not in localStorage,
  sessionStorage, cookies or the page DOM.**
* Visited all 16 pages: each rendered its heading and the permanent **DEMO TRADING** badge, with no console errors
  and no failed `/api` calls.
* Strategy Lab "Explain" returned a structured `WHY NO TRADE?` explanation for the latest bar.

A bug found this way and fixed: `/api/footprint` returned HTTP 500 while the bot was running but the live stream had
not built footprint bars yet. It now falls back to REST aggTrades. Regression tests were added, including one that
checks an empty trade response is a 400 with a clear message, not a 500.

## Synthetic smoke backtest

A run of all 8 strategies on random-walk data checked the pipeline end to end. As expected on data with no edge,
the strategies lost money after costs. **That says nothing about real markets and is not a performance claim.**

## Reproduce

```bash
python run.py --test
cd frontend && npx tsc --noEmit && npm run build
```
