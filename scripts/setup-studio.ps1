# One-time studio setup. Run this once, then create each video from the dashboard.
# It does not change .env, OAuth, the channel, worker registration, saved videos, or NexaPilot-AI.
# It does not upload anything and it does not start a render.

$ErrorActionPreference = "Stop"
try { [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12 } catch {}

$Branch = "cursor/illustrated-scenes-2dbe"
$Blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$VoiceName = "en_US-lessac-medium"
$VoiceBytes = 63201294
$VoiceUrl = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium"
$PiperZip = "https://github.com/rhasspy/piper/releases/download/2023.11.14-2/piper_windows_amd64.zip"

function Fail([string]$Message) {
  Write-Host $Message
  exit 1
}

function Test-DeskRepo([string]$Dir) {
  if ($Dir -match "NexaPilot" -or -not (Test-Path -LiteralPath (Join-Path $Dir ".git"))) { return $false }
  $url = & git -C $Dir remote get-url origin 2>$null
  if (-not $url) { return $false }
  $clean = ([string]$url).Trim() -replace "\.git$", "" -replace "/$", ""
  return $clean -match "github.com[:/]faisal9233/Shorts-Desk$"
}

$candidates = @(
  (Join-Path $env:USERPROFILE "Shorts-Desk"),
  "C:\Users\faisa\Shorts-Desk",
  (Get-Location).Path
)
$repo = $null
foreach ($candidate in $candidates) {
  if ($candidate -and (Test-DeskRepo $candidate)) { $repo = $candidate; break }
}
if (-not $repo) { Fail "Shorts Desk was not found in the usual folder. Nothing was changed." }

Set-Location -LiteralPath $repo
$dirty = & git status --porcelain
$tracked = @($dirty | Where-Object { $_ -and -not $_.StartsWith("??") })
if ($tracked.Count -gt 0) { Fail "Shorts Desk has local edits. Nothing was changed." }

Write-Host "Updating the laptop copy to the studio branch."
& git fetch origin $Branch
if ($LASTEXITCODE -ne 0) { Fail "The studio branch could not be downloaded. Nothing else was changed." }
& git checkout $Branch
if ($LASTEXITCODE -ne 0) { Fail "Shorts Desk could not switch to the studio branch. Your settings and videos were not changed." }

if (-not (Test-Path -LiteralPath $Blender)) { Fail "Blender 5.3 was not found at $Blender. The voice was not changed." }
$ffmpeg = Get-Command ffmpeg -ErrorAction SilentlyContinue
if (-not $ffmpeg) { Fail "FFmpeg was not found. Install the existing Shorts Desk tools, then run this setup once more." }

$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) { Fail "Python was not found. Nothing was rendered." }

$piper = Join-Path $repo "tools\piper\piper.exe"
if (-not (Test-Path -LiteralPath $piper)) {
  $tools = Join-Path $repo "tools"
  New-Item -ItemType Directory -Force -Path $tools | Out-Null
  $zip = Join-Path $tools "piper.zip"
  Write-Host "Downloading Piper."
  Invoke-WebRequest -Uri $PiperZip -OutFile $zip
  Expand-Archive -Path $zip -DestinationPath (Join-Path $tools "piper-unpack") -Force
  $unpacked = Get-ChildItem -Path (Join-Path $tools "piper-unpack") -Filter piper.exe -Recurse | Select-Object -First 1
  if (-not $unpacked) { Fail "Piper did not unpack. No video was started." }
  $dest = Join-Path $tools "piper"
  if (Test-Path -LiteralPath $dest) { Remove-Item -LiteralPath $dest -Recurse -Force }
  Copy-Item -LiteralPath $unpacked.Directory.FullName -Destination $dest -Recurse -Force
  Remove-Item -LiteralPath $zip -Force
  Remove-Item -LiteralPath (Join-Path $tools "piper-unpack") -Recurse -Force
}

$voices = Join-Path $repo "data\voices"
New-Item -ItemType Directory -Force -Path $voices | Out-Null
$onnx = Join-Path $voices "$VoiceName.onnx"
$json = Join-Path $voices "$VoiceName.onnx.json"
$haveVoice = (Test-Path -LiteralPath $onnx) -and (Test-Path -LiteralPath $json) -and ((Get-Item -LiteralPath $onnx).Length -eq $VoiceBytes)
if (-not $haveVoice) {
  Write-Host "Downloading the female English voice."
  Invoke-WebRequest -Uri "$VoiceUrl/$VoiceName.onnx" -OutFile $onnx
  Invoke-WebRequest -Uri "$VoiceUrl/$VoiceName.onnx.json" -OutFile $json
}
if ((Get-Item -LiteralPath $onnx).Length -ne $VoiceBytes) { Fail "The female voice download was incomplete. A male voice was not selected." }

$env:SHORTS_VOICE_DIR = $voices
$env:SHORTS_PIPER = Join-Path $repo "tools\piper\piper.exe"
$env:PYTHONPATH = Join-Path $repo "python"
$check = & python -m shorts_worker.female_voice
if ($LASTEXITCODE -ne 0) { Fail "The female voice did not pass its check. A male voice was not selected. $check" }

Write-Host "Studio setup finished. Blender 5.3 and the female English voice are ready. YouTube, the worker registration, and saved videos were left as they are. Open Shorts Desk, enter a topic, and click Create Video. Nothing was uploaded."
