$ErrorActionPreference = "Stop"
$Root = (Get-Location).Path
. (Join-Path (Join-Path (Join-Path (Join-Path $Root "python") "shorts_worker") "kids") "run-garden-test.ps1")

$env:PYTHONPATH = Join-Path $Root "python"
$python = "python3"
if (-not (Get-Command python3 -ErrorAction SilentlyContinue)) { $python = "python" }
$Stage = "Preview"
$PreviewFrames = 48
$FullFrames = 720
$Scene = "benny_scene.py"
$PlanPath = "plan.json"

$fake = Join-Path ([System.IO.Path]::GetTempPath()) ("kids-fake-blender-" + [guid]::NewGuid().ToString("N") + ".sh")
$log = Join-Path ([System.IO.Path]::GetTempPath()) ("kids-fake-blender-" + [guid]::NewGuid().ToString("N") + ".log")
@(
  "#!/bin/sh",
  "printf '%s\n' `"$@`" > '$log'",
  "exit 0"
) | Set-Content -LiteralPath $fake -Encoding ascii
& chmod +x $fake
$Blender = $fake

function Frame-Bytes($Folder) {
  $map = @{}
  Get-ChildItem -LiteralPath $Folder -File -ErrorAction SilentlyContinue | ForEach-Object {
    $map[$_.Name] = [System.IO.File]::ReadAllBytes($_.FullName)
  }
  return $map
}

function Same-Bytes($Before, $After) {
  if ($Before.Count -ne $After.Count) { return $false }
  foreach ($name in @($Before.Keys)) {
    if (-not $After.ContainsKey($name)) { return $false }
    $left = $Before[$name]
    $right = $After[$name]
    if ($left.Length -ne $right.Length) { return $false }
    for ($index = 0; $index -lt $left.Length; $index++) {
      if ($left[$index] -ne $right[$index]) { return $false }
    }
  }
  return $true
}

function Write-Frame($Folder, [int]$Index, [int]$Size) {
  $bytes = New-Object byte[] $Size
  for ($offset = 0; $offset -lt $Size; $offset++) { $bytes[$offset] = [byte](($Index + $offset) % 251) }
  [System.IO.File]::WriteAllBytes((Join-Path $Folder ("frame_{0:D4}.png" -f $Index)), $bytes)
}

$work = Join-Path ([System.IO.Path]::GetTempPath()) ("kids-ranges-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $work | Out-Null

$empty = Join-Path $work "empty"
New-Item -ItemType Directory -Path $empty | Out-Null
$Frames = $empty
$emptyBefore = Frame-Bytes $empty
$emptyRanges = Get-Ranges 48
$emptyAfter = Frame-Bytes $empty
if ($emptyRanges.Count -ne 1) { throw "Empty folder returned $($emptyRanges.Count) ranges." }
if ($emptyRanges[0] -is [int]) { throw "The only range was split into a number." }
if ($emptyRanges[0].Start -ne 1 -or $emptyRanges[0].End -ne 48) { throw "Empty folder returned $($emptyRanges[0].Start) to $($emptyRanges[0].End)." }
if (-not (Same-Bytes $emptyBefore $emptyAfter)) { throw "The empty folder changed." }
$visits = 0
foreach ($range in $emptyRanges) {
  $visits += 1
  if ($range.Start -ne 1 -or $range.End -ne 48) { throw "Foreach produced $($range.Start) to $($range.End)." }
}
if ($visits -ne 1) { throw "Foreach visited $visits ranges." }
Remove-Item -LiteralPath $log -ErrorAction SilentlyContinue
Render-Range $emptyRanges[0]
$argsText = Get-Content -LiteralPath $log
if ($argsText -notcontains "--start" -or $argsText -notcontains "--end") { throw "Blender did not receive a frame range." }
$startAt = [array]::IndexOf($argsText, "--start")
$endAt = [array]::IndexOf($argsText, "--end")
if ($argsText[$startAt + 1] -ne "1" -or $argsText[$endAt + 1] -ne "48") { throw "Blender received $($argsText[$startAt + 1]) to $($argsText[$endAt + 1])." }
Write-Host "BLENDER_START=$($argsText[$startAt + 1])"
Write-Host "BLENDER_END=$($argsText[$endAt + 1])"

$partial = Join-Path $work "partial"
New-Item -ItemType Directory -Path $partial | Out-Null
foreach ($index in 1..10) { Write-Frame $partial $index 2048 }
Write-Frame $partial 11 20
foreach ($index in 21..30) { Write-Frame $partial $index 2048 }
$Frames = $partial
$partialBefore = Frame-Bytes $partial
$partialRanges = Get-Ranges 48
$partialAfter = Frame-Bytes $partial
if (-not (Same-Bytes $partialBefore $partialAfter)) { throw "Finished partial frames changed." }
if ($partialRanges.Count -ne 2) { throw "Partial folder returned $($partialRanges.Count) ranges." }
if ($partialRanges[0].Start -ne 11 -or $partialRanges[0].End -ne 20) { throw "First gap was $($partialRanges[0].Start) to $($partialRanges[0].End)." }
if ($partialRanges[1].Start -ne 31 -or $partialRanges[1].End -ne 48) { throw "Second gap was $($partialRanges[1].Start) to $($partialRanges[1].End)." }

$done = Join-Path $work "done"
New-Item -ItemType Directory -Path $done | Out-Null
foreach ($index in 1..48) { Write-Frame $done $index 2048 }
$Frames = $done
$doneBefore = Frame-Bytes $done
$doneRanges = Get-Ranges 48
$doneAfter = Frame-Bytes $done
if ($doneRanges.Count -ne 0) { throw "A finished folder still has ranges." }
if (-not (Same-Bytes $doneBefore $doneAfter)) { throw "Finished frames changed." }

function Refuse-Range($Range) {
  Remove-Item -LiteralPath $log -ErrorAction SilentlyContinue
  $child = Join-Path $work "refuse-$($Range.Start)-$($Range.End).ps1"
  $scriptPath = Join-Path (Join-Path (Join-Path (Join-Path $Root "python") "shorts_worker") "kids") "run-garden-test.ps1"
  @"
`$ErrorActionPreference = 'Stop'
. '$scriptPath'
`$Stage = 'Preview'
`$PreviewFrames = 48
`$FullFrames = 720
`$Blender = '$fake'
`$Scene = 'benny_scene.py'
`$PlanPath = 'plan.json'
`$Frames = '$empty'
Render-Range ([PSCustomObject]@{ Start = $($Range.Start); End = $($Range.End) })
"@ | Set-Content -LiteralPath $child -Encoding ascii
  $output = & pwsh -NoProfile -File $child 2>&1 | Out-String
  if ($LASTEXITCODE -eq 0) { throw "Invalid range $($Range.Start) to $($Range.End) was accepted." }
  if ($output -notmatch "Blender was not started") { throw $output }
  if (Test-Path -LiteralPath $log) { throw "BLENDER_WAS_STARTED_FOR_INVALID" }
}

Refuse-Range ([PSCustomObject]@{ Start = 1; End = 0 })
Refuse-Range ([PSCustomObject]@{ Start = 1; End = 49 })

Remove-Item -LiteralPath $log -ErrorAction SilentlyContinue
$split = Join-Path $work "refuse-split.ps1"
$scriptPath = Join-Path (Join-Path (Join-Path (Join-Path $Root "python") "shorts_worker") "kids") "run-garden-test.ps1"
@"
`$ErrorActionPreference = 'Stop'
. '$scriptPath'
`$Stage = 'Preview'
`$PreviewFrames = 48
`$FullFrames = 720
`$Blender = '$fake'
`$Scene = 'benny_scene.py'
`$PlanPath = 'plan.json'
`$Frames = '$empty'
Render-Range 1
"@ | Set-Content -LiteralPath $split -Encoding ascii
$splitOutput = & pwsh -NoProfile -File $split 2>&1 | Out-String
if ($LASTEXITCODE -eq 0) { throw "A split frame number was accepted." }
if ($splitOutput -notmatch "Blender was not started") { throw $splitOutput }
if (Test-Path -LiteralPath $log) { throw "BLENDER_WAS_STARTED_FOR_INVALID" }
Write-Host "SPLIT_NUMBER_REFUSED"
Write-Host "RANGE_CASES_OK"
