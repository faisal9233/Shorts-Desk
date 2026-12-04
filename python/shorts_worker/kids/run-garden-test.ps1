# Detect Blender 5.3 and FFmpeg, then render Benny's garden test into kids-animation-test.
# It does not read .env, does not open the Shorts database, and does not upload.
# Re-running it renders only missing PNG frames. Finished frames are left in place.

param(
  [ValidateSet("Preview", "Full")]
  [string]$Stage = "Preview"
)

$ErrorActionPreference = "Stop"
$PreviewFrames = 48
$FullFrames = 720

function Fail([string]$Message) {
  Write-Host $Message
  exit 1
}

function Invoke-KidsPython([string]$Code) {
  if ($python -eq "py") {
    & py -3 -c $Code
  } else {
    & $python -c $Code
  }
}

function Get-Ranges([int]$Total) {
  if ($Total -lt 1) { Fail "The frame total must be at least 1. Blender was not started." }
  $env:KIDS_FRAMES = $Frames
  $env:KIDS_TOTAL = "$Total"
  $lines = @(Invoke-KidsPython "import os; from pathlib import Path; from shorts_worker.kids.resume import completed_frames, missing_ranges; folder=Path(os.environ['KIDS_FRAMES']); total=int(os.environ['KIDS_TOTAL']);
[print(f'{start},{end}') for start, end in missing_ranges(completed_frames(folder, total), total)]")
  if ($LASTEXITCODE -ne 0) { Fail "The finished frames could not be counted. No finished frame was deleted." }
  $ranges = New-Object System.Collections.Generic.List[object]
  foreach ($line in @($lines)) {
    $trimmed = "$line".Trim()
    if ($trimmed -notmatch '^(\d+),(\d+)$') { continue }
    $start = [int]$Matches[1]
    $end = [int]$Matches[2]
    if ($start -lt 1 -or $end -lt $start -or $end -gt $Total) {
      Fail "Refusing invalid frame range $start to $end. Blender was not started."
    }
    $ranges.Add([PSCustomObject]@{ Start = $start; End = $end }) | Out-Null
  }
  # The leading comma keeps one range from being split into separate numbers.
  return ,$ranges.ToArray()
}

function Read-FrameBound($Range, [string]$Name) {
  if ($Range -is [int] -or $Range -is [long] -or $Range -is [string]) {
    Fail "Refusing split frame number $Range. Blender was not started."
  }
  $value = $Range.$Name
  if ($null -eq $value -or "$value" -notmatch '^\d+$') {
    Fail "Refusing a frame range with no $Name. Blender was not started."
  }
  return [int]$value
}

function Render-Range($Range) {
  $maxFrame = $FullFrames
  if ($Stage -eq "Preview") { $maxFrame = $PreviewFrames }
  $start = Read-FrameBound $Range "Start"
  $end = Read-FrameBound $Range "End"
  if ($start -lt 1 -or $end -lt $start -or $end -gt $maxFrame) {
    Fail "Refusing to render frames $start to $end. Blender was not started."
  }
  Write-Host "Rendering missing frames $start to $end. Finished frames stay in place."
  & $Blender --background --python $Scene -- --spec $PlanPath --frames-dir $Frames --start "$start" --end "$end"
  if ($LASTEXITCODE -ne 0) { Fail "Blender stopped during frames $start to $end. Finished frames were not deleted." }
}

# Dot-sourcing loads the range functions without starting Blender.
if ($MyInvocation.InvocationName -eq '.') {
  return
}

$Blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$Root = (Get-Location).Path
$TestRoot = Join-Path $Root "kids-animation-test"
$Frames = Join-Path $TestRoot "frames"
$Scene = Join-Path $Root "python\shorts_worker\kids\benny_scene.py"
$PlanPath = Join-Path $TestRoot "benny-garden-test.json"

if ($Root -match "shorts\.sqlite") { Fail "This test will not run inside the Shorts database path." }
if (-not (Test-Path -LiteralPath $Scene)) { Fail "The kids scene script is not in this folder. Nothing was rendered." }
if (-not (Test-Path -LiteralPath $Blender)) { Fail "Blender 5.3 was not found at $Blender. Nothing was rendered." }

$version = & $Blender --version 2>&1 | Out-String
if ($version -notmatch "Blender 5\.3") { Fail "The program at the Blender path did not report version 5.3. Nothing was rendered." }
Write-Host "Blender 5.3 found."

$ffmpeg = Get-Command ffmpeg -ErrorAction SilentlyContinue
$ffprobe = Get-Command ffprobe -ErrorAction SilentlyContinue
if (-not $ffmpeg -or -not $ffprobe) { Fail "FFmpeg and ffprobe must both be on PATH. Nothing was rendered." }
Write-Host "FFmpeg found: $($ffmpeg.Source)"
Write-Host "ffprobe found: $($ffprobe.Source)"

$python = $null
foreach ($candidate in @("py", "python")) {
  if (Get-Command $candidate -ErrorAction SilentlyContinue) { $python = $candidate; break }
}
if (-not $python) { Fail "Python was not found. Nothing was rendered." }

New-Item -ItemType Directory -Force -Path $Frames | Out-Null
$env:PYTHONPATH = Join-Path $Root "python"
$env:KIDS_PLAN_PATH = $PlanPath
Invoke-KidsPython "import json,os; from pathlib import Path; from shorts_worker.kids.plan import benny_garden_test, validate_episode_plan; plan=benny_garden_test(); validate_episode_plan(plan); Path(os.environ['KIDS_PLAN_PATH']).write_text(json.dumps(plan), encoding='utf-8')"
if ($LASTEXITCODE -ne 0) { Fail "The garden plan could not be written. Nothing was rendered." }

$limit = $FullFrames
if ($Stage -eq "Preview") { $limit = $PreviewFrames }
if ($Stage -eq "Full") {
  $previewReady = Get-Ranges $PreviewFrames
  if ($previewReady.Count -gt 0) { Fail "The 48-frame preview is not complete. Run -Stage Preview first. The full render was not started." }
}

$ranges = Get-Ranges $limit
foreach ($range in $ranges) { Render-Range $range }
$left = Get-Ranges $limit
if ($left.Count -gt 0) { Fail "Frames are still missing. The MP4 was not written." }

$output = Join-Path $TestRoot "benny-garden-test.mp4"
if ($Stage -eq "Preview") { $output = Join-Path $TestRoot "benny-garden-preview.mp4" }
$probePath = Join-Path $TestRoot "probe-$Stage.json"
$env:KIDS_FRAMES = $Frames
$env:KIDS_OUTPUT = $output
$env:KIDS_FRAMES_EXPECTED = "$limit"
$env:KIDS_PROBE = $probePath
$checked = Invoke-KidsPython "from shorts_worker.kids.media import main; raise SystemExit(main())"
if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $output)) { Fail "The MP4 check failed. Finished frames were not deleted." }
Write-Host "MP4 written: $output"
Write-Host "Picture check: 1920x1080, 24 fps, $limit frames, no audio stream."
Write-Host $checked
