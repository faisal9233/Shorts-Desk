# Check the kids render tools on this machine.
# On anything other than Windows, every check stays not_tested.
# This script does not read .env, does not open the Shorts database, and does not upload.

$ErrorActionPreference = "Stop"

$script:checks = @()

function Add-Check([string]$Name, [string]$Status, [string]$Detail) {
  $script:checks += [PSCustomObject]@{ name = $Name; status = $Status; detail = $Detail }
}

function Write-Report([bool]$TestedOnWindows, [bool]$Ready) {
  $payload = [PSCustomObject]@{
    testedOnWindows = $TestedOnWindows
    readyToRender = $Ready
    checks = @($script:checks)
  }
  Write-Output ($payload | ConvertTo-Json -Compress -Depth 6)
}

$names = @(
  "blender",
  "ffmpeg",
  "ffprobe",
  "python",
  "dependencies",
  "piper",
  "storage",
  "write",
  "worker",
  "powershell",
  "renderDirectory"
)

if ($env:OS -ne "Windows_NT") {
  foreach ($name in $names) {
    Add-Check $name "not_tested" "This check runs on the Windows laptop. It was not run here."
  }
  Write-Report $false $false
  exit 0
}

try {
$version = $PSVersionTable.PSVersion
if ($version.Major -eq 5) {
  Add-Check "powershell" "pass" ("Windows PowerShell " + $version.Major + "." + $version.Minor + " is running.")
} else {
  Add-Check "powershell" "fail" ("This process reported PowerShell " + $version.Major + "." + $version.Minor + ". The worker starts powershell.exe, which should be Windows PowerShell 5.1.")
}

$blender = $env:SHORTS_BLENDER
if (-not $blender) { $blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" }
if (-not (Test-Path -LiteralPath $blender)) {
  Add-Check "blender" "fail" "Blender 5.3 was not found. Nothing was rendered."
} else {
  $blenderText = & $blender --version 2>&1 | Out-String
  if ($LASTEXITCODE -eq 0 -and $blenderText -match "Blender 5\.3") {
    Add-Check "blender" "pass" "Blender 5.3 reported its version."
  } else {
    Add-Check "blender" "fail" "The program at the Blender path did not report version 5.3. Nothing was rendered."
  }
}

function Test-Tool([string]$Name) {
  $cmd = Get-Command $Name -ErrorAction SilentlyContinue
  if (-not $cmd) {
    Add-Check $Name "fail" ($Name + " was not found on PATH.")
    return
  }
  $text = & $Name -version 2>&1 | Out-String
  if ($LASTEXITCODE -eq 0 -and $text) {
    Add-Check $Name "pass" ($Name + " started and reported a version.")
  } else {
    Add-Check $Name "fail" ($Name + " was found but did not start.")
  }
}

Test-Tool "ffmpeg"
Test-Tool "ffprobe"

$python = $null
foreach ($candidate in @("py", "python")) {
  if (Get-Command $candidate -ErrorAction SilentlyContinue) {
    $python = $candidate
    break
  }
}
if (-not $python) {
  Add-Check "python" "fail" "Python was not found. Nothing was rendered."
  Add-Check "dependencies" "fail" "Python did not start, so the kids modules were not imported."
} else {
  $pythonArgs = @("--version")
  if ($python -eq "py") { $pythonArgs = @("-3", "--version") }
  $pythonText = & $python @pythonArgs 2>&1 | Out-String
  if ($LASTEXITCODE -eq 0 -and $pythonText -match "Python 3") {
    Add-Check "python" "pass" ("Python 3 started: " + $pythonText.Trim())
  } else {
    Add-Check "python" "fail" "Python did not report version 3."
  }
  $env:PYTHONPATH = Join-Path (Get-Location).Path "python"
  $importArgs = @("-c", "import numpy, shorts_worker.kids.friends, shorts_worker.kids.resume, shorts_worker.kids.media, shorts_worker.kids.pipeline, shorts_worker.kids.timeline, shorts_worker.kids.soundtrack")
  if ($python -eq "py") { $importArgs = @("-3") + $importArgs }
  & $python @importArgs 2>&1 | Out-Null
  if ($LASTEXITCODE -eq 0) {
    Add-Check "dependencies" "pass" "The kids studio modules and numpy imported."
  } else {
    Add-Check "dependencies" "fail" "The kids Python modules or numpy did not import (pip install numpy). Nothing was rendered."
  }
}

# Hindi narration: the studio speaks only with a Hindi voice (Kokoro Hindi, Piper hi_IN,
# or espeak-ng Hindi as a last resort). The English Lessac voice is never used for Hindi.
$voiceOk = $false
$voiceText = ""
if ($python) {
  $voiceArgs = @("-c", "from shorts_worker.kids.hindi_voice import plan_voices; p = plan_voices(); print(p.engine + ' | ' + p.license + ' | ' + p.detail)")
  if ($python -eq "py") { $voiceArgs = @("-3") + $voiceArgs }
  $voiceText = (& $python @voiceArgs 2>&1 | Out-String).Trim()
  if ($LASTEXITCODE -eq 0 -and $voiceText -match '^(kokoro|piper|espeak) \|') { $voiceOk = $true }
}
if ($voiceOk) {
  if ($voiceText.Length -gt 300) { $voiceText = $voiceText.Substring(0, 300) }
  Add-Check "piper" "pass" ("Hindi narration voice found: " + $voiceText)
} else {
  Add-Check "piper" "fail" "No Hindi narration voice was found (Kokoro in data\voices\kokoro, or a Piper hi_IN voice in data\voices). Narration would not be spoken."
}

$episodeRoot = Join-Path (Join-Path (Get-Location).Path "data") "kids-episodes"
try {
  New-Item -ItemType Directory -Force -Path $episodeRoot | Out-Null
  $probe = Join-Path $episodeRoot ".write-probe"
  Set-Content -LiteralPath $probe -Value "ok" -Encoding ascii
  $written = Get-Content -LiteralPath $probe -Raw
  Remove-Item -LiteralPath $probe -ErrorAction SilentlyContinue
  if ($written -match "ok") {
    Add-Check "write" "pass" "A probe file was written and removed in the kids episode folder."
    Add-Check "renderDirectory" "pass" "The kids episode folder is available."
  } else {
    Add-Check "write" "fail" "The probe file could not be read back."
    Add-Check "renderDirectory" "fail" "The kids episode folder is not usable."
  }
} catch {
  Add-Check "write" "fail" "The kids episode folder could not be written."
  Add-Check "renderDirectory" "fail" "The kids episode folder could not be created."
}

try {
  $drive = (Get-Item -LiteralPath $episodeRoot).PSDrive
  $free = [int64]$drive.Free
  if ($free -gt 20GB) {
    Add-Check "storage" "pass" ("The episode drive has " + $free + " bytes free.")
  } else {
    Add-Check "storage" "fail" ("The episode drive has " + $free + " bytes free. A five-minute render keeps every frame and needs more than 20 GB free.")
  }
} catch {
  Add-Check "storage" "fail" "Free space on the episode drive could not be read."
}

if (-not $env:DESK_URL) {
  Add-Check "worker" "not_tested" "DESK_URL was not in the process environment. Connectivity was not tested."
} else {
  try {
    $health = $env:DESK_URL.TrimEnd("/") + "/api/health"
    $response = Invoke-WebRequest -Uri $health -UseBasicParsing -TimeoutSec 15
    if ($response.StatusCode -ge 200 -and $response.StatusCode -lt 300) {
      Add-Check "worker" "pass" "The dashboard health address answered."
    } else {
      Add-Check "worker" "fail" ("The dashboard health address returned status " + $response.StatusCode + ".")
    }
  } catch {
    Add-Check "worker" "fail" "The dashboard health address did not answer. The worker token was not printed."
  }
}

$required = @("blender", "ffmpeg", "ffprobe", "python", "dependencies", "piper", "storage", "write", "powershell", "renderDirectory")
$ready = $true
foreach ($check in $checks) {
  if ($required -contains $check.name -and $check.status -ne "pass") { $ready = $false }
}
Write-Report $true $ready
} catch {
  $detail = [string]$_.Exception.Message
  if (-not $detail) { $detail = "The Windows check stopped before it finished." }
  if ($detail.Length -gt 180) { $detail = $detail.Substring(0, 180) }
  $detail = $detail -replace '\\', '/' -replace '"', "'"
  Add-Check "powershell" "fail" $detail
  Write-Output ('{"testedOnWindows":true,"readyToRender":false,"checks":[{"name":"powershell","status":"fail","detail":"' + $detail + '"}]}')
}
exit 0
