$ErrorActionPreference = "Stop"
Set-Location (Resolve-Path (Join-Path $PSScriptRoot ".."))

if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
  Write-Host "Install Node.js 22 or newer from https://nodejs.org, then open a new PowerShell window."
  exit 1
}

if (-not (Test-Path "node_modules")) {
  npm install
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

npx tsx scripts/connect-worker.ts
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "Starting the local worker. It does not upload to YouTube. Press Ctrl+C to stop."
npm run worker
exit $LASTEXITCODE
