# Shorts Desk

A local YouTube Shorts pilot for one channel and three videos a day. It writes scripts from your own notes, speaks them with espeak-ng, draws original frames with FFmpeg, and keeps the file in a publishing queue. It does not upload anything until you finish YouTube OAuth and explicitly arm uploads.

Automated checks do not guarantee YouTube approval or monetization.

This workspace could not push to the private GitHub repository `faisal9233/NexaPilot-AI`. That repository's `main` branch was not modified. NexaPilot already renders product Shorts and can upload through the YouTube Data API. This desk is a separate local production system with the same RM 0 rules: no paid APIs, no Google password, no new database subscription.

## Run it

```bash
npm install
python3 -m venv python/.venv
python/.venv/bin/pip install -r python/requirements.txt
npm run dev
```

Open the desk at `http://127.0.0.1:4721`.

The render worker uses system `python3`, `ffmpeg`, `ffprobe`, and `espeak-ng`. The virtualenv is only for the optional FastAPI listener and the Python tests.

```bash
npm test
npm run test:python
npm run lint
npm run typecheck
npm run build
```

On Windows, install FFmpeg and eSpeak NG, then use `py -3 -m venv python\.venv` and `python\.venv\Scripts\pip install -r python\requirements.txt`.

## Make a Short

1. Open Produce.
2. Keep the pilot channel selected.
3. Write a specific topic and at least 40 characters of something you observed or read.
4. Render. The file is a private 1080×1920 MP4 with burned-in scene text, an SRT sidecar, and a thumbnail.
5. Read the quality report. A failure stays out of the uploader until you correct it and recheck.
6. Run the publishing gate. With uploads locked, the video becomes Paused and stays in the queue.

The scheduler does not invent topics. Queue a note, then run **Run due local job** on Monitor, or call `npm run worker` while the machine is awake.

## YouTube

Create a free Google Cloud OAuth client yourself. Put the id, secret, and redirect URI in `.env`. Use `.env.example` as the list. The Connect link sends you to Google. This app never asks for your Google password.

Uploads stay off until you type `ARM UPLOADS` on Monitor. An armed upload is private, declares synthetic media, and costs 1,600 YouTube quota units. If the quota response says the quota is exhausted, publishing pauses.

## Windows hardware check

This cloud machine is not your laptop. Run this in PowerShell before installing Ollama, Piper, or ComfyUI:

```powershell
Get-ComputerInfo | Select-Object WindowsProductName, WindowsVersion, OsBuildNumber, CsTotalPhysicalMemory
Get-CimInstance Win32_VideoController | Select-Object Name, AdapterRAM, DriverVersion
Get-PSDrive -PSProvider FileSystem | Select-Object Name, @{n='FreeGB';e={[math]::Round($_.Free/1GB,1)}}, @{n='UsedGB';e={[math]::Round(($_.Used)/1GB,1)}}
python --version
node --version
npm --version
git --version
ffmpeg -version
ollama --version
```

Do not pull a large model until that output shows enough free disk and a GPU you are willing to use. 16 GB of RAM without a known GPU is enough for this FFmpeg and espeak-ng path. It is tight for ComfyUI or a large Ollama model beside video encoding.

## What is installed here

Selected and used: FFmpeg, ffprobe, espeak-ng, Node.js SQLite, Next.js, and a Python renderer.

Not installed: Ollama, Piper, Remotion, and ComfyUI. Reasons are on the Tools page.

## License notes

FFmpeg is called as a system program and is not redistributed. espeak-ng is GPL-3.0; the spoken audio is not treated as a copy of that program. Frames are generated on the machine. There is no music bed and no stock footage. Confirm Piper voice licenses and ComfyUI model licenses before using either.
