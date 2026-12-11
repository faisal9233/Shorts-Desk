# Shorts Desk

Standalone YouTube Shorts desk. It is not part of NexaPilot-AI and does not import that project.

The hosted site is the dashboard. The Windows laptop renders the video with FFmpeg and eSpeak NG. Uploads stay locked until you finish YouTube OAuth and type `ARM UPLOADS`. The desk never asks for a Google password.

Automated checks do not guarantee YouTube approval or monetization. Additional spend is RM 0: no paid API, no paid database, and no paid Render plan.

## What is stored where

The laptop keeps the durable SQLite database and the video files.

Render's free web service has ephemeral storage. It can sleep, and a restart or redeploy can erase the copy held there. The dashboard says this on every page while `SHORTS_RUNTIME=dashboard`. Pending jobs survive only until that restart unless the laptop worker has already picked them up. Queue a job again if the hosted copy was wiped. Do not treat the Render disk as a permanent archive.

There is no free Render disk or database on this plan. A separate hosted database would be a new account, so it is not used.

## Run the dashboard locally

```bash
npm install
npm run dev
```

Open `http://127.0.0.1:4721`. Locally the desk can render on this machine when FFmpeg and eSpeak NG are installed.

```bash
npm test
npm run lint
npm run typecheck
npm run build
```

## Laptop worker

Open Shorts Desk and click **Download installer 9**. Open the downloaded `Install-Shorts-Desk-9.cmd` file. The window starts with `Shorts Desk installer 9`. If Windows asks, choose Keep. Installer 8 left out `src/lib/shorts/self-update.ts`, so the worker still exited. Do not open that file again. A website cannot install a program on Windows without that file being opened.

The file downloads Shorts Desk only from `faisal9233/Shorts-Desk`. It uses the newest `main` commit whose GitHub check passed. It leaves an existing `.env`, worker token, YouTube credentials, and `data` videos in place. It registers `ShortsDeskWorker`, checks that the task is present, starts one worker, and only then says setup finished. It does not change NexaPilot-AI.

The download does not use GitHub CLI or a GitHub login. If this laptop has no `.env` yet, the installer asks for the Render `WORKER_TOKEN` and hides it while you type. It does not print the token.

When the installer finishes, the dashboard should show the laptop worker as Running within two minutes. A later Windows sign-in starts that same task again.

One video, after the studio branch is on the laptop: open the dashboard, enter a topic, and click Create Video. The browser can be closed. The one-time laptop command is `powershell -ExecutionPolicy Bypass -File .\scripts\setup-studio.ps1` from the Shorts Desk folder. It does not replace installer 9, does not read `.env`, and does not upload. The laptop stays on that branch, so a later main update does not replace it until you approve the merge. The hosted site keeps its current button until that publish.

After that, the daily steps are: turn on the laptop, sign in, open the dashboard, and click Start Daily AI Run. The browser can be closed. Later worker updates do not need `git pull` or PowerShell. A second worker is not started. Uploads stay off until the channel is connected and you type `ARM UPLOADS` on Monitor. The website updates itself as soon as `main` is pushed. No approval click is required.

`WORKER_TOKEN` stays in the gitignored `.env`. The worker sends it to the hosted desk. `DASHBOARD_TOKEN` only signs you into the browser, and `TOKEN_SECRET` only signs the session.

## Render

`render.yaml` describes one free web service in Singapore. A push to `main` deploys immediately. The GitHub check still runs typecheck, lint, tests, and the production build, and it does not hold the deploy. A normal update does not ask for approval.

The service does not encode video. Create Video and Start Daily AI Run can queue as many Shorts as you want. There is no daily, weekly, or monthly generation limit. RESET ALL VIDEOS clears generated records and files after the words RESET VIDEOS. It does not delete YouTube videos, the OAuth token, or the channel. The laptop worker renders them after the browser is closed, and uploads only when the channel is connected and auto-publishing is on. The encrypted YouTube refresh token is stored in the desk database and copied to the laptop database and `data/oauth-backup.json` on each worker check-in. Render's disk is temporary, so a deploy restores the token from that laptop copy when the worker next checks in. `TOKEN_SECRET` on Render must stay the same or the copy cannot be read. The file is not committed. Shutting down the laptop shows the worker as Offline and leaves YouTube Connected. Google can still revoke the refresh token; only then does the page ask you to connect again.

Environment values generated on Render, and never committed:

- `TOKEN_SECRET`
- `DASHBOARD_TOKEN`
- `WORKER_TOKEN`

Sign in with `DASHBOARD_TOKEN`. Copy `WORKER_TOKEN` into the laptop `.env`. Add `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` on Render only when you are ready to connect a channel. In Google Cloud, the authorized redirect URI is `https://shorts-desk-k1s9.onrender.com/api/youtube/oauth/callback`.

## YouTube

Create the OAuth client yourself in Google Cloud. The Connect link opens Google's screen. Uploads stay off until you type `ARM UPLOADS` on Monitor. An armed upload is private, marked as synthetic media, and costs 1,600 quota units. Quota exhaustion pauses publishing.

## Windows hardware check

Run this in PowerShell before installing Ollama, Piper, or ComfyUI:

```powershell
Get-ComputerInfo | Select-Object WindowsProductName, WindowsVersion, OsBuildNumber, CsTotalPhysicalMemory
Get-CimInstance Win32_VideoController | Select-Object Name, AdapterRAM, DriverVersion
Get-PSDrive -PSProvider FileSystem | Select-Object Name, @{n='FreeGB';e={[math]::Round($_.Free/1GB,1)}}, @{n='UsedGB';e={[math]::Round(($_.Used)/1GB,1)}}
python --version
node --version
npm --version
git --version
ffmpeg -version
```

FFmpeg and eSpeak NG fit a 16 GB laptop. Large local models stay uninstalled until the GPU and free disk are known.

## Kids animation studio

**START DAILY AI RUN** on the home page queues one original Hindi story episode per day, 5 to 10 minutes long, 1920x1080, 16:9, 24 fps, H.264 video with AAC audio. A second press on the same day does nothing new (one episode per day). YouTube upload stays off.

What happens:

1. **Story (desk).** The first run is the pilot, "The Little Rabbit and the Magical Tree" / "नन्हा खरगोश और जादुई पेड़" (`src/lib/shorts/kids/story-pilot.ts`). After that, `stories.ts` writes a new story each day from the kits in `story-kits.ts` (friendship, kindness, honesty, science, magic, helping, gratitude), never repeating a story used on another day. Every line is Hindi, with speaker, emotion, gestures, movement, and sound cues.
2. **Narration (laptop).** `python/shorts_worker/kids/hindi_voice.py` speaks every line with **Kokoro-82M Hindi** (Apache 2.0, allowed for a monetized channel): `hf_beta` (narrator), `hf_alpha` (Lulu), `hm_psi` (Bunny, the tree) and `hm_omega` (Pip, Momo), pitch-shifted per character and levelled to Piper's loudness. If Kokoro is not installed it uses the Piper Hindi voices `hi_IN-priyamvada-medium` / `hi_IN-pratham-medium` (non-commercial), then espeak-ng Hindi. `KIDS_HINDI_ENGINE=kokoro|piper|espeak` forces one. The English Lessac voice is never used for Hindi.
3. **Timeline, subtitles, music (laptop).** `timeline.py` measures each spoken clip and times the episode from it (never padded; under 5 minutes is refused). It writes `subtitles.srt` and `subtitles.ass` (Hindi, Devanagari). `soundtrack.py` synthesizes original music per mood, ambience per place, and sound effects, then ducks the music under speech.
4. **3D render (laptop).** `studio_scene.py` builds the sets (`studio_sets.py`: garden, forest, river, meadow, magic tree; morning, day, evening, night; rain, stars, fireflies) and the characters (`studio_assets.py`: Bunny with a blue scarf, Pip, Momo with an orange bandana, Lulu with a pink bow). Each frame is posed from `motion.py` (walk, run, hop, fly, sit, turn, wave, point, cheer, clap, nod, think, bow, blinking, emotions, lip sync) and framed by `camera.py` (wide, two-shot, medium, close, tree shots).
5. **Assemble and check (laptop).** `pipeline.py` encodes the MP4 with burned-in Hindi subtitles plus a soft Hindi subtitle track, then checks codec, size, frame rate, frame count, duration, audio sync, black picture, frozen picture, silence, loudness, the voice language, and subtitle count and sync. Results go to `validation.json`. Frames are deleted only after every check passes; an MP4 is never deleted.

The dashboard shows story, scenes, characters, narration, subtitles, music, render, worker, and final video, plus duration, resolution, output path, errors, checks, and history. An episode is marked complete only when a final-quality MP4 passed every check on the Windows laptop.

Run the whole thing by hand on the laptop, from the Shorts Desk folder:

```powershell
$env:PYTHONPATH = "$PWD\python"
py -3 -m shorts_worker.kids.pipeline run .\data\kids-episodes\<episode-id> --quality final
py -3 -m shorts_worker.kids.pipeline status .\data\kids-episodes\<episode-id>
```

Steps can also run one at a time: `prepare`, `render`, `assemble`, `validate`. A stopped render continues from the last finished frame; a live lock stops a second render; Blender is retried twice per chunk; free disk space is checked before rendering. `--quality studio` (three-quarter size, 6 samples, shadows, ambient occlusion and depth of field: about 11 s a frame on a 4-core CPU without a GPU), `--quality draft` (half size) and `--quality preview` (quarter size, no shadows) exist for slower machines; only `final` marks an episode complete.

Look and sound: the friends have velvety fur shading, glossy eyes with coloured irises and two catchlights, smooth silhouettes, cinema depth of field and Khronos PBR Neutral colour. Every Hindi line is paced for its emotion, pitched per character with formants partly preserved (ffmpeg `rubberband`, when the build has it), then put through a broadcast voice chain (EQ, de-esser, compressor, −1 dBFS limiter) and matched to the same speech level.

Laptop setup (once):

- Blender 5.3 (or set `SHORTS_BLENDER`), FFmpeg, Python 3 with `pip install numpy`.
- Kokoro Hindi voice (default): `pip install -r python/requirements.txt` installs `kokoro-onnx`; set `KIDS_KOKORO_DOWNLOAD=1` before starting the worker once and it downloads the quantized model and four Hindi voices (about 94 MB, revision-pinned, size and SHA-256 checked) to `data\voices\kokoro`. `KIDS_KOKORO_DIR` points elsewhere. **Licence: Apache 2.0, commercial use allowed.** Files that fail the checksum are ignored.
- Piper Hindi voices (optional): set `KIDS_HINDI_VOICE_DOWNLOAD=1` before starting the worker once, and it downloads both voices (about 64 MB each) to `data\voices`, checking size and SHA-256. They are not downloaded without that setting. **Licence: CC BY-NC-SA 4.0, non-commercial.** Used only when Kokoro is missing or `KIDS_HINDI_ENGINE=piper`.
- Optional: `KIDS_RENDER_WINDOW=07-10` starts new kids renders only between 7 and 10 AM Malaysia time. A running render is never stopped.
- Monetized channel: set `KIDS_COMMERCIAL_USE=1`. Narration then refuses any voice whose licence is not recorded as allowing commercial use (Kokoro passes; the two Piper voices are refused), validation fails an episode made with one, and eSpeak NG is used only if you also set `KIDS_HINDI_ENGINE=espeak`.

`diagnose-kids-host.ps1` checks Blender, FFmpeg, Python with numpy and the studio modules, the Hindi voice, storage, and PowerShell. On any other system every check stays `not_tested`.

`preflight-kids-windows.ps1` goes further for a full-quality render: Blender 5.3+, FFmpeg with libx264/AAC/libass, Python 3.10+, a spoken Hindi test sentence kept as a WAV, the voice licence, disk space, and three single 1920x1080 test frames with an estimate for the whole episode. It writes only to `%TEMP%`. The safe way to bring this branch into a recovery copy and run a full-quality pilot there is in [docs/kids-studio-windows.md](docs/kids-studio-windows.md).

Camera and acting rules are checked without rendering: validation runs `framing_report` over the whole episode (speakers face the camera or their listener, heads and ears stay in frame, nobody is cut in half at the edge of the picture).

The older garden stages (2-second preview, 30 seconds, 3 minutes, 5 minutes, using `friends_scene.py` and `render-episode.ps1`) still work as before.
