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

if ($Uninstall) {
  Stop-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
  Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue
  Write-Host "Removed the Shorts Desk logon task. The worker token was not printed."
  exit 0
}

if ($Restart) {
  $existing = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
  if (-not $existing) {
    Write-Host "The logon task is not registered. Run .\scripts\install-worker-startup.ps1 once."
    exit 1
  }
  Stop-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
  Start-Sleep -Seconds 2
  Start-ScheduledTask -TaskName $taskName
  Write-Host "The background worker was restarted. The token was not printed."
  exit 0
}

if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
  Write-Host "Install Node.js 22 or newer from https://nodejs.org, then open a new PowerShell window."
  exit 1
}
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
  Write-Host "Install Git for Windows from https://git-scm.com, then run this script again."
  exit 1
}
if (-not (Test-Path -LiteralPath "node_modules\tsx\dist\cli.mjs")) {
  npm install
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
if (-not (Test-Path -LiteralPath ".env")) {
  Write-Host "The worker is not connected yet. Run .\scripts\connect-worker.ps1 first. It asks for the token in that window and does not print it."
  exit 1
}

$saved = Test-WorkerEnv
if (-not $saved.DeskOk) {
  Write-Host "DESK_URL in .env must be the https dashboard address, with no token in the address."
  exit 1
}
if (-not $saved.TokenOk) {
  Write-Host "WORKER_TOKEN in .env is missing or shorter than 16 characters. Run .\scripts\update-worker-token.ps1. Nothing was printed."
  exit 1
}

$previous = $ErrorActionPreference
$ErrorActionPreference = "Continue"
& npx tsx scripts/confirm-update-source.ts
$updateCode = $LASTEXITCODE
$ErrorActionPreference = $previous
if ($updateCode -ne 0) { exit $updateCode }
Stop-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2

$node = (Get-Command node).Source
$launcher = Join-Path $PSScriptRoot "worker-service.ps1"
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$launcher`" -NodePath `"$node`"" -WorkingDirectory $root
$trigger = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$trigger.Delay = New-TimeSpan -Seconds 30
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1) -ExecutionTimeLimit ([TimeSpan]::Zero)
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Description "Shorts Desk laptop worker. Uploads stay off until the channel is connected and auto-publishing is armed on the dashboard." -Force | Out-Null
Start-ScheduledTask -TaskName $taskName
Write-Host "The worker is registered to start when you sign in to Windows."
Write-Host "It checks GitHub main after the check passes and updates this Shorts Desk folder. .env and saved videos stay in place."
Write-Host "This is the last setup command for code updates. Later updates do not need git pull or PowerShell."
Write-Host "You can close the dashboard. The worker keeps running while the laptop is signed in and online."
Write-Host "Restart Windows once to confirm the worker comes back by itself. This script cannot do that restart."
Write-Host "Uploads stay off until the channel is connected and you type ARM UPLOADS on Monitor."
