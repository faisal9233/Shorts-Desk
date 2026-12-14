param(
  [Parameter(Mandatory = $true)][string]$Dashboard
)

# task-library

$ErrorActionPreference = "Stop"
$PSNativeCommandUseErrorActionPreference = $false
try { [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12 } catch {}
$RepoUrl = "https://github.com/faisal9233/Shorts-Desk.git"
$RepoName = "faisal9233/Shorts-Desk"

if ($Dashboard -match "NexaPilot") {
  Write-Host "NexaPilot was not changed."
  exit 1
}
$dashboardUrl = $null
try { $dashboardUrl = [Uri]$Dashboard } catch {
  Write-Host "The dashboard address is not a URL."
  exit 1
}
$localDashboard = $dashboardUrl.Host -eq "localhost" -or $dashboardUrl.Host -eq "127.0.0.1"
if ($dashboardUrl.UserInfo -or $dashboardUrl.Query -or ($dashboardUrl.Scheme -ne "https" -and -not ($localDashboard -and $dashboardUrl.Scheme -eq "http"))) {
  Write-Host "The dashboard address must be the https Shorts Desk site."
  exit 1
}

function Refresh-Path {
  $machine = [Environment]::GetEnvironmentVariable("Path", "Machine")
  $user = [Environment]::GetEnvironmentVariable("Path", "User")
  $system = ""
  if ($env:SystemRoot) { $system = Join-Path $env:SystemRoot "System32" }
  $env:Path = (@($system, $machine, $user, $env:Path) | Where-Object { $_ }) -join ";"
}

function Ensure-Command([string]$Name, [string]$WingetId, [switch]$Required) {
  if (Get-Command $Name -ErrorAction SilentlyContinue) { return $true }
  $winget = Get-Command winget -ErrorAction SilentlyContinue
  if (-not $winget) {
    if ($Required) {
      Write-Host "$Name is not installed, and winget is not available."
      exit 1
    }
    Write-Host "$Name was not installed. Rendering can be set up later."
    return $false
  }
  Write-Host "Installing $Name. Windows may ask you to allow it."
  & winget install --id $WingetId -e --accept-package-agreements --accept-source-agreements
  Refresh-Path
  if (Get-Command $Name -ErrorAction SilentlyContinue) { return $true }
  if ($Required) {
    Write-Host "$Name is still not available. Sign out and back in, then open the installer file again."
    exit 1
  }
  Write-Host "$Name was not installed. The worker setup will continue."
  return $false
}

function Test-DeskRemote([string]$Url) {
  if (-not $Url -or $Url -match "NexaPilot" -or $Url -match "://[^/\s]*@") { return $false }
  $clean = $Url.Trim() -replace "\.git$", "" -replace "/$", ""
  return $clean -eq "https://github.com/faisal9233/Shorts-Desk" -or $clean -eq "git@github.com:faisal9233/Shorts-Desk" -or $clean -eq "ssh://git@github.com/faisal9233/Shorts-Desk"
}

function Test-DeskRepo([string]$Dir) {
  if ($Dir -match "NexaPilot" -or -not (Test-Path -LiteralPath (Join-Path $Dir ".git"))) { return $false }
  $url = & git -C $Dir remote get-url origin 2>$null
  if (-not $url) { $url = & git -C $Dir remote get-url github 2>$null }
  return Test-DeskRemote $url
}

function Find-DeskRepo {
  $skip = "^(AppData|Application Data|node_modules|\.git|NexaPilot-AI|Windows|Program Files|Program Files \(x86\))$"
  $queue = New-Object System.Collections.Generic.Queue[object]
  $queue.Enqueue(@{ Path = $env:USERPROFILE; Depth = 0 })
  $found = @()
  while ($queue.Count -gt 0 -and $found.Count -lt 5) {
    $item = $queue.Dequeue()
    if ($item.Depth -gt 3) { continue }
    $candidate = Join-Path $item.Path "Shorts-Desk"
    if ((Test-Path -LiteralPath $candidate) -and (Test-DeskRepo $candidate)) { $found += $candidate }
    if ($item.Depth -eq 3) { continue }
    Get-ChildItem -LiteralPath $item.Path -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -notmatch $skip } | ForEach-Object {
      $queue.Enqueue(@{ Path = $_.FullName; Depth = $item.Depth + 1 })
    }
  }
  $withEnv = @($found | Where-Object { Test-Path -LiteralPath (Join-Path $_ ".env") })
  if ($withEnv.Count -gt 0) { return $withEnv[0] }
  if ($found.Count -gt 0) { return $found[0] }
  return $null
}

function Invoke-PublicGit {
  $previous = $ErrorActionPreference
  $ErrorActionPreference = "Continue"
  $PSNativeCommandUseErrorActionPreference = $false
  $env:GIT_TERMINAL_PROMPT = "0"
  $env:GCM_INTERACTIVE = "Never"
  $script:GitExit = 1
  try {
    $output = & git -c credential.helper= @args 2>&1
    if ($null -ne $LASTEXITCODE) { $script:GitExit = $LASTEXITCODE }
    $lines = New-Object System.Collections.Generic.List[string]
    foreach ($line in @($output)) {
      if ($line -is [System.Management.Automation.ErrorRecord]) { continue }
      $text = [string]$line
      if ($text) { $lines.Add($text) }
    }
    return $lines.ToArray()
  } catch {
    $script:GitExit = 1
    return @()
  } finally {
    $ErrorActionPreference = $previous
  }
}

function Test-Node22 {
  if (-not (Get-Command node -ErrorAction SilentlyContinue)) { return $false }
  $previous = $ErrorActionPreference
  $ErrorActionPreference = "Continue"
  $PSNativeCommandUseErrorActionPreference = $false
  try {
    $raw = & node -p "process.versions.node" 2>$null
  } catch {
    $raw = ""
  } finally {
    $ErrorActionPreference = $previous
  }
  return $raw -match "^(\d+)\." -and [int]$Matches[1] -ge 22
}

function Get-CheckState([string]$Sha) {
  try {
    $headers = @{
      Accept = "application/vnd.github+json"
      "User-Agent" = "shorts-desk"
      "X-GitHub-Api-Version" = "2022-11-28"
    }
    $body = Invoke-RestMethod -Headers $headers -Uri "https://api.github.com/repos/$RepoName/commits/$Sha/check-runs?per_page=20"
    $runs = @($body.check_runs | Where-Object { $_.name -eq "check" } | Sort-Object started_at -Descending)
    if ($runs.Count -eq 0) { return "missing" }
    if ($runs[0].status -ne "completed") { return "pending" }
    if ($runs[0].conclusion -eq "success") { return "success" }
    return "failure"
  } catch {
    return "unavailable"
  }
}

function Save-EnvIfMissing([string]$Root, [string]$Desk) {
  $path = Join-Path $Root ".env"
  if (Test-Path -LiteralPath $path) {
    Write-Host "The existing .env file was left unchanged."
    return
  }
  Write-Host "Paste the Render value named WORKER_TOKEN. Asterisks hide it. Do not paste it into chat."
  $secure = Read-Host -AsSecureString "WORKER_TOKEN"
  $bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
  try {
    $secret = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr)
  } finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
    $secure.Dispose()
  }
  if (-not $secret -or $secret.Trim().Length -lt 16) {
    $secret = $null
    Write-Host "WORKER_TOKEN was missing or too short. Nothing was saved."
    exit 1
  }
  $content = "DESK_URL=$($Desk.TrimEnd('/'))`r`nWORKER_TOKEN=$($secret.Trim())`r`nWORKER_LABEL=windows-laptop`r`nWORKER_LOOP=1`r`n"
  $secret = $null
  $utf8 = New-Object System.Text.UTF8Encoding $false
  [IO.File]::WriteAllText($path, $content, $utf8)
  Write-Host "Saved .env on this computer. The token was not printed."
}

function Stop-DeskWorker([string]$Root) {
  if (Get-Command Invoke-Schtasks -ErrorAction SilentlyContinue) {
    Invoke-Schtasks @("/End", "/TN", "\ShortsDeskWorker") | Out-Null
  }
  $lockPath = Join-Path $Root "data\worker.lock"
  if (-not (Test-Path -LiteralPath $lockPath)) { return }
  $ownerId = (Get-Content -LiteralPath $lockPath -ErrorAction SilentlyContinue | Select-Object -First 1)
  if (-not $ownerId) { return }
  if (-not (Get-Command Get-CimInstance -ErrorAction SilentlyContinue)) { return }
  $proc = $null
  try { $proc = Get-CimInstance Win32_Process -Filter "ProcessId=$ownerId" -ErrorAction SilentlyContinue } catch { return }
  if (-not $proc) { return }
  $line = [string]$proc.CommandLine
  if ($line -match "worker-supervisor|\\src\\worker\.ts") {
    Stop-Process -Id ([int]$ownerId) -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 1
  }
}

function Get-RepoPath([string]$Root, [string]$Name) {
  $path = $Root
  foreach ($part in ($Name -split "/")) { $path = Join-Path $path $part }
  return $path
}

function Restore-RequiredSource([string]$Root) {
  $public = ""
  try { $public = [string](Invoke-PublicGit -C $Root rev-parse --verify "shorts-desk-public/main") } catch { $public = "" }
  $ref = ""
  if ($script:GitExit -eq 0 -and $public.Trim()) { $ref = $public.Trim() }
  if (-not $ref) {
    try { $ref = [string](Invoke-PublicGit -C $Root rev-parse HEAD) } catch { $ref = "" }
    $ref = $ref.Trim()
  }
  if (-not $ref) { $ref = "HEAD" }
  $names = @(Invoke-PublicGit -C $Root ls-tree -r --name-only $ref)
  if ($script:GitExit -ne 0) {
    Write-Host "The approved Shorts Desk source list could not be read. Settings and videos were left unchanged."
    exit 1
  }
  $missing = @()
  foreach ($name in $names) {
    $rel = ([string]$name).Trim()
    if (-not $rel) { continue }
    if ($rel -match '(^|/)\.env($|[.])' -or $rel -match '^data/' -or $rel -match '\.(mp4|wav)$') { continue }
    if (Test-Path -LiteralPath (Get-RepoPath $Root $rel)) { continue }
    $missing += $rel
  }
  for ($i = 0; $i -lt $missing.Count; $i += 40) {
    $last = [Math]::Min($i + 39, $missing.Count - 1)
    $batch = @($missing[$i..$last])
    Invoke-PublicGit -C $Root checkout $ref -- @batch | Out-Null
  }
  foreach ($rel in @(
    "src/worker-supervisor.ts",
    "src/worker.ts",
    "src/lib/shorts/worker-supervisor.ts",
    "src/lib/shorts/self-update.ts",
    "src/lib/shorts/worker-activity.ts",
    "src/lib/shorts/worker-lock.ts",
    "src/lib/shorts/env-file.ts",
    "src/lib/shorts/worker-loop.ts",
    "scripts/run-worker.mjs"
  )) {
    if (-not (Test-Path -LiteralPath (Get-RepoPath $Root $rel))) {
      Write-Host "Missing source file $rel. Settings and videos were left unchanged."
      exit 1
    }
  }
  if ($missing.Count -gt 0) {
    Write-Host "Restored missing Shorts Desk source files. Settings and videos were left unchanged."
  }
}

function Update-ApprovedRepo([string]$Root) {
  $env:GIT_TERMINAL_PROMPT = "0"
  $env:GCM_INTERACTIVE = "Never"
  Invoke-PublicGit -C $Root fetch $RepoUrl "+main:refs/remotes/shorts-desk-public/main" | Out-Null
  if ($script:GitExit -ne 0) {
    Write-Host "The public Shorts Desk repository could not be downloaded. The current files were left in place."
    return
  }
  $history = @(Invoke-PublicGit -C $Root rev-list shorts-desk-public/main -n 20)
  $green = $null
  foreach ($sha in $history) {
    if ((Get-CheckState $sha.Trim()) -eq "success") { $green = $sha.Trim(); break }
  }
  if (-not $green) {
    Write-Host "No Shorts Desk commit on main has passed the GitHub check yet. The current files were left in place."
    return
  }
  $status = @(Invoke-PublicGit -C $Root status --porcelain)
  $tracked = @($status | Where-Object { $_ -and -not $_.StartsWith("??") })
  if ($tracked.Count -gt 0 -and @($tracked | Where-Object { $_ -ne " M package-lock.json" }).Count -eq 0) {
    # npm rewrote the lock file; that is not an owner's edit.
    Invoke-PublicGit -C $Root checkout -- package-lock.json | Out-Null
    $status = @(Invoke-PublicGit -C $Root status --porcelain)
    $tracked = @($status | Where-Object { $_ -and -not $_.StartsWith("??") })
  }
  if ($tracked.Count -gt 0) {
    Write-Host "Local edits were left in place. Settings and videos were not replaced."
    return
  }
  Invoke-PublicGit -C $Root branch -f worker-last-good HEAD | Out-Null
  $head = (Invoke-PublicGit -C $Root rev-parse HEAD).Trim()
  if ($head -eq $green) {
    Write-Host "Shorts Desk is already on the approved update."
    return
  }
  Invoke-PublicGit -C $Root checkout main | Out-Null
  Invoke-PublicGit -C $Root merge-base --is-ancestor HEAD $green | Out-Null
  if ($script:GitExit -eq 0) {
    Invoke-PublicGit -C $Root merge --ff-only $green | Out-Null
    if ($script:GitExit -ne 0) {
      Write-Host "The approved update was not a straight fast-forward. The current files were left in place."
      return
    }
    Write-Host "Updated to the approved Shorts Desk version."
    return
  }
  $origin = (Invoke-PublicGit -C $Root rev-parse shorts-desk-public/main).Trim()
  if ($head -eq $origin) {
    Invoke-PublicGit -C $Root reset --hard $green
    Write-Host "Moved back to the latest Shorts Desk version that passed the GitHub check."
    return
  }
  Write-Host "The local history was left unchanged."
}

if ($MyInvocation.InvocationName -ne '.') {

Write-Host "Shorts Desk installer 9"
Ensure-Command "git" "Git.Git" -Required
Ensure-Command "node" "OpenJS.NodeJS.22" -Required
if (-not (Test-Node22)) {
  $winget = Get-Command winget -ErrorAction SilentlyContinue
  if ($winget) {
    Write-Host "Installing Node.js 22. Windows may ask you to allow it."
    $previous = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    & winget install --id OpenJS.NodeJS.22 -e --accept-package-agreements --accept-source-agreements
    $ErrorActionPreference = $previous
    Refresh-Path
  }
  if (-not (Test-Node22)) {
    Write-Host "Node.js 22 is required. Settings and videos were not changed."
    exit 1
  }
}
Ensure-Command "ffmpeg" "Gyan.FFmpeg"
Ensure-Command "espeak-ng" "eSpeak-NG.eSpeak-NG"
Ensure-Command "python" "Python.Python.3.12"

$root = Find-DeskRepo
if (-not $root) {
  $root = Join-Path $env:USERPROFILE "Shorts-Desk"
  if (Test-Path -LiteralPath $root) {
    Write-Host "The Shorts-Desk folder is already there and it is not this repository. It was not changed."
    exit 1
  }
  Write-Host "Downloading the public Shorts Desk repository. No GitHub login is required."
  $env:GIT_TERMINAL_PROMPT = "0"
  $env:GCM_INTERACTIVE = "Never"
  Invoke-PublicGit clone --branch main $RepoUrl $root | Out-Null
  if ($script:GitExit -ne 0 -or -not (Test-DeskRepo $root)) {
    Write-Host "Shorts Desk was not downloaded."
    exit 1
  }
}

if ($root -match "NexaPilot" -or -not (Test-DeskRepo $root)) {
  Write-Host "This installer only changes Shorts Desk. Nothing else was changed."
  exit 1
}

Set-Location $root
Stop-DeskWorker $root
Save-EnvIfMissing $root $dashboardUrl.AbsoluteUri.TrimEnd("/")
Update-ApprovedRepo $root
Restore-RequiredSource $root
$previous = $ErrorActionPreference
$ErrorActionPreference = "Continue"
$PSNativeCommandUseErrorActionPreference = $false
if (Test-Path -LiteralPath (Join-Path $root "package-lock.json")) {
  & npm ci --include=dev
} else {
  & npm install
}
$npmExit = $LASTEXITCODE
$ErrorActionPreference = $previous
if ($npmExit -ne 0) { exit $npmExit }
if (-not (Get-Command Register-DeskTask -ErrorAction SilentlyContinue)) {
  $taskLib = Join-Path $root "scripts\register-worker-task.ps1"
  if (Test-Path -LiteralPath $taskLib) { . $taskLib }
}
if (-not (Get-Command Register-DeskTask -ErrorAction SilentlyContinue)) {
  Write-Host "The startup task could not be prepared. Settings and videos were left unchanged."
  exit 1
}
$node = (Get-Command node -ErrorAction SilentlyContinue).Source
$since = Get-Date
if (-not $node -or -not (Register-DeskTask $root $node)) {
  Write-Host "The startup task ShortsDeskWorker was not registered. Settings and videos were left unchanged."
  exit 1
}
if (-not (Test-DeskTaskRegistered "ShortsDeskWorker")) {
  Write-Host "The startup task ShortsDeskWorker was not found after registration. Settings and videos were left unchanged."
  exit 1
}
Start-DeskTask "ShortsDeskWorker"
if (-not (Wait-DeskWorker $root $since)) {
  Write-WorkerStartFailure $root
  Write-Host "The startup task is registered, but the worker did not stay running."
  exit 1
}
Write-Host "The startup task is registered and the worker is running."
Write-Host "Open Shorts Desk. The laptop worker should show Running within two minutes."
Write-Host "Press Enter to close."
Read-Host | Out-Null

}
