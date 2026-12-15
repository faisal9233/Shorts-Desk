#!/usr/bin/env sh
# Start BINANCE AMT ORDERFLOW PRO (DEMO ONLY). First run installs everything.
cd "$(dirname "$0")" || exit 1
PY=python3
command -v "$PY" >/dev/null 2>&1 || PY=python
exec "$PY" run.py "$@"
