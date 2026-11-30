param(
  [Parameter(Mandatory = $true)][string]$Dashboard
)

$ErrorActionPreference = "Stop"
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
  $env:Path = "$machine;$user"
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

function Get-GithubToken {
  $gh = Get-Command gh -ErrorAction SilentlyContinue
  if ($gh) {
    $value = & gh auth token 2>$null
    if ($value -and $value.Trim().Length -gt 10) { return $value.Trim() }
  }
  $filled = "protocol=https`nhost=github.com`n`n" | & git credential fill 2>$null
  foreach ($line in @($filled)) {
    if ($line.StartsWith("password=")) { return $line.Substring("password=".Length).Trim() }
  }
  return ""
}

function Get-CheckState([string]$Sha, [string]$Token) {
  if (-not $Token) { return "unavailable" }
  try {
    $headers = @{
      Authorization = "Bearer $Token"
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
  Stop-ScheduledTask -TaskName "ShortsDeskWorker" -ErrorAction SilentlyContinue
  $lockPath = Join-Path $Root "data\worker.lock"
  if (-not (Test-Path -LiteralPath $lockPath)) { return }
  $ownerId = (Get-Content -LiteralPath $lockPath -ErrorAction SilentlyContinue | Select-Object -First 1)
  if (-not $ownerId) { return }
  $proc = Get-CimInstance Win32_Process -Filter "ProcessId=$ownerId" -ErrorAction SilentlyContinue
  if (-not $proc) { return }
  $line = [string]$proc.CommandLine
  if ($line -match "worker-supervisor|\\src\\worker\.ts") {
    Stop-Process -Id ([int]$ownerId) -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 1
  }
}

function Update-ApprovedRepo([string]$Root) {
  $env:GIT_TERMINAL_PROMPT = "0"
  $env:GCM_INTERACTIVE = "Never"
  & git -C $Root fetch origin main
  if ($LASTEXITCODE -ne 0) {
    Write-Host "GitHub could not be reached. The current files were left in place."
    return
  }
  $token = Get-GithubToken
  $history = @(& git -C $Root rev-list origin/main -n 20)
  $green = $null
  foreach ($sha in $history) {
    if ((Get-CheckState $sha $token) -eq "success") { $green = $sha.Trim(); break }
  }
  $token = $null
  if (-not $green) {
    Write-Host "No Shorts Desk commit on main has passed the GitHub check yet. The current files were left in place."
    return
  }
  $status = @(& git -C $Root status --porcelain)
  $tracked = @($status | Where-Object { $_ -and -not $_.StartsWith("??") })
  if ($tracked.Count -gt 0) {
    Write-Host "Local edits were left in place. Settings and videos were not replaced."
    return
  }
  & git -C $Root branch -f worker-last-good HEAD | Out-Null
  $head = (& git -C $Root rev-parse HEAD).Trim()
  if ($head -eq $green) {
    Write-Host "Shorts Desk is already on the approved update."
    return
  }
  & git -C $Root checkout main
  & git -C $Root merge-base --is-ancestor HEAD $green
  if ($LASTEXITCODE -eq 0) {
    & git -C $Root merge --ff-only $green
    if ($LASTEXITCODE -ne 0) { throw "The approved update was not a straight fast-forward." }
    Write-Host "Updated to the approved Shorts Desk version."
    return
  }
  $origin = (& git -C $Root rev-parse origin/main).Trim()
  if ($head -eq $origin) {
    & git -C $Root reset --hard $green
    Write-Host "Moved back to the latest Shorts Desk version that passed the GitHub check."
    return
  }
  Write-Host "The local history was left unchanged."
}

Ensure-Command "git" "Git.Git" -Required
Ensure-Command "node" "OpenJS.NodeJS.22" -Required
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
  Write-Host "Downloading Shorts Desk. If GitHub asks you to sign in, that window is once. Do not paste a token into chat."
  $env:GIT_TERMINAL_PROMPT = "1"
  & git clone --branch main $RepoUrl $root
  if ($LASTEXITCODE -ne 0 -or -not (Test-DeskRepo $root)) {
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
if (Test-Path -LiteralPath (Join-Path $root "package-lock.json")) {
  & npm ci --include=dev
} else {
  & npm install
}
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& (Join-Path $root "scripts\install-worker-startup.ps1")
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Host "The laptop worker is installed. It starts when you sign in, and later updates do not need a command."
Write-Host "Close this window, open Shorts Desk, and click Start Daily AI Run."
Write-Host "Press Enter to close."
Read-Host | Out-Null
