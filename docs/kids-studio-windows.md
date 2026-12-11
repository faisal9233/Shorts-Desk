# Kids studio on the Windows laptop: safe transfer and full-quality render

This guide brings the kids studio branch into the **recovery copy** of Shorts Desk and runs
one full-quality 1920x1080 pilot render there. The live project, its worker, its scheduled
task, its `.env` and its database are not touched at any step.

Branch: `claude/youthful-maxwell-ln5rm0`. Nothing here deploys to Render or uploads to YouTube.

## 0. Know which folder is which

| Folder | What it is | Allowed |
|---|---|---|
| Live project | the folder the `ShortsDeskWorker` scheduled task runs from | **nothing**: do not open a shell there |
| Recovery copy | a separate git clone of Shorts Desk | everything in this guide |

To see which folder the live worker uses, without changing anything:

```powershell
(Get-ScheduledTask -TaskName ShortsDeskWorker).Actions | Format-List Execute, Arguments, WorkingDirectory
```

Every command below starts with `Set-Location` into the recovery copy. If the path printed by
`git rev-parse --show-toplevel` is the live folder, **stop**.

## 1. Take the branch into the recovery copy

```powershell
Set-Location C:\path\to\Shorts-Desk-recovery
git rev-parse --show-toplevel
git status --short
```

`git status --short` must print nothing. If it lists files, stop and keep them (commit them on
their own branch, or copy them aside); do not reset or clean.

```powershell
git branch backup/before-kids-studio
git fetch origin claude/youthful-maxwell-ln5rm0
git switch -c kids-studio-test FETCH_HEAD
git log --oneline -6
```

`backup/before-kids-studio` keeps the commit you were on. Nothing is merged into `main`, and
nothing is pushed.

**Without network access to GitHub** (bundle file instead):

```powershell
git bundle verify C:\path\to\kids-studio.bundle
git fetch C:\path\to\kids-studio.bundle claude/youthful-maxwell-ln5rm0
git switch -c kids-studio-test FETCH_HEAD
```

**To undo:** `git switch -` returns to the previous branch; `git branch -D kids-studio-test`
removes the test branch. The live project is unaffected either way.

## 2. Python packages, in a separate environment

A virtual environment keeps the recovery test's packages away from the Python the live worker uses.

```powershell
py -3 -m venv .venv-kids
.\.venv-kids\Scripts\Activate.ps1
python -m pip install -r python\requirements.txt piper-tts
```

`piper-tts` 1.4 or newer is imported as `piper_tts`; the studio supports both names.
Node packages are only needed for the dashboard: `npm ci` inside the recovery copy.

## 3. Tools (all free)

- **Blender 5.3** for Windows from blender.org. If it is not in
  `C:\Program Files\Blender Foundation\Blender 5.3\`, set `$env:SHORTS_BLENDER` to `blender.exe`.
- **FFmpeg** full build on PATH (gyan.dev "full" or BtbN "gpl"): it needs `libx264`, `aac` and
  the `ass` subtitle filter. The preflight checks all three.

## 4. Hindi voices: approval needed first

The only Hindi Piper voices on record in the studio are licensed **CC BY-NC-SA 4.0**: fine
for a private test, **not for a monetized channel**. Download them (about 64 MB each) only if you
approve that use, and only into the recovery copy:

```powershell
New-Item -ItemType Directory -Force data\voices | Out-Null
$base = "https://huggingface.co/rhasspy/piper-voices/resolve/main/hi/hi_IN"
foreach ($v in "priyamvada", "pratham") {
  foreach ($ext in ".onnx", ".onnx.json") {
    Invoke-WebRequest "$base/$v/medium/hi_IN-$v-medium$ext" -OutFile "data\voices\hi_IN-$v-medium$ext"
  }
}
(Get-FileHash data\voices\hi_IN-priyamvada-medium.onnx).Hash  # AA63BCF2CD493B55A450F280E23CF77F03AFC9AF7015E6E5ACD43B652F166C88
(Get-FileHash data\voices\hi_IN-pratham-medium.onnx).Hash     # 169964B0871667F6793416D4B35E97357A68BA1AD01DF8580C28048989EE7693
```

If either hash differs, delete the file. For a monetized channel set `$env:KIDS_COMMERCIAL_USE = "1"`:
narration then refuses these voices (see the voice section of the report).

## 5. Preflight (renders three single frames, not an episode)

```powershell
powershell -ExecutionPolicy Bypass -File python\shorts_worker\kids\preflight-kids-windows.ps1
```

It checks Blender 5.3+, FFmpeg, Python and numpy, speaks one Hindi sentence with Piper (and keeps
the WAV so you can listen), checks the voice licence and disk space, renders three single
1920x1080 frames of the pilot, and prints the estimated time and disk space for a whole
episode. It writes only to `%TEMP%\shorts-kids-preflight\<time>`. Use `-SampleFrames 0` to skip
the test frames.

## 6. Full-quality pilot render (manual, in the recovery copy)

Only after the preflight says `Ready for a final-quality render: True`, and only when you decide
to start it:

```powershell
$ep = "C:\kids-final\pilot"
New-Item -ItemType Directory -Force $ep | Out-Null
Copy-Item python\tests\fixtures\pilot-episode.json "$ep\episode.json"
$env:PYTHONPATH = (Resolve-Path python).Path
python -m shorts_worker.kids.pipeline run $ep --quality final --keep-frames
```

- Final quality: full 1920x1080, 16 samples, shadows and ambient occlusion on; 24 fps, H.264 + AAC,
  Hindi subtitles burned in and as a soft track.
- The CPU in the cloud test needed about 8.5 s a frame (about 23 hours for the 9,745-frame pilot).
  A laptop GPU is usually much faster; the preflight estimate is the number to trust.
- It can be stopped (close the window) and continued later with the same command: finished
  frames are kept, a stale lock is cleared, each 240-frame chunk is retried twice.
- `python -m shorts_worker.kids.pipeline status $ep` shows progress. When it finishes,
  `$ep\validation.json` holds every check; `episode.mp4` is the result. With `--keep-frames`
  the PNG frames stay until you delete them; without it they are removed only after validation passes.

Before running the whole episode you can render one scene's worth as a spot check:
`python -m shorts_worker.kids.pipeline render $ep --quality final --limit 240`.

## 7. What stays off

- No `.env` is copied; the recovery copy has no worker token and does not talk to the live dashboard.
- No scheduled task is created or changed. `KIDS_RENDER_WINDOW` only matters for the worker.
- YouTube upload stays off (`upload: false` in every status file).
- No deploy to Render; nothing is merged into `main`.

## 8. Before anything goes live (not part of this test)

1. Final-quality pilot passes validation on the laptop and is watched end to end.
2. A commercially licensed Hindi voice is chosen, installed and approved (or the channel stays non-monetized).
3. The branch is reviewed as a pull request into `main`.
4. Only then is the live worker updated, at a time you choose.
