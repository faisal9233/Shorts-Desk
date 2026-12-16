# BINANCE AMT ORDERFLOW PRO

**DEMO TRADING ONLY.** This is a research and demo-execution platform for Binance USDⓈ-M Futures. It combines
Auction Market Theory (AMT), order flow and absorption analysis with explainable strategies, a realistic
backtester, an independent risk engine and an automated bot. The bot trades only against the
**Binance Demo Trading** environment.

* No real-money execution. Production Binance endpoints and live keys are rejected.
* No withdrawal or transfer functionality exists in the code.
* No fabricated market data and no performance claims. Every number comes from the demo API, the public
  Binance data archive or a CSV you import, and backtests warn when a sample is too small to mean anything.

> **Status (honest):** the whole system is tested against an in-process fake exchange (150 automated tests
> plus a browser end-to-end check of all 16 pages). The Binance demo hosts could not be reached from the
> environment it was built in, so **the first connection to the real demo API has not been exercised yet**.
> See [docs/KNOWN_LIMITATIONS.md](docs/KNOWN_LIMITATIONS.md) and run the checklist in
> [docs/DEMO_SETUP.md](docs/DEMO_SETUP.md) before you enable demo orders.

## Quick start

Requires Python 3.11+ and Node.js 20+.

```bash
cd binance_amt_orderflow_project
./start.sh          # Windows: start.bat
```

The first run creates `.venv`, installs the backend, installs and builds the dashboard, then starts:

* Dashboard: http://127.0.0.1:3000
* Backend API: http://127.0.0.1:8000 (local only)

Other commands: `python run.py --test` runs the test suite, `--dev` starts the dashboard with hot reload,
`--setup` only installs, and `--reinstall` forces a reinstall.

Then:

1. Create a **demo** API key ([docs/API_CONNECTION.md](docs/API_CONNECTION.md)) and paste it on **Binance Connection**.
2. Look around **Live Market**, **AMT Analysis**, **Order Flow**, **Footprint** and **Market Profile**.
3. Download data and run backtests on **Backtesting**. Study signals in the **Strategy Laboratory**.
4. Start the bot in `signals_only` mode (forward test, no orders).
5. Only after reviewing the results, enable demo orders: **Settings**, type `ENABLE DEMO TRADING`, set the
   bot mode to `demo_orders`, run the preflight, then start.

## Documentation

| Document | Contents |
|---|---|
| [docs/INSTALL.md](docs/INSTALL.md) | Installation, manual start, configuration, troubleshooting |
| [.env.example](.env.example) | Every optional setting |
| [docs/API_CONNECTION.md](docs/API_CONNECTION.md) | Creating demo API keys, how credentials are protected, disconnecting |
| [docs/DEMO_SETUP.md](docs/DEMO_SETUP.md) | Demo trading setup and first-run verification checklist |
| [docs/DEPLOY_RENDER.md](docs/DEPLOY_RENDER.md) | Hosting on Render (Docker, login, free-plan limits, region) |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Components, data flow, safety design, bot lifecycle, database |
| [docs/AMT_CALCULATIONS.md](docs/AMT_CALCULATIONS.md) | Exact AMT, order flow, absorption and regime calculations |
| [docs/STRATEGIES.md](docs/STRATEGIES.md) | Strategies A–H and the combination engine (generated from code) |
| [docs/BACKTESTING.md](docs/BACKTESTING.md) | Backtest realism rules, metrics and data sources |
| [docs/RISK.md](docs/RISK.md) | Risk engine limits and checks |
| [docs/TESTING_REPORT.md](docs/TESTING_REPORT.md) | What was tested, how, and the results |
| [docs/KNOWN_LIMITATIONS.md](docs/KNOWN_LIMITATIONS.md) | What is unverified, approximated or missing |

## Layout

```
binance_amt_orderflow_project/
  run.py, start.sh, start.bat   one-command launcher
  Dockerfile                    container for hosting (Render service `bamt-orderflow-demo` in ../render.yaml)
  backend/                      Python 3.11+ FastAPI service (package `bamt`) and tests
  frontend/                     Next.js dashboard (16 pages)
  docs/                         documentation
  data/                         created at runtime: SQLite DB and logs (git-ignored)
```
