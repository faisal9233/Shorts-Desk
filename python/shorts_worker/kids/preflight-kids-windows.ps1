# Kids studio preflight for the Windows laptop. Run it in the RECOVERY copy of Shorts Desk,
# never in the live project:
#
#   powershell -ExecutionPolicy Bypass -File python\shorts_worker\kids\preflight-kids-windows.ps1
#   powershell -ExecutionPolicy Bypass -File python\shorts_worker\kids\preflight-kids-windows.ps1 -SampleFrames 0
#
# What it does: checks Blender 5.3, FFmpeg (libx264, AAC, the ass subtitle filter), Python and
# numpy, the Hindi voice (Kokoro, else Piper; it speaks one sentence and keeps the WAV so you can listen),
# the voice licence against KIDS_COMMERCIAL_USE, and free disk space. With -SampleFrames 3 (the
# default) it renders three single frames of the pilot at full 1920x1080 quality and estimates the
# time and disk space for a whole episode.
#
# What it never does: read .env, open the Shorts database, touch data\, start or stop the worker,
# change scheduled tasks, download anything, or upload anything. It writes only to
# %TEMP%\shorts-kids-preflight\<time>.

param(
  [int]$SampleFrames = 3,
  [switch]$AllowNonWindows
)

$ErrorActionPreference = "Stop"
$script:checks = @()
$isWindowsHost = $env:OS -eq "Windows_NT"

function Add-Check([string]$Name, [string]$Status, [string]$Detail) {
  $script:checks += [PSCustomObject]@{ name = $Name; status = $Status; detail = $Detail }
  $mark = switch ($Status) { "pass" { "PASS" } "fail" { "FAIL" } "warn" { "WARN" } default { "----" } }
  Write-Host ("[{0}] {1,-16} {2}" -f $mark, $Name, $Detail)
}

$root = (Get-Location).Path
if (-not (Test-Path -LiteralPath (Join-Path $root "python\shorts_worker\kids\studio_scene.py")) -and -not (Test-Path -LiteralPath (Join-Path $root "python/shorts_worker/kids/studio_scene.py"))) {
  Write-Host "Run this from the top folder of the recovery copy (the folder that holds package.json and python\)."
  exit 2
}

if (-not $isWindowsHost -and -not $AllowNonWindows) {
  foreach ($name in @("blender", "ffmpeg", "python", "piperHindi", "voiceLicence", "disk", "sampleRender")) {
    Add-Check $name "not_tested" "This preflight runs on the Windows laptop. It was not run here."
  }
  Write-Output (@{ testedOnWindows = $false; ready = $false; checks = $script:checks } | ConvertTo-Json -Compress -Depth 5)
  exit 0
}

$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$tempBase = if ($env:TEMP) { $env:TEMP } else { [System.IO.Path]::GetTempPath() }
$work = Join-Path (Join-Path $tempBase "shorts-kids-preflight") $stamp
New-Item -ItemType Directory -Force -Path $work | Out-Null
$env:PYTHONPATH = Join-Path $root "python"

# ---------------------------------------------------------------- Blender 5.3+
$blender = $null
$blenderCandidates = @()
if ($env:SHORTS_BLENDER) { $blenderCandidates += $env:SHORTS_BLENDER }
if ($isWindowsHost) {
  $foundation = "C:\Program Files\Blender Foundation"
  if (Test-Path -LiteralPath $foundation) {
    $blenderCandidates += Get-ChildItem -LiteralPath $foundation -Directory | Sort-Object Name -Descending | ForEach-Object { Join-Path $_.FullName "blender.exe" }
  }
} else {
  $onPath = Get-Command blender -ErrorAction SilentlyContinue
  if ($onPath) { $blenderCandidates += $onPath.Source }
}
foreach ($candidate in $blenderCandidates) {
  if (-not (Test-Path -LiteralPath $candidate)) { continue }
  $text = & $candidate --version 2>&1 | Out-String
  if ($text -match "Blender (\d+)\.(\d+)(\.\d+)?") {
    $major = [int]$Matches[1]; $minor = [int]$Matches[2]
    if ($major -gt 5 -or ($major -eq 5 -and $minor -ge 3)) {
      $blender = $candidate
      Add-Check "blender" "pass" ("Blender " + $Matches[0].Substring(8) + " at " + $candidate)
      break
    }
  }
}
if (-not $blender) {
  Add-Check "blender" "fail" "Blender 5.3 or newer was not found (set SHORTS_BLENDER to blender.exe). Install it from blender.org; it is free."
}

# ---------------------------------------------------------------- FFmpeg
$ffmpeg = Get-Command ffmpeg -ErrorAction SilentlyContinue
$ffprobe = Get-Command ffprobe -ErrorAction SilentlyContinue
if (-not $ffmpeg -or -not $ffprobe) {
  Add-Check "ffmpeg" "fail" "ffmpeg and ffprobe must both be on PATH."
} else {
  $encoders = & ffmpeg -hide_banner -encoders 2>&1 | Out-String
  $filters = & ffmpeg -hide_banner -filters 2>&1 | Out-String
  $missing = @()
  if ($encoders -notmatch "libx264") { $missing += "libx264 (H.264)" }
  if ($encoders -notmatch "\baac\b") { $missing += "aac" }
  if ($filters -notmatch "\bass\b") { $missing += "ass subtitle filter (libass)" }
  $version = ((& ffmpeg -hide_banner -version 2>&1 | Select-Object -First 1) -as [string])
  if ($missing.Count -eq 0) {
    Add-Check "ffmpeg" "pass" ($version + "; libx264, aac and the ass filter are present.")
  } else {
    Add-Check "ffmpeg" "fail" ("This FFmpeg build lacks: " + ($missing -join ", ") + ". Use a full (GPL) build such as the gyan.dev 'full' or BtbN 'gpl' release.")
  }
}

# ---------------------------------------------------------------- Python
$python = $null
$pythonPrefix = @()
if ($env:VIRTUAL_ENV -and (Get-Command python -ErrorAction SilentlyContinue)) { $python = "python" }
elseif ($isWindowsHost -and (Get-Command py -ErrorAction SilentlyContinue)) { $python = "py"; $pythonPrefix = @("-3") }
elseif (Get-Command python -ErrorAction SilentlyContinue) { $python = "python" }
elseif (Get-Command python3 -ErrorAction SilentlyContinue) { $python = "python3" }

function Invoke-Python([string[]]$Arguments) {
  $all = $pythonPrefix + $Arguments
  $output = & $python @all 2>&1 | Out-String
  return @{ code = $LASTEXITCODE; text = $output.Trim() }
}

if (-not $python) {
  Add-Check "python" "fail" "Python 3 was not found."
} else {
  $result = Invoke-Python @("-c", "import sys, numpy; import shorts_worker.kids.pipeline, shorts_worker.kids.camera; print('Python %d.%d.%d, numpy %s' % (sys.version_info[:3] + (numpy.__version__,))); sys.exit(0 if sys.version_info >= (3, 10) else 3)")
  if ($result.code -eq 0) {
    Add-Check "python" "pass" $result.text
  } elseif ($result.code -eq 3) {
    Add-Check "python" "fail" ("Python 3.10 or newer is needed: " + $result.text)
  } else {
    Add-Check "python" "fail" "The kids studio modules or numpy did not import. In the recovery copy run: py -3 -m pip install -r python\requirements.txt"
  }
}

# ---------------------------------------------------------------- Piper + Hindi voice
$voice = $null
if ($python) {
  $sample = Join-Path $work "hindi-voice-sample.wav"
  $result = Invoke-Python @("-m", "shorts_worker.kids.hindi_voice", "--save", $sample)
  $line = ($result.text -split "`n" | Where-Object { $_.Trim().StartsWith("{") } | Select-Object -Last 1)
  if ($line) { try { $voice = $line | ConvertFrom-Json } catch { $voice = $null } }
  if ($voice -and $voice.ok) {
    $engine = [string]$voice.engine
    $status = if (@("kokoro", "piper") -contains $engine) { "pass" } else { "warn" }
    Add-Check "piperHindi" $status ($engine + " spoke a Hindi sentence (" + $voice.sampleSeconds + " s). Listen to it: " + $sample)
  } else {
    $detail = if ($voice) { [string]$voice.detail } else { "The Hindi voice check did not start." }
    Add-Check "piperHindi" "fail" $detail
  }
}

if ($voice -and $voice.ok) {
  $commercialMode = @("1", "true", "yes") -contains ([string]$env:KIDS_COMMERCIAL_USE).ToLower()
  if ($voice.commercialUse) {
    Add-Check "voiceLicence" "pass" ("Cleared for monetized use: " + $voice.license)
  } elseif ($commercialMode) {
    Add-Check "voiceLicence" "fail" ("KIDS_COMMERCIAL_USE is on but the voice is " + $voice.license)
  } else {
    Add-Check "voiceLicence" "warn" ($voice.license + ". Fine for a private, non-monetized test; not for a monetized channel.")
  }
} else {
  Add-Check "voiceLicence" "not_tested" "No Hindi voice spoke, so its licence was not checked."
}

# ---------------------------------------------------------------- Disk
try {
  $drive = (Get-Item -LiteralPath $root).PSDrive
  $freeGb = [math]::Round([double]$drive.Free / 1GB, 1)
  if ($freeGb -ge 40) {
    Add-Check "disk" "pass" ("$freeGb GB free on the recovery drive.")
  } else {
    Add-Check "disk" "fail" ("$freeGb GB free. A final 1080p episode keeps about 25-35 GB of frames until it is validated; keep 40 GB free.")
  }
} catch {
  Add-Check "disk" "warn" "Free space could not be read."
}

# ---------------------------------------------------------------- Sample render
$estimate = $null
if ($SampleFrames -le 0) {
  Add-Check "sampleRender" "not_tested" "Skipped (-SampleFrames 0)."
} elseif (-not $blender -or -not $python) {
  Add-Check "sampleRender" "not_tested" "Blender or Python is missing, so no test frame was rendered."
} else {
  $info = Invoke-Python @("-m", "shorts_worker.kids.preflight", "sample", $work)
  $sampleInfo = $null
  try { $sampleInfo = ($info.text -split "`n" | Select-Object -Last 1) | ConvertFrom-Json } catch { $sampleInfo = $null }
  if (-not $sampleInfo) {
    Add-Check "sampleRender" "fail" "The sample timeline was not built."
  } else {
    $frames = @($sampleInfo.sampleFrames) | Select-Object -First $SampleFrames
    $sceneScript = Join-Path $root "python\shorts_worker\kids\studio_scene.py"
    if (-not (Test-Path -LiteralPath $sceneScript)) { $sceneScript = Join-Path $root "python/shorts_worker/kids/studio_scene.py" }
    $framesDir = Join-Path $work "frames"
    $seconds = 0.0
    $failed = $false
    foreach ($frame in $frames) {
      $out = Join-Path $framesDir ("f" + $frame)
      New-Item -ItemType Directory -Force -Path $out | Out-Null
      $log = Join-Path $out "blender.log"
      $watch = [System.Diagnostics.Stopwatch]::StartNew()
      & $blender --background --factory-startup --python $sceneScript -- --spec (Join-Path $work "timeline.json") --frames-dir $out --start $frame --end $frame --quality final *> $log
      $watch.Stop()
      if ($LASTEXITCODE -ne 0) { $failed = $true; break }
      $seconds += $watch.Elapsed.TotalSeconds
      Write-Host ("        frame {0}: {1:N0} s" -f $frame, $watch.Elapsed.TotalSeconds)
    }
    if ($failed) {
      Add-Check "sampleRender" "fail" ("Blender stopped while rendering a test frame. See " + $log)
    } else {
      $est = Invoke-Python @("-m", "shorts_worker.kids.preflight", "estimate", $work, $framesDir, ([string]$seconds))
      try { $estimate = ($est.text -split "`n" | Select-Object -Last 1) | ConvertFrom-Json } catch { $estimate = $null }
      if ($estimate -and $estimate.ok) {
        Add-Check "sampleRender" "pass" ([string]$estimate.detail + " Frames: " + $framesDir)
      } else {
        Add-Check "sampleRender" "fail" "The test frames could not be measured."
      }
    }
  }
}

$required = @("blender", "ffmpeg", "python", "piperHindi", "disk")
$ready = $true
foreach ($check in $script:checks) {
  if ($required -contains $check.name -and $check.status -ne "pass") { $ready = $false }
  if ($check.name -eq "voiceLicence" -and $check.status -eq "fail") { $ready = $false }
  if ($check.name -eq "sampleRender" -and $check.status -eq "fail") { $ready = $false }
}
Write-Host ""
Write-Host ("Ready for a final-quality render: " + $ready + "   (work folder: " + $work + ")")
$report = @{ testedOnWindows = $isWindowsHost; ready = $ready; work = $work; checks = $script:checks; estimate = $estimate }
$report | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $work "preflight.json") -Encoding utf8
exit 0
