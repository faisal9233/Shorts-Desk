@echo off
REM Start BINANCE AMT ORDERFLOW PRO (DEMO ONLY). First run installs everything.
cd /d "%~dp0"
where py >nul 2>nul && (py -3 run.py %*) || (python run.py %*)
