param(
  [switch]$Uninstall,
  [switch]$Restart
)

$ErrorActionPreference = "Stop"
$PSNativeCommandUseErrorActionPreference = $false
try { [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12 } catch {}
$root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $root
$taskName = "ShortsDeskWorker"

function Read-DotEnvValue([string]$Path, [string]$Name) {
  foreach ($raw in Get-Content -LiteralPath $Path) {
    $line = $raw.Trim()
    if ($line -eq "" -or $line.StartsWith("#")) { continue }
    $eq = $line.IndexOf("=")
    if ($eq -lt 1) { continue }
    if ($line.Substring(0, $eq).Trim() -ne $Name) { continue }
    $value = $line.Substring($eq + 1).Trim()
    if ($value.Length -ge 2 -and (($value.StartsWith('"') -and $value.EndsWith('"')) -or ($value.StartsWith("'") -and $value.EndsWith("'")))) {
      $value = $value.Substring(1, $value.Length - 2)
    }
    return $value
  }
  return ""
}

function Test-WorkerEnv {
  $desk = Read-DotEnvValue ".env" "DESK_URL"
  $token = Read-DotEnvValue ".env" "WORKER_TOKEN"
  $deskOk = $desk -match '^https://[^/\s@?#]+/?$'
  $tokenOk = $token.Length -ge 16
  $desk = $null
  $token = $null
  return @{ DeskOk = $deskOk; TokenOk = $tokenOk }
}

$taskLib = Join-Path $PSScriptRoot "register-worker-task.ps1"
if (Test-Path -LiteralPath $taskLib) { . $taskLib }

if ($MyInvocation.InvocationName -ne '.') {

if ($Uninstall) {
  if (Test-DeskTaskRegistered $taskName) {
    Invoke-Schtasks @("/End", "/TN", "\$taskName") | Out-Null
    Invoke-Schtasks @("/Delete", "/TN", "\$taskName", "/F") | Out-Null
  }
  Write-Host "Removed the Shorts Desk logon task. The worker token was not printed."
  exit 0
}

if ($Restart) {
  if (-not (Test-DeskTaskRegistered $taskName)) {
    Write-Host "The startup task ShortsDeskWorker is not registered."
    exit 1
  }
  Invoke-Schtasks @("/End", "/TN", "\$taskName") | Out-Null
  Start-Sleep -Seconds 2
  Start-DeskTask $taskName
  Write-Host "The background worker was restarted. The token was not printed."
  exit 0
}

if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
  Write-Host "Node.js 22 was not found, so the startup task was not registered."
  exit 1
}
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
  Write-Host "Git was not found, so the startup task was not registered."
  exit 1
}
if (-not (Test-Path -LiteralPath "node_modules\tsx\dist\cli.mjs")) {
  npm install
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
if (-not (Test-Path -LiteralPath ".env")) {
  Write-Host "The worker connection file is missing, so the startup task was not registered."
  exit 1
}

$saved = Test-WorkerEnv
if (-not $saved.DeskOk) {
  Write-Host "DESK_URL in .env must be the https dashboard address, with no token in the address."
  exit 1
}
if (-not $saved.TokenOk) {
  Write-Host "WORKER_TOKEN in .env is missing or shorter than 16 characters. Nothing was printed."
  exit 1
}

$node = (Get-Command node -ErrorAction SilentlyContinue).Source
$updater = Join-Path $root "scripts\confirm-update-source.ts"
$tsx = Join-Path $root "node_modules\tsx\dist\cli.mjs"
if ($node -and (Test-Path -LiteralPath $updater) -and (Test-Path -LiteralPath $tsx)) {
  $previous = $ErrorActionPreference
  $ErrorActionPreference = "Continue"
  $PSNativeCommandUseErrorActionPreference = $false
  try { & $node $tsx $updater | Out-Null } catch {}
  $ErrorActionPreference = $previous
}
Invoke-Schtasks @("/End", "/TN", "\$taskName") | Out-Null

$node = (Get-Command node).Source
$since = Get-Date
if (-not (Register-DeskTask $root $node)) {
  Write-Host "The startup task ShortsDeskWorker was not registered. Settings and videos were left unchanged."
  exit 1
}
if (-not (Test-DeskTaskRegistered $taskName)) {
  Write-Host "The startup task ShortsDeskWorker was not found after registration. Settings and videos were left unchanged."
  exit 1
}
Start-DeskTask $taskName
if (-not (Wait-DeskWorker $root $since)) {
  Write-Host "The startup task is registered, but the worker did not stay running."
  exit 1
}
Write-Host "The startup task ShortsDeskWorker is registered."
Write-Host "The worker process has started. The dashboard should show it as Running within two minutes."
Write-Host ".env and saved videos were left in place."
exit 0

}
