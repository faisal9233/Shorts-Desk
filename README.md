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

On the laptop, install FFmpeg and eSpeak NG. Copy `.env.example` to `.env` and set:

- `DESK_URL` to the Render site address
- `WORKER_TOKEN` to the value Render generated
- `WORKER_LOOP=1` if the process should keep polling

Then:

```bash
npm install
npm run worker
```

The worker pulls one queued note, renders a 1080×1920 Short, and sends the report, thumbnail, and a small preview back to the dashboard. If the laptop is off, the job stays pending. The worker does not upload to YouTube.

Windows Task Scheduler can call `npm run worker` without `WORKER_LOOP` for a single pass.

## Render

`render.yaml` describes one free web service in Singapore. It deploys `main` only after the GitHub Actions check passes. The check runs typecheck, lint, tests, and the production build. A failed check does not deploy.

The service does not encode video. Produce queues a note for the laptop.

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
