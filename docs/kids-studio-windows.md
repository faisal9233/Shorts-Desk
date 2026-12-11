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
python -m pip install -r python\requirements.txt
```

`python\requirements.txt` includes `kokoro-onnx==0.6.1` (the Kokoro Hindi voice; it brings
`onnxruntime`, `phonemizer` and `espeakng-loader`, which ships its own eSpeak NG library for
Windows). Add `piper-tts` only if you also want the non-commercial Piper voices; 1.4 or newer is
imported as `piper_tts`, and the studio supports both names. The pip wheels resolve for Windows
x64 on Python 3.10 to 3.13; running Kokoro on Windows has **not** been tested yet.
Node packages are only needed for the dashboard: `npm ci` inside the recovery copy.

## 3. Tools (all free)

- **Blender 5.3** for Windows from blender.org. If it is not in
  `C:\Program Files\Blender Foundation\Blender 5.3\`, set `$env:SHORTS_BLENDER` to `blender.exe`.
- **FFmpeg** full build on PATH (gyan.dev "full" or BtbN "gpl"): it needs `libx264`, `aac` and
  the `ass` subtitle filter. The preflight checks all three.

## 4. Hindi voices

### Kokoro (default; Apache 2.0, allowed on a monetized channel)

Five files, about 94 MB in all, pinned to revision `1939ad2a8e416c0acfeecc08a694d14ef25f2231`
of `onnx-community/Kokoro-82M-v1.0-ONNX`. Either set `$env:KIDS_KOKORO_DOWNLOAD = "1"` once
before the worker starts (it downloads, checks size and SHA-256, and only then keeps each file),
or download by hand into the recovery copy:

```powershell
New-Item -ItemType Directory -Force data\voices\kokoro | Out-Null
$base = "https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/1939ad2a8e416c0acfeecc08a694d14ef25f2231"
Invoke-WebRequest "$base/onnx/model_quantized.onnx" -OutFile data\voices\kokoro\model_quantized.onnx
foreach ($v in "hf_alpha", "hf_beta", "hm_omega", "hm_psi") {
  Invoke-WebRequest "$base/voices/$v.bin" -OutFile "data\voices\kokoro\$v.bin"
}
Get-FileHash data\voices\kokoro\* | Format-Table Hash, Path
```

Expected SHA-256 (any mismatch: delete the file; the studio ignores files that do not match):

| File | SHA-256 |
| --- | --- |
| model_quantized.onnx | FBAE9257E1E05FFC727E951EF9B9C98418E6D79F1C9B6B13BD59F5C9028A1478 |
| hf_alpha.bin | 040BE6A4425411CC01FDA5FD06693C76BFA78572632852BC8CDA9C99232FFB56 |
| hf_beta.bin | CD83AE0BB9B2E4E4FB92B4973BD8D1822CA0036D3C498BF4FC89AA8E33917CC7 |
| hm_omega.bin | B02D9222D9ED00CE26B302173A862C2C93F96CC40B5C422B8D14910B9FF34137 |
| hm_psi.bin | 644DAF88BA8AEB7BD08950BBDCD4453BB280864E49DC4DF93FABC6BE32E03F37 |

Voices: narrator `hf_beta`, Lulu `hf_alpha`, Bunny and the tree `hm_psi`, Pip and Momo `hm_omega`,
each with the character's pitch shift. Another folder can be used with `$env:KIDS_KOKORO_DIR`.
For a monetized channel also set `$env:KIDS_COMMERCIAL_USE = "1"`.

### Piper (optional; CC BY-NC-SA 4.0, private tests only)

The Piper Hindi voices are **not for a monetized channel**. They are used only if Kokoro is
missing or `$env:KIDS_HINDI_ENGINE = "piper"` is set, and commercial mode refuses them. Download
(about 64 MB each) only if you approve that use:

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

## 5. Preflight (renders three single frames, not an episode)

```powershell
powershell -ExecutionPolicy Bypass -File python\shorts_worker\kids\preflight-kids-windows.ps1
```

It checks Blender 5.3+, FFmpeg, Python and numpy, speaks one Hindi sentence with the chosen voice, Kokoro first (and keeps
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
2. Kokoro Hindi (chosen and integrated) is installed on the laptop, passes the preflight there, and
   the final pilot's narration is approved by ear.
3. The branch is reviewed as a pull request into `main`.
4. Only then is the live worker updated, at a time you choose.
