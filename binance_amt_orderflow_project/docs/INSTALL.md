# Installation guide

## Requirements

* Python **3.11 or newer** (developed on 3.13)
* Node.js **20 or newer** with npm (developed on Node 22)
* Outbound HTTPS to `demo-fapi.binance.com`, `demo-fstream.binance.com` (WebSocket) and, optionally,
  `data.binance.vision` (the free public archive, used for long backtests)

No paid services or API keys other than your own Binance **demo** key are needed.

## One-command start

```bash
cd binance_amt_orderflow_project
./start.sh            # macOS / Linux
start.bat             # Windows
```

`run.py` does the following:

1. Creates `.venv` and installs `backend/requirements-dev.txt`. It reinstalls only when the requirements change.
2. Runs `npm ci` and `npm run build` in `frontend/` when needed.
3. Reads the optional `.env`. It refuses to start if `DEMO_ONLY` is anything but true.
4. Starts the backend (`python -m bamt.main`, 127.0.0.1:8000) and waits for `/api/health`.
5. Starts the dashboard (`next start`, port 3000). The dashboard proxies `/api/*` to the backend.
6. On Ctrl+C or SIGTERM it stops both process trees. Exchange-side stop and take-profit orders stay on any open
   demo positions.

Flags: `--setup` (install only), `--reinstall`, `--test` (pytest), `--dev` (Next dev server).

## Manual start

```bash
python3 -m venv .venv
.venv/bin/pip install -r backend/requirements-dev.txt
cd backend && ../.venv/bin/python -m bamt.main          # terminal 1
cd frontend && npm ci && npm run build && npm start     # terminal 2
```

If the backend does not use port 8000, set `BAMT_API_PORT` for the frontend to the same value as `BAMT_PORT`.

## Configuration

Everything is optional. See [`.env.example`](../.env.example). Key points:

* **Data** lives in `./data` by default (`bamt.sqlite3`, logs). Set `BAMT_DATA_DIR` to move it.
* **The master encryption key** lives outside the database: by default a 0600 file at
  `~/.binance_amt_orderflow/master.key`, created on first run. You can also provide it in `BAMT_MASTER_KEY`.
  **Back it up if you want stored credentials to survive a reinstall.** Without the key, the stored key
  pair cannot be decrypted and you simply reconnect.
* **The backend binds 127.0.0.1.** It has no user authentication, by design for a single local user.
  Do not expose it on a network without adding TLS and authentication in front of it.

## Running the tests

```bash
python run.py --test
# or
cd backend && ../.venv/bin/python -m pytest -q
cd frontend && npx tsc --noEmit && npm run build
```

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `DemoOnlyViolation ... is blocked` at startup | `BINANCE_REST_BASE` / `BINANCE_WS_BASE` points at a non-demo host. Remove it. |
| `Binance demo unreachable` (HTTP 503 in the UI) | No network route to `demo-fapi.binance.com` (firewall, proxy, region). |
| `Binance DEMO rejected these credentials` | The key is a live or production key, or it was not created for Demo Trading. See API_CONNECTION.md. |
| `HTTP 451` / "restricted location" | Binance blocks API access from the server's location. Run from a permitted location or another hosting region. |
| `-1021 timestamp` errors | Clock skew. The client syncs with server time and retries once; fix the system clock if it persists. |
| Stored credentials "could not be decrypted" | The master key changed or was deleted. Disconnect and enter the key again. |
| Database "recovered" notice on Overview | The DB failed an integrity check at startup. It was moved aside as `bamt.sqlite3.corrupt-<time>` and a fresh one was created. |
| Port 3000 or 8000 in use | Stop the other process, or set `BAMT_PORT` (backend). The dashboard's port is set in `frontend/package.json`. |
