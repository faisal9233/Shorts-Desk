param(
  [string]$NodePath = ""
)

$ErrorActionPreference = "Stop"
$PSNativeCommandUseErrorActionPreference = $false
$root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $root
$logDir = Join-Path $root "data"
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$log = Join-Path $logDir "worker.log"
if ((Test-Path -LiteralPath $log) -and (Get-Item -LiteralPath $log).Length -gt 1MB) {
  Move-Item -Force -LiteralPath $log -Destination "$log.1"
}

function Write-WorkerLog([string]$Line) {
  Add-Content -LiteralPath $log -Value "$(Get-Date -Format o) $Line"
}

$node = $NodePath
if (-not $node) {
  $command = Get-Command node -ErrorAction SilentlyContinue
  if ($command) { $node = $command.Source }
}
if (-not $node -or -not (Test-Path -LiteralPath $node)) {
  Write-WorkerLog "Node.js was not found for this sign-in. Install Node.js 22, then run the startup script again."
  exit 1
}
$tsx = Join-Path $root "node_modules\tsx\dist\cli.mjs"
if (-not (Test-Path -LiteralPath $tsx)) {
  Write-WorkerLog "The worker program is not installed. Run npm install in the Shorts Desk folder, then run the startup script again."
  exit 1
}

Write-WorkerLog "Worker supervisor starting."
& $node $tsx (Join-Path $root "src\worker-supervisor.ts") *>> $log
$code = $LASTEXITCODE
if ($null -eq $code) { $code = 0 }
Write-WorkerLog "Worker process stopped with code $code."
exit $code
