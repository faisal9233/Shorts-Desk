# Render one kids episode with Blender 5.3 on Windows PowerShell 5.1.
# Finished PNGs stay in the episode folder. A live render is not started twice.
# This script does not read .env, does not open the Shorts database, and does not upload.

param(
  [Parameter(Mandatory = $false)]
  [string]$EpisodeDir = ""
)

$ErrorActionPreference = "Stop"

function Fail([string]$Message) {
  Write-Host $Message
  exit 1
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

function Test-LiveLock([string]$LockFile) {
  if (-not (Test-Path -LiteralPath $LockFile)) { return $false }
  $text = (Get-Content -LiteralPath $LockFile -Raw).Trim()
  if ($text -notmatch '^\d+$') { return $false }
  $proc = Get-Process -Id ([int]$text) -ErrorAction SilentlyContinue
  return $null -ne $proc
}

function Get-Ranges([int]$Total) {
  if ($Total -lt 1) { Fail "The frame total must be at least 1. Blender was not started." }
  $env:KIDS_FRAMES = $Frames
  $env:KIDS_TOTAL = "$Total"
  $code = "import os; from pathlib import Path; from shorts_worker.kids.resume import completed_frames, missing_ranges; folder=Path(os.environ['KIDS_FRAMES']); total=int(os.environ['KIDS_TOTAL']);
[print(f'{start},{end}') for start, end in missing_ranges(completed_frames(folder, total), total)]"
  if ($python -eq "py") {
    $lines = @(py -3 -c $code)
  } else {
    $lines = @(& $python -c $code)
  }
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
  return ,$ranges.ToArray()
}

function Write-ProgressFile([int]$Done, [int]$Total, [string]$Phase) {
  $payload = '{"phase":"' + $Phase + '","framesDone":' + $Done + ',"frames":' + $Total + ',"upload":false}'
  Set-Content -LiteralPath (Join-Path $EpisodeDir "progress.json") -Value $payload -Encoding ascii
}

if ($MyInvocation.InvocationName -eq '.') {
  return
}

if (-not $EpisodeDir) { Fail "An episode folder is required. Nothing was rendered." }
if ($EpisodeDir -match "shorts\.sqlite") { Fail "This render will not use the Shorts database." }
$manifestPath = Join-Path $EpisodeDir "render.json"
$spec = Join-Path $EpisodeDir "episode.json"
if (-not (Test-Path -LiteralPath $manifestPath) -or -not (Test-Path -LiteralPath $spec)) {
  Fail "The episode package is incomplete. Nothing was rendered."
}
$manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
if ($manifest.upload -eq $true) { Fail "YouTube upload is off. Nothing was rendered." }
$Frames = Join-Path $EpisodeDir "frames"
$Total = [int]$manifest.frames
$Output = Join-Path $EpisodeDir ([string]$manifest.output)
$Lock = Join-Path $EpisodeDir "render.lock"
$Blender = [string]$manifest.blender
if (-not $Blender) { $Blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" }
$Root = (Get-Location).Path
$Scene = Join-Path $Root ([string]$manifest.scene)

if (Test-LiveLock $Lock) { Fail "This episode is already rendering. A second render was not started." }
$python = $null
foreach ($candidate in @("py", "python")) {
  if (Get-Command $candidate -ErrorAction SilentlyContinue) { $python = $candidate; break }
}
if (-not $python) { Fail "Python was not found. Nothing was rendered." }
$env:PYTHONPATH = Join-Path $Root "python"

# Hindi story episodes: the studio pipeline narrates, mixes, renders, assembles,
# and checks the MP4 itself, with its own lock, disk check, and resume.
if ([string]$manifest.engine -eq "studio") {
  $quality = "final"
  if ($env:KIDS_RENDER_QUALITY -match '^(final|studio|draft|preview)$') { $quality = $env:KIDS_RENDER_QUALITY }
  if ($python -eq "py") {
    py -3 -m shorts_worker.kids.pipeline run $EpisodeDir --quality $quality
  } else {
    & $python -m shorts_worker.kids.pipeline run $EpisodeDir --quality $quality
  }
  exit $LASTEXITCODE
}
function Complete-IfReady {
  $env:KIDS_EPISODE = $EpisodeDir
  $mark = "import json, os, sys; from pathlib import Path; from shorts_worker.kids.jobs import mark_complete
try:
    print(json.dumps(mark_complete(Path(os.environ['KIDS_EPISODE']))))
except RuntimeError as exc:
    print(str(exc), file=sys.stderr)
    raise SystemExit(1)"
  if ($python -eq "py") { py -3 -c $mark } else { & $python -c $mark }
  return $LASTEXITCODE
}

$ranges = Get-Ranges $Total
if ($ranges.Count -eq 0) {
  Complete-IfReady
  if ($LASTEXITCODE -eq 0) {
    Write-Host "The episode is already complete. Blender was not started."
    exit 0
  }
  Write-Host "Frames are present, but the episode is not complete until the MP4 and soundtrack both check out."
}
if (-not (Test-Path -LiteralPath $Blender)) { Fail "Blender 5.3 was not found. Nothing was rendered." }
$version = & $Blender --version 2>&1 | Out-String
if ($version -notmatch "Blender 5\.3") { Fail "The program at the Blender path did not report version 5.3. Nothing was rendered." }
Set-Content -LiteralPath $Lock -Value "$PID" -Encoding ascii
try {
  $env:KIDS_AUDIO_DIR = $EpisodeDir
  $prepare = "import json,os; from pathlib import Path; from shorts_worker.kids.friends import prepare_folder; print(json.dumps(prepare_folder(Path(os.environ['KIDS_AUDIO_DIR']))))"
  if ($python -eq "py") { py -3 -c $prepare } else { & $python -c $prepare }
  if ($LASTEXITCODE -ne 0) { Fail "The narration could not be prepared. Blender was not started." }
  $spec = Join-Path $EpisodeDir "render-spec.json"
  $ranges = Get-Ranges $Total
  foreach ($range in @($ranges)) {
    $start = Read-FrameBound $range "Start"
    $end = Read-FrameBound $range "End"
    if ($end -gt $Total) { Fail "Refusing frames $start to $end. Blender was not started." }
    Write-Host "Rendering missing frames $start to $end. Finished frames stay in place."
    Write-ProgressFile ($start - 1) $Total "rendering"
    & $Blender --background --python $Scene -- --spec $spec --frames-dir $Frames --start "$start" --end "$end"
    if ($LASTEXITCODE -ne 0) { Fail "Blender stopped during frames $start to $end. Finished frames were not deleted." }
  }
  $left = Get-Ranges $Total
  if ($left.Count -gt 0) { Fail "Frames are still missing. The MP4 was not written." }
  $env:KIDS_FRAMES = $Frames
  $env:KIDS_OUTPUT = $Output
  $env:KIDS_FRAMES_EXPECTED = "$Total"
  $env:KIDS_PROBE = Join-Path $EpisodeDir "probe.json"
  $env:KIDS_AUDIO = Join-Path $EpisodeDir "episode-audio.wav"
  if ($python -eq "py") {
    py -3 -c "import os; from pathlib import Path; from shorts_worker.kids.media import assemble_episode; print(assemble_episode(Path(os.environ['KIDS_FRAMES']), Path(os.environ['KIDS_OUTPUT']), int(os.environ['KIDS_FRAMES_EXPECTED']), Path(os.environ['KIDS_PROBE']), Path(os.environ['KIDS_AUDIO'])))"
  } else {
    & $python -c "import os; from pathlib import Path; from shorts_worker.kids.media import assemble_episode; print(assemble_episode(Path(os.environ['KIDS_FRAMES']), Path(os.environ['KIDS_OUTPUT']), int(os.environ['KIDS_FRAMES_EXPECTED']), Path(os.environ['KIDS_PROBE']), Path(os.environ['KIDS_AUDIO'])))"
  }
  if ($LASTEXITCODE -ne 0) { Fail "The MP4 check failed. Finished frames were not deleted. The episode was not marked complete." }
  Complete-IfReady
  if ($LASTEXITCODE -ne 0) { Fail "The episode was not marked complete. The MP4 or the soundtrack is missing or the wrong length." }
  Write-Host "Episode saved: $Output"
} finally {
  if ((Test-Path -LiteralPath $Lock) -and ((Get-Content -LiteralPath $Lock -Raw).Trim() -eq "$PID")) {
    Remove-Item -LiteralPath $Lock -ErrorAction SilentlyContinue
  }
}
