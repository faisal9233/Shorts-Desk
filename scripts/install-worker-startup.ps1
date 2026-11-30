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

function Escape-XmlText([string]$Value) {
  return [System.Security.SecurityElement]::Escape($Value)
}

function Get-DeskAccount {
  try {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $name = [string]$identity.Name
    if ($name) { return $name }
    $sid = [string]$identity.User.Value
    if ($sid) { return $sid }
  } catch {}
  return [string]$env:USERNAME
}

function Test-DeskTaskRegistered([string]$Name) {
  $previous = $ErrorActionPreference
  $ErrorActionPreference = "Continue"
  $PSNativeCommandUseErrorActionPreference = $false
  $found = $false
  try {
    & schtasks.exe /Query /TN "\$Name" /FO LIST > $null
    if ($LASTEXITCODE -eq 0) { $found = $true }
  } catch {}
  if (-not $found) {
    try {
      $service = New-Object -ComObject Schedule.Service
      $service.Connect()
      $task = $service.GetFolder("\").GetTask($Name)
      if ($task) { $found = $true }
    } catch {}
  }
  $ErrorActionPreference = $previous
  return $found
}

function Register-DeskTaskCom([string]$Name, [string]$Powershell, [string]$Arguments, [string]$Root, [string]$UserId) {
  $service = New-Object -ComObject Schedule.Service
  $service.Connect()
  $folder = $service.GetFolder("\")
  $def = $service.NewTask(0)
  $def.RegistrationInfo.Description = "Shorts Desk laptop worker."
  $def.Settings.Enabled = $true
  $def.Settings.Hidden = $false
  $def.Settings.AllowDemandStart = $true
  $def.Settings.StartWhenAvailable = $true
  $def.Settings.DisallowStartIfOnBatteries = $false
  $def.Settings.StopIfGoingOnBatteries = $false
  $def.Settings.MultipleInstances = 2
  $def.Settings.RestartCount = 3
  $def.Settings.RestartInterval = "PT1M"
  $def.Principal.UserId = $UserId
  $def.Principal.LogonType = 3
  $def.Principal.RunLevel = 0
  $trigger = $def.Triggers.Create(9)
  $trigger.Enabled = $true
  $trigger.Delay = "PT30S"
  $trigger.UserId = $UserId
  $action = $def.Actions.Create(0)
  $action.Path = $Powershell
  $action.Arguments = $Arguments
  $action.WorkingDirectory = $Root
  $folder.RegisterTaskDefinition($Name, $def, 6, $null, $null, 3) | Out-Null
}

function Register-DeskTask([string]$Root, [string]$NodePath) {
  $name = "ShortsDeskWorker"
  $launcher = Join-Path $PSScriptRoot "worker-service.ps1"
  $powershell = "powershell.exe"
  if ($env:SystemRoot) {
    $candidate = Join-Path $env:SystemRoot "System32\WindowsPowerShell\v1.0\powershell.exe"
    if (Test-Path -LiteralPath $candidate) { $powershell = $candidate }
  }
  $arguments = "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$launcher`" -NodePath `"$NodePath`""
  $userId = Get-DeskAccount
  $xml = @"
<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Description>Shorts Desk laptop worker. Uploads stay off until the channel is connected and auto-publishing is armed on the dashboard.</Description>
  </RegistrationInfo>
  <Triggers>
    <LogonTrigger>
      <Enabled>true</Enabled>
      <UserId>$(Escape-XmlText $userId)</UserId>
      <Delay>PT30S</Delay>
    </LogonTrigger>
  </Triggers>
  <Principals>
    <Principal>
      <UserId>$(Escape-XmlText $userId)</UserId>
      <LogonType>InteractiveToken</LogonType>
      <RunLevel>LeastPrivilege</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <AllowHardTerminate>true</AllowHardTerminate>
    <StartWhenAvailable>true</StartWhenAvailable>
    <AllowDemandStart>true</AllowDemandStart>
    <Enabled>true</Enabled>
    <Hidden>false</Hidden>
    <ExecutionTimeLimit>PT0S</ExecutionTimeLimit>
    <RestartOnFailure>
      <Interval>PT1M</Interval>
      <Count>3</Count>
    </RestartOnFailure>
  </Settings>
  <Actions>
    <Exec>
      <Command>$(Escape-XmlText $powershell)</Command>
      <Arguments>$(Escape-XmlText $arguments)</Arguments>
      <WorkingDirectory>$(Escape-XmlText $Root)</WorkingDirectory>
    </Exec>
  </Actions>
</Task>
"@
  $previous = $ErrorActionPreference
  $ErrorActionPreference = "Continue"
  $PSNativeCommandUseErrorActionPreference = $false
  $xmlPath = Join-Path ([IO.Path]::GetTempPath()) "shorts-desk-task.xml"
  try {
    $utf16 = New-Object System.Text.UnicodeEncoding $false, $true
    [IO.File]::WriteAllText($xmlPath, $xml, $utf16)
    & schtasks.exe /Delete /TN "\$name" /F | Out-Null
    & schtasks.exe /Create /F /TN "\$name" /XML $xmlPath | Out-Null
    if (-not (Test-DeskTaskRegistered $name)) {
      & schtasks.exe /Create /F /TN "\$name" /SC ONLOGON /RL LIMITED /DELAY 0000:30 /TR "`"$powershell`" $arguments" | Out-Null
    }
    if (-not (Test-DeskTaskRegistered $name)) {
      try { Register-DeskTaskCom $name $powershell $arguments $Root $userId } catch {}
    }
    if (-not (Test-DeskTaskRegistered $name)) {
      $action = New-ScheduledTaskAction -Execute $powershell -Argument $arguments -WorkingDirectory $Root
      $trigger = New-ScheduledTaskTrigger -AtLogOn -User $userId
      $trigger.Delay = New-TimeSpan -Seconds 30
      $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1) -ExecutionTimeLimit ([TimeSpan]::Zero)
      $principal = New-ScheduledTaskPrincipal -UserId $userId -LogonType Interactive -RunLevel Limited
      Register-ScheduledTask -TaskName $name -TaskPath "\" -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force | Out-Null
    }
  } catch {
  } finally {
    $ErrorActionPreference = $previous
    if ($xmlPath) { Remove-Item -LiteralPath $xmlPath -ErrorAction SilentlyContinue }
  }
  return Test-DeskTaskRegistered $name
}

function Start-DeskTask([string]$Name) {
  $previous = $ErrorActionPreference
  $ErrorActionPreference = "Continue"
  $PSNativeCommandUseErrorActionPreference = $false
  try {
    & schtasks.exe /Run /TN "\$Name" | Out-Null
    if ($LASTEXITCODE -ne 0) {
      $service = New-Object -ComObject Schedule.Service
      $service.Connect()
      $service.GetFolder("\").GetTask($Name).Run(0) | Out-Null
    }
  } catch {
  } finally {
    $ErrorActionPreference = $previous
  }
}

function Test-WorkerProcess {
  $previous = $ErrorActionPreference
  $ErrorActionPreference = "Continue"
  try {
    $procs = @(Get-CimInstance Win32_Process -Filter "Name = 'node.exe'" -ErrorAction Stop)
    foreach ($proc in $procs) {
      if ([string]$proc.CommandLine -match "worker-supervisor") { return $true }
    }
    return $false
  } catch {
    return $null
  } finally {
    $ErrorActionPreference = $previous
  }
}

function Test-FreshWorkerLog([string]$Path, [datetime]$Since) {
  if (-not (Test-Path -LiteralPath $Path)) { return $false }
  $started = $false
  $stopped = $false
  foreach ($line in @(Get-Content -LiteralPath $Path -Tail 40 -ErrorAction SilentlyContinue)) {
    $parts = $line -split " ", 2
    $stamp = [datetime]::MinValue
    if (-not [datetime]::TryParse($parts[0], [ref]$stamp)) { continue }
    if ($stamp.ToUniversalTime() -lt $Since.ToUniversalTime().AddSeconds(-15)) { continue }
    if ($line -match "Worker supervisor starting") { $started = $true; $stopped = $false }
    if ($line -match "Worker process stopped") { $stopped = $true }
  }
  if (-not $started -or $stopped) { return $false }
  $running = Test-WorkerProcess
  if ($null -eq $running) { return $true }
  return $running
}

function Wait-DeskWorker([string]$Root, [datetime]$Since) {
  $log = Join-Path $Root "data\worker.log"
  $deadline = (Get-Date).AddSeconds(60)
  do {
    if (Test-FreshWorkerLog $log $Since) { return $true }
    Start-Sleep -Seconds 2
  } while ((Get-Date) -lt $deadline)
  return $false
}

if ($MyInvocation.InvocationName -ne '.') {

if ($Uninstall) {
  Stop-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
  Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue
  Write-Host "Removed the Shorts Desk logon task. The worker token was not printed."
  exit 0
}

if ($Restart) {
  $existing = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
  if (-not $existing) {
    Write-Host "The startup task ShortsDeskWorker is not registered."
    exit 1
  }
  Stop-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
  Start-Sleep -Seconds 2
  Start-ScheduledTask -TaskName $taskName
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

$previous = $ErrorActionPreference
$ErrorActionPreference = "Continue"
$PSNativeCommandUseErrorActionPreference = $false
& npx tsx scripts/confirm-update-source.ts | Out-Null
$ErrorActionPreference = $previous
Stop-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue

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
