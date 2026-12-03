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

After that, the daily steps are: turn on the laptop, sign in, open the dashboard, and click Start Daily AI Run. The browser can be closed. Later worker updates do not need `git pull` or PowerShell. A second worker is not started. Uploads stay off until the channel is connected and you type `ARM UPLOADS` on Monitor. The website updates itself when `main` passes the GitHub check. No approval click is required for a normal update.

`WORKER_TOKEN` stays in the gitignored `.env`. The worker sends it to the hosted desk. `DASHBOARD_TOKEN` only signs you into the browser, and `TOKEN_SECRET` only signs the session.

## Render

`render.yaml` describes one free web service in Singapore. It deploys `main` only after the GitHub Actions check passes. The check runs typecheck, lint, tests, and the production build. A failed check does not deploy. A normal update does not ask for approval.

The service does not encode video. Start Daily AI Run queues the Daily Video Target. The default is 3 and the saved value can be any whole number from 1 to 30, including 15. A target larger than the illustrated lesson list is kept, and the desk says how many it could queue. RESET ALL VIDEOS clears generated records and files after the words RESET VIDEOS. It does not delete YouTube videos, the OAuth token, the channel, or the target. The laptop worker renders them after the browser is closed, and uploads only when the channel is connected and auto-publishing is on. The encrypted YouTube refresh token is stored in the desk database and copied to the laptop database and `data/oauth-backup.json` on each worker check-in. Render's disk is temporary, so a deploy restores the token from that laptop copy when the worker next checks in. `TOKEN_SECRET` on Render must stay the same or the copy cannot be read. The file is not committed. Shutting down the laptop shows the worker as Offline and leaves YouTube Connected. Google can still revoke the refresh token; only then does the page ask you to connect again.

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
