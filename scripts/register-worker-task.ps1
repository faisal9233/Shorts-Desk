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

function Get-SchtasksPath {
  if ($env:SystemRoot) {
    $candidate = Join-Path $env:SystemRoot "System32\schtasks.exe"
    if (Test-Path -LiteralPath $candidate) { return $candidate }
  }
  $cmd = Get-Command schtasks.exe -ErrorAction SilentlyContinue
  if ($cmd) { return $cmd.Source }
  return $null
}

function Invoke-Schtasks([string[]]$ArgumentList) {
  $exe = Get-SchtasksPath
  if (-not $exe) { return 1 }
  $previous = $ErrorActionPreference
  $ErrorActionPreference = "Continue"
  $PSNativeCommandUseErrorActionPreference = $false
  try {
    & $exe @ArgumentList > $null
    if ($null -eq $LASTEXITCODE) { return 1 }
    return $LASTEXITCODE
  } catch {
    return 1
  } finally {
    $ErrorActionPreference = $previous
  }
}

function Test-DeskTaskRegistered([string]$Name) {
  if ((Invoke-Schtasks @("/Query", "/TN", "\$Name", "/FO", "LIST")) -eq 0) { return $true }
  if (-not (Get-Command New-Object -ErrorAction SilentlyContinue)) { return $false }
  $previous = $ErrorActionPreference
  $ErrorActionPreference = "Continue"
  try {
    $service = New-Object -ComObject Schedule.Service
    $service.Connect()
    $task = $service.GetFolder("\").GetTask($Name)
    return [bool]$task
  } catch {
    return $false
  } finally {
    $ErrorActionPreference = $previous
  }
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
  $launcher = Join-Path $Root "scripts\worker-service.ps1"
  if (-not (Test-Path -LiteralPath $launcher)) { return $false }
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
    Invoke-Schtasks @("/Delete", "/TN", "\$name", "/F") | Out-Null
    Invoke-Schtasks @("/Create", "/F", "/TN", "\$name", "/XML", $xmlPath) | Out-Null
    if (-not (Test-DeskTaskRegistered $name)) {
      Invoke-Schtasks @("/Create", "/F", "/TN", "\$name", "/SC", "ONLOGON", "/RL", "LIMITED", "/DELAY", "0000:30", "/TR", "`"$powershell`" $arguments") | Out-Null
    }
    if (-not (Test-DeskTaskRegistered $name)) {
      try { Register-DeskTaskCom $name $powershell $arguments $Root $userId } catch {}
    }
    if (-not (Test-DeskTaskRegistered $name) -and (Get-Command New-ScheduledTaskAction -ErrorAction SilentlyContinue)) {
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
  if ((Invoke-Schtasks @("/Run", "/TN", "\$Name")) -eq 0) { return }
  $previous = $ErrorActionPreference
  $ErrorActionPreference = "Continue"
  try {
    $service = New-Object -ComObject Schedule.Service
    $service.Connect()
    $service.GetFolder("\").GetTask($Name).Run(0) | Out-Null
  } catch {
  } finally {
    $ErrorActionPreference = $previous
  }
}

function Test-WorkerProcess {
  if (-not (Get-Command Get-CimInstance -ErrorAction SilentlyContinue)) { return $null }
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
