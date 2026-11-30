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

Clone the repository on the Windows laptop, then run this in PowerShell from the project folder:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\connect-worker.ps1
```

The script checks FFmpeg, ffprobe, eSpeak NG, and Python on that computer. It asks for the Render `https://` address and `WORKER_TOKEN` in that window. The token is hidden while you type. Both values are written to `.env`, which is gitignored. Do not paste the token or the dashboard token into chat.

If a tool is missing, install the free packages and open a new PowerShell window:

```powershell
winget install --id Gyan.FFmpeg -e
winget install --id eSpeak-NG.eSpeak-NG -e
winget install --id Python.Python.3.12 -e
```

If winget cannot find eSpeak NG, use the Windows installer from https://github.com/espeak-ng/espeak-ng/releases

After the https check succeeds, register the worker once. This is the last manual update step. It creates a Windows sign-in task named `ShortsDeskWorker`, starts one hidden worker, and teaches that worker to download later approved updates from this Shorts Desk repository.

```powershell
git pull
powershell -ExecutionPolicy Bypass -File .\scripts\install-worker-startup.ps1
```

If GitHub asks you to sign in, that prompt is once. Do not paste a token into chat. After the installer finishes, do not run `git pull` for later code updates. The worker fast-forwards `main` only after the GitHub check passes, restarts itself, and restores the previous version if the new one stops immediately. It does not change `.env`, the worker token, YouTube credentials, or files under `data/`. It does not update any other repository.

The installer starts the worker for the current session. Restart Windows once after that and confirm the dashboard shows the laptop worker as running. The checks in this repository do not restart a Windows computer, so that restart is still the confirmation step.

After that, the daily steps are: turn on the laptop, sign in, open the dashboard, and click Start Daily AI Run. The browser can be closed. A second worker is not started. Uploads stay off until the channel is connected and you type `ARM UPLOADS` on Monitor. The website updates itself when `main` passes the GitHub check. No approval click is required for a normal update.

`WORKER_TOKEN` stays in the gitignored `.env`. The worker sends it to the hosted desk. `DASHBOARD_TOKEN` only signs you into the browser, and `TOKEN_SECRET` only signs the session. The startup scripts do not print the token.

To replace the saved worker token without printing it, run this in the project folder:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\update-worker-token.ps1
```

Asterisks hide the value. The command changes only the `WORKER_TOKEN` line in `.env`, checks `https://<service>/api/worker/heartbeat`, and leaves the Render value as it is. When the check succeeds, restart the background worker once:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install-worker-startup.ps1 -Restart
```

## Render

`render.yaml` describes one free web service in Singapore. It deploys `main` only after the GitHub Actions check passes. The check runs typecheck, lint, tests, and the production build. A failed check does not deploy. A normal update does not ask for approval.

The service does not encode video. Start Daily AI Run queues three Shorts. The laptop worker renders them after the browser is closed, and uploads only when the channel is connected and auto-publishing is on.

Environment values generated on Render, and never committed:

- `TOKEN_SECRET`
- `DASHBOARD_TOKEN`
- `WORKER_TOKEN`

Sign in with `DASHBOARD_TOKEN`. Copy `WORKER_TOKEN` into the laptop `.env`. Add the Google OAuth values on Render only when you are ready to connect a channel. Set `YOUTUBE_REDIRECT_URI` to `https://<your-render-host>/api/youtube/oauth/callback`.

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
