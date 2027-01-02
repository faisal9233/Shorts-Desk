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

Sign in with `DASHBOARD_TOKEN`. Copy `WORKER_TOKEN` into the laptop `.env`. Add `GOOGLE_OAUTH_CLIENT_ID` and `GOOGLE_OAUTH_CLIENT_SECRET` on Render (the older names `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` still work) only when you are ready to connect a channel. In Google Cloud, the authorized redirect URI is `https://shorts-desk-k1s9.onrender.com/api/youtube/oauth/callback`.

## YouTube

Create the OAuth client yourself in Google Cloud. The Connect link opens Google's screen. Uploads stay off until you type `ARM UPLOADS` on Monitor. An armed upload is private, marked as synthetic media, and costs 1,600 quota units. Quota exhaustion pauses publishing.

## Facebook Page (kids studio)

The Social tab connects one Facebook Page with Facebook's own login screen. The desk never asks for a Facebook password.

1. At developers.facebook.com, create an app with the Page admin's account ("Manage everything on your Page", or Other then Business). It can stay in Development mode while you are the admin of both the app and the Page.
2. In Facebook Login settings, add the redirect URI `https://shorts-desk-k1s9.onrender.com/api/facebook/oauth/callback`.
3. On Render, add `META_APP_ID` and `META_APP_SECRET` (the older names `FACEBOOK_APP_ID` and `FACEBOOK_APP_SECRET` still work). They are never committed. `FACEBOOK_GRAPH_VERSION` is optional (default `v23.0`).
4. Click Connect Facebook on the Social tab and tick the Page.

The Page token is stored encrypted with `TOKEN_SECRET` and copied to the laptop as `data/facebook-backup.json` on each worker check-in, the same way as the YouTube token, so a Render restart does not lose it. Studio uploads go out only after the video passes the laptop's quality check and uploads are armed with `ARM UPLOADS`. YouTube uploads from the studio are public, Made for Kids, and marked as altered or synthetic content. Google keeps uploads from an unaudited API project private until the project passes YouTube's free API audit.

## Everyday Why (second channel)

Everyday Why is a separate Urdu science channel, not made for kids. It has its own database (`data/why-studio.sqlite`), its own topics and its own runs, and it uploads only to the Everyday Why YouTube channel and Facebook Page.

- On Render, add `DUNYA_KI_SAIR_YOUTUBE_CHANNEL_ID` (starts with `UC`) and `DUNYA_KI_SAIR_FACEBOOK_PAGE_ID`. Optionally add `KIDS_YOUTUBE_CHANNEL_ID`, so the two channels can never be mixed up.
- On the Social tab, click Connect Everyday Why YouTube and pick the Everyday Why channel. Reconnect Facebook once with both Pages ticked.
- Home has two buttons: "1. Start Kids Channel" starts today's Faisal and Bunny video, and "2. Start City Series" starts today's Everyday Why city video. Press the second once the kids video is done.
- Topics are places of the world (7,270 from Natural Earth, Pakistan first with Lahore at #1). A place gets a video only once its documentary script is written in `src/lib/why/places/<name>.json`, with sources. Each sentence is written twice: `ur` in Urdu script for the captions and `hi` in Devanagari for the voice. Photo scenes name Wikimedia Commons searches; the laptop downloads freely licensed photos when it renders and credits each one on screen and in the description. Run `python scripts/build-why-places.py` after editing.
- The laptop makes the video with the Kokoro voice `hf_alpha` (Apache-2.0), Noto Nastaliq Urdu captions (OFL), drawn diagrams and original music. It keeps the files in `data/why-studio/<run>/`.
- A finished video waits for your OK: watch `video.mp4` on the laptop, then press Approve on Home. After the first approval you may tick "Publish by itself".
- `SHORTS_WHY_ENGINE=off` in the laptop `.env` stops Everyday Why on that laptop. The two studios take turns, so only one video renders at a time.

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

## Kids animation

The Kids Desk queues one five-minute garden episode per day from the home button. YouTube upload stays off. The package is saved under `data/kids-episodes` on the machine that renders it, and it includes `render.json` for Blender 5.3. Finished PNGs stay in that episode folder. A second render does not start while one is running, and a stopped render continues from the first missing frame. When the worker starts, `diagnose-kids-host.ps1` checks Blender, FFmpeg, Python, storage, and Windows PowerShell. On any other system every one of those checks stays `not_tested`.

On the Windows laptop, the worker saves the package and starts the render in the background. It can also be run by hand from the Shorts Desk folder:

```powershell
powershell -ExecutionPolicy Bypass -File .\python\shorts_worker\kids\render-episode.ps1 -EpisodeDir .\data\kids-episodes\<episode-id>
```

The script is written for Windows PowerShell 5.1. It refuses a split frame range, does not read `.env`, does not open the Shorts database, and does not upload. Blender 5.3 renders only the missing PNG range. The finished MP4 stays in the episode folder. The dashboard marks the episode complete only after the worker reports matching picture and soundtrack durations from a check that actually ran on Windows.

Prepared lengths are a 2-second opening, 30 seconds, 3 minutes, and 5 minutes. Anything longer is refused. Bunny leads the garden stories. Bunny's mouth uses the Piper phoneme list spread across each spoken line. Pip, Momo, and Lulu are built from `python/shorts_worker/kids/assets.py`.
