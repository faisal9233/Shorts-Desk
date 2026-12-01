function Get-DeskAccount {
  try {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $name = [string]$identity.Name
    if ($name) { return $name }
  } catch {}
  return [string]$env:USERNAME
}

function Get-DeskSid {
  try { return [string][Security.Principal.WindowsIdentity]::GetCurrent().User.Value } catch { return "" }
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

function Get-PowershellPath {
  if ($env:SystemRoot) {
    $candidate = Join-Path $env:SystemRoot "System32\WindowsPowerShell\v1.0\powershell.exe"
    if (Test-Path -LiteralPath $candidate) { return $candidate }
  }
  $cmd = Get-Command powershell.exe -ErrorAction SilentlyContinue
  if ($cmd) { return $cmd.Source }
  return $null
}

function Invoke-Schtasks([string[]]$ArgumentList) {
  $exe = Get-SchtasksPath
  $shown = if ($exe) { $exe } else { "schtasks.exe" }
  $command = "$shown $($ArgumentList -join ' ')"
  if (-not $exe) {
    return @{ Code = 2; Command = $command; Text = "ERROR: The system cannot find the file specified." }
  }
  $previous = $ErrorActionPreference
  $ErrorActionPreference = "Continue"
  $PSNativeCommandUseErrorActionPreference = $false
  $code = 1
  $text = ""
  try {
    $output = & $exe @ArgumentList 2>&1
    if ($null -ne $LASTEXITCODE) { $code = [int]$LASTEXITCODE }
    $text = (@($output) | ForEach-Object { "$_" }) -join "`n"
  } catch {
    $text = $_.Exception.Message
    $code = 1
  } finally {
    $ErrorActionPreference = $previous
  }
  return @{ Code = $code; Command = $command; Text = $text }
}

function Get-WindowsErrorCode($Result) {
  if ($Result.Text -match "cannot find the file specified") { return 2 }
  if ($Result.Text -match "0x8007([0-9A-Fa-f]{4})") { return [Convert]::ToInt32($Matches[1], 16) }
  $code = [int]$Result.Code
  if ($code -band 0xFFFF0000) { return ($code -band 0xFFFF) }
  return $code
}

function Write-TaskFailure($Result) {
  Write-Host "Command: $($Result.Command)"
  Write-Host "Windows error code: $(Get-WindowsErrorCode $Result)"
  if ($Result.Text -and $Result.Text.Trim()) { Write-Host $Result.Text.Trim() }
}

function Test-DeskTaskRegistered([string]$Name) {
  $rooted = Invoke-Schtasks @("/Query", "/TN", "\$Name", "/FO", "LIST")
  if ($rooted.Code -eq 0) { return $true }
  $plain = Invoke-Schtasks @("/Query", "/TN", $Name, "/FO", "LIST")
  if ($plain.Code -eq 0) { return $true }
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

function Test-NodeBinary([string]$Path) {
  if (-not $Path -or $Path -match "\\WindowsApps\\") { return $false }
  if (-not (Test-Path -LiteralPath $Path)) { return $false }
  try {
    $item = Get-Item -LiteralPath $Path -Force
    if ($item.PSIsContainer -or $item.Length -lt 1024) { return $false }
  } catch {
    return $false
  }
  return $true
}

function Resolve-NodeExecutable([string]$Preferred) {
  $candidates = New-Object System.Collections.Generic.List[string]
  if ($Preferred) { $candidates.Add($Preferred) }
  if ($env:ProgramFiles) { $candidates.Add((Join-Path $env:ProgramFiles "nodejs\node.exe")) }
  $command = Get-Command node -ErrorAction SilentlyContinue
  if ($command -and $command.Source) { $candidates.Add($command.Source) }
  $where = Get-Command where.exe -ErrorAction SilentlyContinue
  if ($where) {
    $previous = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try {
      foreach ($found in @(& where.exe node 2>$null)) {
        if ($found) { $candidates.Add([string]$found) }
      }
    } catch {} finally { $ErrorActionPreference = $previous }
  }
  foreach ($candidate in $candidates) {
    if (Test-NodeBinary $candidate) { return $candidate }
  }
  return $null
}

function New-WorkerLaunchScript([string]$Root, [string]$NodePath) {
  $quote = { param([string]$Value) $Value -replace "'", "''" }
  $rootQ = & $quote $Root
  $nodeQ = & $quote $NodePath
  $runnerQ = & $quote (Join-Path $Root "scripts\run-worker.mjs")
  $entryQ = & $quote (Join-Path $Root "src\worker-supervisor.ts")
  $logQ = & $quote (Join-Path $Root "data\worker.log")
  $dirQ = & $quote (Join-Path $Root "data")
  return @"
`$ErrorActionPreference = 'Continue'
`$PSNativeCommandUseErrorActionPreference = `$false
New-Item -ItemType Directory -Force -Path '$dirQ' | Out-Null
function Write-WorkerLog([string]`$Line) { Add-Content -LiteralPath '$logQ' -Value ((Get-Date -Format o) + ' ' + `$Line) }
Set-Location -LiteralPath '$rootQ'
`$env:SHORTS_DESK_ROOT = '$rootQ'
if (-not (Test-Path -LiteralPath '$nodeQ')) { Write-WorkerLog 'Node.js was not found at the installed path.'; exit 2 }
if (-not (Test-Path -LiteralPath '$entryQ')) { Write-WorkerLog 'Missing source file src/worker-supervisor.ts'; exit 2 }
if (-not (Test-Path -LiteralPath '$runnerQ')) { Write-WorkerLog 'Missing source file scripts/run-worker.mjs'; exit 2 }
Write-WorkerLog 'Worker supervisor starting.'
& '$nodeQ' '$runnerQ' *>> '$logQ'
`$code = `$LASTEXITCODE
if (`$null -eq `$code) { `$code = 1 }
Write-WorkerLog ('Worker process stopped with code ' + `$code + '.')
exit `$code
"@
}

function New-WorkerTaskArguments([string]$Root, [string]$NodePath) {
  $script = New-WorkerLaunchScript $Root $NodePath
  $encoded = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($script))
  return "-NoProfile -NonInteractive -ExecutionPolicy Bypass -EncodedCommand $encoded"
}

function New-DeskTaskXml([string]$Powershell, [string]$Arguments, [string]$Root) {
  $escape = {
    param([string]$Value)
    return ($Value -replace '&', '&amp;' -replace '<', '&lt;' -replace '>', '&gt;' -replace '"', '&quot;')
  }
  return @"
<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo><Description>Shorts Desk laptop worker.</Description></RegistrationInfo>
  <Principals><Principal id="Author"><LogonType>InteractiveToken</LogonType><RunLevel>LeastPrivilege</RunLevel></Principal></Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <AllowStartOnDemand>true</AllowStartOnDemand>
    <StartWhenAvailable>true</StartWhenAvailable>
    <Enabled>true</Enabled>
    <Hidden>false</Hidden>
    <ExecutionTimeLimit>PT0S</ExecutionTimeLimit>
    <RestartOnFailure><Count>3</Count><Interval>PT1M</Interval></RestartOnFailure>
  </Settings>
  <Triggers><LogonTrigger><Enabled>true</Enabled><Delay>PT30S</Delay></LogonTrigger></Triggers>
  <Actions Context="Author"><Exec>
    <Command>$(& $escape $Powershell)</Command>
    <Arguments>$(& $escape $Arguments)</Arguments>
    <WorkingDirectory>$(& $escape $Root)</WorkingDirectory>
  </Exec></Actions>
</Task>
"@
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
  $def.Settings.ExecutionTimeLimit = "PT0S"
  $def.Principal.LogonType = 3
  $def.Principal.RunLevel = 0
  if ($UserId) { $def.Principal.UserId = $UserId }
  $LogonTrigger = 9
  $trigger = $def.Triggers.Create($LogonTrigger)
  $trigger.Enabled = $true
  $trigger.Delay = "PT30S"
  if ($UserId) { $trigger.UserId = $UserId }
  $action = $def.Actions.Create(0)
  $action.Path = $Powershell
  $action.Arguments = $Arguments
  $action.WorkingDirectory = $Root
  $folder.RegisterTaskDefinition($Name, $def, 6, $null, $null, 3) | Out-Null
}

function Register-DeskTask([string]$Root, [string]$NodePath) {
  $name = "ShortsDeskWorker"
  $powershell = Get-PowershellPath
  if (-not $powershell) {
    Write-TaskFailure @{ Command = "powershell.exe"; Code = 2; Text = "ERROR: The system cannot find the file specified." }
    return $false
  }
  $node = Resolve-NodeExecutable $NodePath
  if (-not $node) {
    Write-TaskFailure @{ Command = $(if ($NodePath) { $NodePath } else { "node.exe" }); Code = 2; Text = "ERROR: The system cannot find the file specified." }
    return $false
  }
  foreach ($relative in @("src\worker-supervisor.ts", "src\worker.ts", "src\lib\shorts\worker-supervisor.ts", "src\lib\shorts\self-update.ts", "src\lib\shorts\worker-activity.ts", "src\lib\shorts\worker-lock.ts", "src\lib\shorts\worker-loop.ts", "scripts\run-worker.mjs", "node_modules\tsx\dist\cli.mjs")) {
    $required = Join-Path $Root $relative
    if (-not (Test-Path -LiteralPath $required)) {
      Write-TaskFailure @{ Command = $required; Code = 2; Text = "ERROR: The system cannot find the file specified." }
      return $false
    }
  }
  $arguments = New-WorkerTaskArguments $Root $node
  if ($arguments -notmatch " -EncodedCommand \S+$") {
    Write-TaskFailure @{ Command = "powershell.exe -EncodedCommand"; Code = 1; Text = "The worker launch command could not be prepared." }
    return $false
  }
  $account = Get-DeskAccount
  $failures = @()
  foreach ($userId in @("", $account)) {
    if ($userId -match "@|MicrosoftAccount|AzureAD") { continue }
    $previous = $ErrorActionPreference
    $ErrorActionPreference = "Stop"
    $updated = $false
    try {
      Register-DeskTaskCom $name $powershell $arguments $Root $userId
      $updated = $true
    } catch {
      $hr = $_.Exception.HResult
      $failures += @{ Command = "Schedule.Service.RegisterTaskDefinition $name"; Code = $hr; Text = $_.Exception.Message }
    } finally {
      $ErrorActionPreference = $previous
    }
    if ($updated -and (Test-DeskTaskRegistered $name)) { return $true }
  }
  $xmlPath = Join-Path ([IO.Path]::GetTempPath()) "shorts-desk-task.xml"
  $xml = New-DeskTaskXml $powershell $arguments $Root
  $utf16 = New-Object System.Text.UnicodeEncoding $false, $true
  [IO.File]::WriteAllText($xmlPath, $xml, $utf16)
  $result = Invoke-Schtasks @("/Create", "/F", "/TN", $name, "/XML", $xmlPath)
  if ($result.Code -eq 0 -and (Test-DeskTaskRegistered $name)) { return $true }
  $failures += $result
  if (Get-Command New-ScheduledTaskAction -ErrorAction SilentlyContinue) {
    try {
      $action = New-ScheduledTaskAction -Execute $powershell -Argument $arguments -WorkingDirectory $Root
      $trigger = New-ScheduledTaskTrigger -AtLogOn -User $account
      $trigger.Delay = New-TimeSpan -Seconds 30
      $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1) -ExecutionTimeLimit ([TimeSpan]::Zero)
      $principal = New-ScheduledTaskPrincipal -UserId $account -LogonType Interactive -RunLevel Limited
      Register-ScheduledTask -TaskName $name -TaskPath "\" -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force | Out-Null
      if (Test-DeskTaskRegistered $name) { return $true }
    } catch {
      $failures += @{ Command = "Register-ScheduledTask $name -AtLogOn"; Code = $_.Exception.HResult; Text = $_.Exception.Message }
    }
  }
  foreach ($failure in $failures) { Write-TaskFailure $failure }
  return $false
}

function Start-DeskTask([string]$Name) {
  $ran = Invoke-Schtasks @("/Run", "/TN", "\$Name")
  if ($ran.Code -eq 0) { return }
  $plain = Invoke-Schtasks @("/Run", "/TN", $Name)
  if ($plain.Code -eq 0) { return }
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

function Test-DeskTaskRunning([string]$Name) {
  $result = Invoke-Schtasks @("/Query", "/TN", "\$Name", "/FO", "LIST")
  if ($result.Code -ne 0) { $result = Invoke-Schtasks @("/Query", "/TN", $Name, "/FO", "LIST") }
  return $result.Text -match "Status:\s+Running"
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
  if (Test-DeskTaskRunning "ShortsDeskWorker") { return $true }
  $running = Test-WorkerProcess
  if ($null -eq $running) { return $true }
  return $running
}

function Write-WorkerStartFailure([string]$Root) {
  $log = Join-Path $Root "data\worker.log"
  $code = $null
  if (Test-Path -LiteralPath $log) {
    foreach ($line in @(Get-Content -LiteralPath $log -Tail 20 -ErrorAction SilentlyContinue)) {
      if ($line -match "WORKER_TOKEN|DESK_URL=|TOKEN_SECRET|DASHBOARD_TOKEN") { continue }
      if ($line -match "Worker process stopped with code (\d+)") { $code = [int]$Matches[1] }
      Write-Host $line
    }
  }
  $result = Invoke-Schtasks @("/Query", "/TN", "\ShortsDeskWorker", "/V", "/FO", "LIST")
  $last = $null
  if ($result.Text -match "Last Result:\s+(\S+)") { $last = $Matches[1] }
  if ($null -ne $code) {
    Write-Host "Command: powershell.exe -EncodedCommand <worker launch>"
    Write-Host "Windows error code: $code"
    return
  }
  if ($last -and $last -ne "267009") {
    Write-Host "Command: schtasks.exe /Run /TN \ShortsDeskWorker"
    Write-Host "Windows error code: $last"
    return
  }
  Write-Host "The worker log has no startup line. The task action exited before Node started."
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
