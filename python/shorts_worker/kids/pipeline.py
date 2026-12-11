"""Kids studio pipeline: Hindi story -> narration -> soundtrack -> Blender -> MP4 -> checks.

  python -m shorts_worker.kids.pipeline run <episode-folder> [--quality final|draft]
  python -m shorts_worker.kids.pipeline prepare|render|assemble|validate|status <episode-folder>

The episode folder holds episode.json (written by the desk, with the Hindi
story) and render.json. Every step can be repeated: narration clips, frames,
and the soundtrack are reused when nothing changed, and an interrupted render
continues from the last finished frame. Nothing is uploaded, nothing is read
from .env, and an MP4 is never deleted. Frames are removed only after the MP4
passes every check.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

_PACKAGE_ROOT = Path(__file__).resolve().parents[2]
if str(_PACKAGE_ROOT) not in sys.path:
    sys.path.insert(0, str(_PACKAGE_ROOT))

from shorts_worker.kids import hindi_voice
from shorts_worker.kids.camera import framing_report
from shorts_worker.kids.jobs import claim_render, release_render, write_progress
from shorts_worker.kids.resume import completed_frames, missing_ranges

STAGES = ("story", "narration", "subtitles", "music", "render", "assemble", "validate")
STATUS_FILE = "studio-status.json"
VALIDATION_FILE = "validation.json"
WIDTH, HEIGHT, FPS = 1920, 1080, 24
MIN_SECONDS, MAX_SECONDS = 300.0, 600.0
CHUNK = 240
RETRIES = 2
# A finished 1080p frame is about 0.5-1 MB; leave room for frames, MP4 and audio.
BYTES_PER_FRAME = {"final": 1_200_000, "studio": 1_300_000, "draft": 400_000, "preview": 150_000}
QUALITIES = ("final", "studio", "draft", "preview")
DISK_RESERVE = 2 * 1024**3
DEVANAGARI = re.compile(r"[\u0900-\u097F]")
SCENE_SCRIPT = Path(__file__).resolve().parent / "studio_scene.py"
WINDOWS_BLENDER = Path(r"C:\Program Files\Blender Foundation")


class StudioError(RuntimeError):
    def __init__(self, stage: str, message: str):
        super().__init__(message)
        self.stage = stage


def say(message: str) -> None:
    print(message, flush=True)


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ---------------------------------------------------------------- status


def read_status(folder: Path) -> dict:
    path = folder / STATUS_FILE
    if path.is_file():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return {"stages": {name: {"status": "pending"} for name in STAGES}, "upload": False}


def set_stage(folder: Path, stage: str, status: str, detail: str = "", **extra) -> dict:
    data = read_status(folder)
    data.setdefault("stages", {})
    entry = {"status": status, "at": now()}
    if detail:
        entry["detail"] = detail
    data["stages"][stage] = entry
    data.update(extra)
    data["upload"] = False
    if status == "failed":
        data["error"] = {"stage": stage, "message": detail, "at": now()}
    elif data.get("error", {}).get("stage") == stage:
        data.pop("error", None)
    tmp = folder / (STATUS_FILE + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, folder / STATUS_FILE)
    return data


def load_episode(folder: Path) -> dict:
    path = folder / "episode.json"
    if not path.is_file():
        raise StudioError("story", "episode.json is missing. Nothing was made.")
    episode = json.loads(path.read_text(encoding="utf-8"))
    if episode.get("upload") is True:
        raise StudioError("story", "YouTube upload is off. Nothing was made.")
    story = episode.get("story")
    if not isinstance(story, dict) or not story.get("scenes"):
        raise StudioError("story", "episode.json has no Hindi story. Nothing was made.")
    if story.get("language") != "hi":
        raise StudioError("story", "The story is not marked as Hindi. Nothing was made.")
    return episode


def load_manifest(folder: Path) -> dict:
    path = folder / "render.json"
    manifest = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    if manifest.get("upload") is True:
        raise StudioError("render", "YouTube upload is off. Nothing was rendered.")
    return manifest


def load_timeline(folder: Path) -> dict:
    path = folder / "timeline.json"
    if not path.is_file():
        raise StudioError("narration", "timeline.json is missing. Run the prepare step first.")
    return json.loads(path.read_text(encoding="utf-8"))


def output_path(folder: Path, manifest: dict) -> Path:
    name = str(manifest.get("output") or "episode.mp4")
    if "/" in name or "\\" in name or not name.endswith(".mp4"):
        raise StudioError("assemble", f"Refusing output name {name}.")
    return folder / name


# ---------------------------------------------------------------- prepare


def find_font() -> Path | None:
    candidates = [
        Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / "Nirmala.ttc",
        Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / "Nirmala.ttf",
        Path("/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf"),
        Path("/usr/share/fonts/opentype/noto/NotoSansDevanagari-Regular.ttf"),
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def prepare(folder: Path) -> dict:
    """Narrate the story, write the timeline and subtitles, and mix the soundtrack."""
    from shorts_worker.kids import hindi_voice, soundtrack, timeline as timeline_mod

    episode = load_episode(folder)
    story = episode["story"]
    lines = sum(len(scene["lines"]) for scene in story["scenes"])
    set_stage(folder, "story", "done", f"{story.get('titleHi', '')}: {len(story['scenes'])} scenes, {lines} lines", title=story.get("titleEn"), titleHi=story.get("titleHi"))
    set_stage(folder, "narration", "running", "Speaking the Hindi lines")
    try:
        plan = hindi_voice.plan_voices()
    except RuntimeError as exc:
        set_stage(folder, "narration", "failed", str(exc))
        raise StudioError("narration", str(exc)) from exc

    def tick(done: int, total: int) -> None:
        if done % 10 == 0 or done == total:
            set_stage(folder, "narration", "running", f"{done}/{total} lines spoken")

    try:
        timeline = timeline_mod.narrate(episode, folder, plan, tick)
    except RuntimeError as exc:
        set_stage(folder, "narration", "failed", str(exc))
        raise StudioError("narration", str(exc)) from exc
    voice = timeline["voice"]
    set_stage(folder, "narration", "done", f"{voice['engine']} Hindi, {timeline['seconds']:.1f} s", voice=voice, seconds=timeline["seconds"], frames=timeline["frames"])
    cues = timeline_mod.subtitle_cues(timeline)
    font = find_font()
    if font is not None:
        fonts = folder / "fonts"
        fonts.mkdir(exist_ok=True)
        if not (fonts / font.name).is_file():
            shutil.copy2(font, fonts / font.name)
    set_stage(folder, "subtitles", "done", f"{len(cues)} Hindi cues" + ("" if font else " (no Devanagari font found for burned subtitles)"))
    set_stage(folder, "music", "running", "Mixing music, ambience, and effects")
    try:
        mix = soundtrack.build_soundtrack(timeline, folder)
    except (RuntimeError, OSError) as exc:
        set_stage(folder, "music", "failed", str(exc))
        raise StudioError("music", str(exc)) from exc
    set_stage(folder, "music", "done", f"{mix['seconds']:.1f} s, {mix['effects']} sound effects")
    return {"timeline": timeline, "mix": mix}


# ---------------------------------------------------------------- render


def parse_blender_version(text: str) -> tuple[int, int] | None:
    match = re.search(r"Blender\s+(\d+)\.(\d+)", text or "")
    return (int(match.group(1)), int(match.group(2))) if match else None


def blender_candidates(manifest: dict) -> list[str]:
    found: list[str] = []
    for value in (os.environ.get("SHORTS_BLENDER"), manifest.get("blender")):
        if value:
            found.append(str(value))
    on_path = shutil.which("blender")
    if on_path:
        found.append(on_path)
    if WINDOWS_BLENDER.is_dir():
        for folder in sorted(WINDOWS_BLENDER.glob("Blender *"), reverse=True):
            found.append(str(folder / "blender.exe"))
    return found


def find_blender(manifest: dict) -> tuple[str, str]:
    for candidate in blender_candidates(manifest):
        if not Path(candidate).is_file():
            continue
        result = subprocess.run([candidate, "--version"], capture_output=True, text=True, check=False, timeout=120)
        version = parse_blender_version(result.stdout)
        if version and version >= (5, 3):
            return candidate, f"{version[0]}.{version[1]}"
    raise StudioError("render", "Blender 5.3 or newer was not found. Set SHORTS_BLENDER or install Blender 5.3. Nothing was rendered.")


def chunk_ranges(timeline: dict, pending: list[tuple[int, int]], size: int = CHUNK) -> list[tuple[int, int]]:
    """Split missing frames into chunks that never cross a scene change."""
    cuts = sorted({int(scene["startFrame"]) for scene in timeline["scenes"]})
    chunks: list[tuple[int, int]] = []
    for start, end in pending:
        cursor = start
        while cursor <= end:
            next_cut = next((cut for cut in cuts if cut > cursor), end + 1)
            stop = min(end, cursor + size - 1, next_cut - 1)
            chunks.append((cursor, stop))
            cursor = stop + 1
    return chunks


def check_disk(folder: Path, frames_left: int, quality: str) -> dict:
    usage = shutil.disk_usage(folder)
    need = frames_left * BYTES_PER_FRAME[quality] + DISK_RESERVE
    if usage.free < need:
        raise StudioError("render", f"Only {usage.free / 1024**3:.1f} GB free; this render needs about {need / 1024**3:.1f} GB. Nothing was rendered.")
    return {"freeGb": round(usage.free / 1024**3, 1), "needGb": round(need / 1024**3, 1)}


def frames_quality(frames: Path) -> str | None:
    marker = frames / "quality.txt"
    return marker.read_text(encoding="utf-8").strip() if marker.is_file() else None


def render(folder: Path, quality: str = "final", chunk: int = CHUNK, limit: int | None = None) -> dict:
    timeline = load_timeline(folder)
    manifest = load_manifest(folder)
    total = int(timeline["frames"])
    frames = folder / "frames"
    existing = frames_quality(frames)
    if existing and existing != quality and completed_frames(frames, total):
        raise StudioError("render", f"The frame folder holds {existing} frames. Finish that render or remove the frames before rendering {quality}.")
    pending = missing_ranges(completed_frames(frames, total), total)
    if not pending:
        set_stage(folder, "render", "done", f"{total} frames ready ({quality})", quality=quality)
        return {"rendered": 0, "frames": total, "quality": quality}
    left = sum(end - start + 1 for start, end in pending)
    disk = check_disk(folder, left, quality)
    blender, version = find_blender(manifest)
    claim_render(folder)
    began = time.monotonic()
    try:
        set_stage(folder, "render", "running", f"{total - left}/{total} frames, Blender {version}", quality=quality, blender=version, disk=disk)
        chunks = chunk_ranges(timeline, pending, chunk)
        if limit is not None:
            chunks = chunks[:limit]
        for start, end in chunks:
            command = [blender, "--background", "--factory-startup", "--python", str(SCENE_SCRIPT), "--", "--spec", str(folder / "timeline.json"), "--frames-dir", str(frames), "--start", str(start), "--end", str(end), "--quality", quality]
            for attempt in range(1, RETRIES + 2):
                say(f"Studio render: frames {start}-{end} (try {attempt})")
                result = subprocess.run(command, capture_output=True, text=True, check=False, env={**os.environ, "PYTHONPATH": str(_PACKAGE_ROOT)})
                if result.returncode == 0 and not missing_ranges(completed_frames(frames, end), end, start, end):
                    break
                tail = "\n".join((result.stdout + result.stderr).strip().splitlines()[-8:])
                say(f"Studio render: frames {start}-{end} failed: {tail}")
                if attempt > RETRIES:
                    detail = f"Blender stopped at frames {start}-{end} after {attempt} tries. Finished frames were kept; the next run continues from there."
                    set_stage(folder, "render", "failed", detail)
                    write_progress(folder, len(completed_frames(frames, total)), total, "interrupted")
                    raise StudioError("render", detail + "\n" + tail)
            done = len(completed_frames(frames, total))
            set_stage(folder, "render", "running", f"{done}/{total} frames, Blender {version}")
    finally:
        release_render(folder)
    done = len(completed_frames(frames, total))
    elapsed = time.monotonic() - began
    if done == total:
        set_stage(folder, "render", "done", f"{total} frames ({quality}) in {elapsed / 60:.1f} min")
    return {"rendered": done, "frames": total, "quality": quality, "minutes": round(elapsed / 60, 1)}


# ---------------------------------------------------------------- assemble


def assemble_command(timeline: dict, quality: str, output_name: str, burn: bool) -> list[str]:
    frames = int(timeline["frames"])
    fps = int(timeline["fps"])
    filters = []
    if quality != "final":
        # draft and preview frames are smaller; scale up before burning the subtitles
        filters.append(f"scale={WIDTH}:{HEIGHT}:flags=lanczos")
    if burn:
        filters.append("ass=subtitles.ass:fontsdir=fonts")
    filters.append("format=yuv420p")
    return [
        "ffmpeg", "-y", "-v", "error",
        "-framerate", str(fps), "-start_number", "1", "-i", "frames/frame_%04d.png",
        "-i", "episode-audio.wav",
        "-f", "srt", "-i", "subtitles.srt",
        "-map", "0:v:0", "-map", "1:a:0", "-map", "2:s:0",
        "-frames:v", str(frames),
        "-vf", ",".join(filters),
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-profile:v", "high", "-r", str(fps),
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
        "-c:s", "mov_text", "-metadata:s:s:0", "language=hin", "-metadata:s:a:0", "language=hin",
        "-t", f"{frames / fps:.4f}",
        "-movflags", "+faststart",
        output_name,
    ]


def assemble(folder: Path) -> dict:
    timeline = load_timeline(folder)
    manifest = load_manifest(folder)
    total = int(timeline["frames"])
    frames = folder / "frames"
    if missing_ranges(completed_frames(frames, total), total):
        raise StudioError("assemble", "Frames are still missing. The MP4 was not written.")
    for needed in ("episode-audio.wav", "subtitles.srt", "subtitles.ass"):
        if not (folder / needed).is_file():
            raise StudioError("assemble", f"{needed} is missing. The MP4 was not written.")
    quality = frames_quality(frames) or "final"
    final = output_path(folder, manifest)
    partial = final.with_name(final.stem + ".part.mp4")
    set_stage(folder, "assemble", "running", "Encoding H.264 + AAC with Hindi subtitles")
    burn = (folder / "fonts").is_dir() and any((folder / "fonts").iterdir())
    command = assemble_command(timeline, quality, partial.name, burn)
    result = subprocess.run(command, cwd=folder, capture_output=True, text=True, check=False)
    if result.returncode != 0 or not partial.is_file():
        detail = (result.stderr or "").strip()[-600:] or "FFmpeg did not write the MP4."
        partial.unlink(missing_ok=True)
        set_stage(folder, "assemble", "failed", detail)
        raise StudioError("assemble", detail)
    if final.is_file():
        # Keep the earlier MP4 instead of overwriting it.
        final.replace(final.with_name(f"{final.stem}.previous-{int(time.time())}.mp4"))
    os.replace(partial, final)
    size = final.stat().st_size
    set_stage(folder, "assemble", "done", f"{final.name}, {size / 1024**2:.1f} MB", output=str(final.resolve()), burnedSubtitles=burn, quality=quality)
    return {"output": str(final), "bytes": size, "burnedSubtitles": burn, "quality": quality}


# ---------------------------------------------------------------- validate


def probe(path: Path) -> dict:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-count_packets", "-print_format", "json", "-show_streams", "-show_format", str(path)],
        capture_output=True, text=True, check=False,
    )
    if result.returncode != 0:
        raise StudioError("validate", "ffprobe could not read the MP4.")
    return json.loads(result.stdout)


def _rate(value: str) -> float:
    if "/" in str(value):
        top, bottom = str(value).split("/", 1)
        return float(top) / float(bottom) if float(bottom) else 0.0
    return float(value or 0)


def check_probe(info: dict, frames: int, fps: int) -> list[dict]:
    checks: list[dict] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    streams = info.get("streams") or []
    video = [s for s in streams if s.get("codec_type") == "video"]
    audio = [s for s in streams if s.get("codec_type") == "audio"]
    subs = [s for s in streams if s.get("codec_type") == "subtitle"]
    add("one video stream", len(video) == 1, f"{len(video)} video streams")
    add("one audio stream", len(audio) == 1, f"{len(audio)} audio streams")
    add("hindi subtitle track", len(subs) == 1, f"{len(subs)} subtitle streams")
    duration = float((info.get("format") or {}).get("duration") or 0)
    expected = frames / fps
    seconds_ok = MIN_SECONDS <= duration <= MAX_SECONDS
    add("length 5-10 minutes", seconds_ok, f"{duration:.2f} s ({duration / 60:.2f} min)")
    add("container duration", abs(duration - expected) <= 0.15, f"{duration:.3f} s, timeline {expected:.3f} s")
    if video:
        v = video[0]
        add("codec h264", v.get("codec_name") == "h264", str(v.get("codec_name")))
        add("1920x1080", (int(v.get("width") or 0), int(v.get("height") or 0)) == (WIDTH, HEIGHT), f"{v.get('width')}x{v.get('height')}")
        ratio = int(v.get("width") or 0) * 9 == int(v.get("height") or 0) * 16
        add("16:9", ratio, str(v.get("display_aspect_ratio") or ""))
        rate = _rate(v.get("avg_frame_rate") or v.get("r_frame_rate") or "0")
        add("24 fps", abs(rate - fps) < 0.01, f"{rate:g} fps")
        counted = v.get("nb_read_packets") or v.get("nb_frames")
        add("frame count", counted not in (None, "N/A") and int(counted) == frames, f"{counted} frames, expected {frames}")
        add("pixel format yuv420p", v.get("pix_fmt") == "yuv420p", str(v.get("pix_fmt")))
    if audio:
        a = audio[0]
        add("codec aac", a.get("codec_name") == "aac", str(a.get("codec_name")))
        adur = float(a.get("duration") or 0)
        add("audio matches picture", abs(adur - expected) <= 0.2, f"audio {adur:.3f} s")
    return checks


def detect(folder: Path, video: Path) -> dict:
    """Black picture and long silence, measured by FFmpeg on the finished MP4."""
    black = subprocess.run(
        ["ffmpeg", "-v", "info", "-nostats", "-i", str(video), "-an", "-sn", "-vf", "scale=320:-2,blackdetect=d=1.0:pix_th=0.06", "-f", "null", "-"],
        capture_output=True, text=True, check=False,
    )
    blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", black.stderr)
    silence = subprocess.run(
        ["ffmpeg", "-v", "info", "-nostats", "-i", str(video), "-vn", "-sn", "-af", "silencedetect=noise=-50dB:d=4", "-f", "null", "-"],
        capture_output=True, text=True, check=False,
    )
    silences = re.findall(r"silence_start: ([\d.]+)", silence.stderr)
    # Burned subtitles change the picture, so look for a frozen animation in the
    # rendered frames when they are still there, and in the MP4 otherwise.
    frames = folder / "frames"
    source = ["-framerate", str(FPS), "-start_number", "1", "-i", str(frames / "frame_%04d.png")] if (frames / "frame_0001.png").is_file() else ["-i", str(video)]
    frozen = subprocess.run(
        ["ffmpeg", "-v", "info", "-nostats", *source, "-an", "-sn", "-vf", "scale=320:-2,freezedetect=n=0.0005:d=10", "-f", "null", "-"],
        capture_output=True, text=True, check=False,
    )
    freezes = re.findall(r"freeze_start: ([\d.]+)", frozen.stderr)
    level = subprocess.run(
        ["ffmpeg", "-v", "info", "-nostats", "-i", str(video), "-vn", "-sn", "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True, text=True, check=False,
    )
    mean = re.search(r"mean_volume: (-?[\d.]+) dB", level.stderr)
    return {
        "black": [[float(a), float(b)] for a, b in blacks],
        "silences": [float(value) for value in silences],
        "frozen": [float(value) for value in freezes],
        "meanVolume": float(mean.group(1)) if mean else None,
    }


def check_voice_license(voice: dict) -> dict:
    """Recheck the licence from the model names, not from a stored flag."""
    engine = voice.get("engine")
    models = list((voice.get("models") or {}).values())
    if engine == "espeak":
        cleared, detail = True, hindi_voice.ESPEAK_LICENSE
    else:
        records = [hindi_voice.voice_license(name) for name in models]
        cleared = bool(records) and all(record["commercial"] for record in records)
        detail = "; ".join(sorted({record["license"] for record in records})) or "no voice recorded"
    if hindi_voice.commercial_mode():
        return {"name": "voice licence allows monetized use", "ok": cleared, "detail": detail}
    return {"name": "voice licence recorded", "ok": bool(engine), "detail": detail + ("" if cleared else " - not for a monetized channel")}


def check_framing(timeline: dict) -> list[dict]:
    """Static camera check over the whole episode (no rendering needed)."""
    report = framing_report(timeline)
    samples = max(1, report["samples"])
    shots = ", ".join(f"{item['start']}s {'/'.join(item['issues'])}" for item in report["problemShots"][:4])
    return [
        {"name": "speakers face camera or listener", "ok": report["speakerTurnedAway"] == 0, "detail": f"{report['speakerTurnedAway']} of {report['speakerLines']} spoken lines turned away"},
        {"name": "subjects inside the frame", "ok": report["subjectCut"] <= samples * 0.02 and report["subjectTooBig"] <= samples * 0.02, "detail": f"{report['subjectCut']} cut, {report['subjectTooBig']} too big in {samples} samples" + (f"; {shots}" if shots else "")},
        {"name": "no friend cut in half at the edge", "ok": report["bystanderCut"] <= samples * 0.05, "detail": f"{report['bystanderCut']} of {samples} samples"},
    ]


def check_subtitles(folder: Path, timeline: dict) -> list[dict]:
    from shorts_worker.kids.timeline import subtitle_cues

    checks: list[dict] = []
    text = (folder / "subtitles.srt").read_text(encoding="utf-8") if (folder / "subtitles.srt").is_file() else ""
    blocks = [block for block in re.split(r"\n\s*\n", text.strip()) if block.strip()]
    lines = [line for scene in timeline["scenes"] for line in scene["lines"]]
    cues = subtitle_cues(timeline)
    checks.append({"name": "subtitle cue per line", "ok": len(blocks) == len(cues) == len(lines), "detail": f"{len(blocks)} cues, {len(lines)} lines"})
    hindi = sum(1 for block in blocks if DEVANAGARI.search(block))
    checks.append({"name": "subtitles in Devanagari", "ok": hindi == len(blocks) and hindi > 0, "detail": f"{hindi}/{len(blocks)} cues in Hindi script"})
    drift = max((abs(float(cue["start"]) - float(line["start"])) for cue, line in zip(cues, lines)), default=0.0)
    checks.append({"name": "subtitles in sync with speech", "ok": drift <= 0.05, "detail": f"largest offset {drift * 1000:.0f} ms"})
    late = [cue for cue in cues if float(cue["end"]) > float(timeline["seconds"]) + 0.01]
    checks.append({"name": "subtitles inside the episode", "ok": not late, "detail": f"{len(late)} cues past the end"})
    return checks


def validate(folder: Path) -> dict:
    timeline = load_timeline(folder)
    manifest = load_manifest(folder)
    video = output_path(folder, manifest)
    set_stage(folder, "validate", "running", "Checking the MP4")
    if not video.is_file():
        set_stage(folder, "validate", "failed", "The MP4 is missing.")
        raise StudioError("validate", "The MP4 is missing.")
    frames = int(timeline["frames"])
    fps = int(timeline["fps"])
    checks = check_probe(probe(video), frames, fps)
    found = detect(folder, video)
    checks.append({"name": "no black picture", "ok": not found["black"], "detail": f"{len(found['black'])} black stretches of 1 s or more"})
    checks.append({"name": "picture keeps moving", "ok": not found["frozen"], "detail": f"{len(found['frozen'])} frozen stretches of 10 s or more"})
    checks.append({"name": "no long silence", "ok": not found["silences"], "detail": f"{len(found['silences'])} silences of 4 s or more"})
    checks.append({"name": "audible soundtrack", "ok": found["meanVolume"] is not None and found["meanVolume"] > -35, "detail": f"mean {found['meanVolume']} dB"})
    voice = timeline.get("voice") or {}
    checks.append({"name": "Hindi narration voice", "ok": voice.get("language") == "hi" and voice.get("engine") in ("kokoro", "piper", "espeak"), "detail": f"{voice.get('engine')}: {', '.join((voice.get('models') or {}).values()) or 'espeak-ng hi'}"})
    checks.append(check_voice_license(voice))
    checks.extend(check_subtitles(folder, timeline))
    checks.extend(check_framing(timeline))
    ok = all(check["ok"] for check in checks)
    report = {
        "ok": ok,
        "checkedAt": now(),
        "output": str(video.resolve()),
        "bytes": video.stat().st_size,
        "seconds": round(frames / fps, 3),
        "frames": frames,
        "fps": fps,
        "width": WIDTH,
        "height": HEIGHT,
        "quality": frames_quality(folder / "frames") or read_status(folder).get("quality") or "final",
        "voice": voice,
        "checks": checks,
        "upload": False,
    }
    (folder / VALIDATION_FILE).write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    failed = [check["name"] for check in checks if not check["ok"]]
    if ok:
        set_stage(folder, "validate", "done", f"{len(checks)} checks passed", output=report["output"])
        write_progress(folder, frames, frames, "complete")
    else:
        set_stage(folder, "validate", "failed", "Failed: " + ", ".join(failed))
    return report


def cleanup_frames(folder: Path) -> int:
    """Remove PNG frames after a passing check. MP4s and audio are never touched."""
    report_path = folder / VALIDATION_FILE
    if not report_path.is_file() or not json.loads(report_path.read_text(encoding="utf-8")).get("ok"):
        return 0
    frames = folder / "frames"
    removed = 0
    if frames.is_dir():
        for item in frames.iterdir():
            if item.suffix.lower() == ".png" or item.name == "quality.txt":
                item.unlink()
                removed += 1
        if not any(frames.iterdir()):
            frames.rmdir()
    return removed


# ---------------------------------------------------------------- run


def run(folder: Path, quality: str = "final", keep_frames: bool = False) -> dict:
    folder = folder.resolve()
    status = read_status(folder)
    report_path = folder / VALIDATION_FILE
    if report_path.is_file() and json.loads(report_path.read_text(encoding="utf-8")).get("ok"):
        report = json.loads(report_path.read_text(encoding="utf-8"))
        if Path(report["output"]).is_file():
            say("Studio: this episode already passed every check. Nothing was redone.")
            return report
    if status["stages"].get("music", {}).get("status") != "done" or not (folder / "timeline.json").is_file() or not (folder / "episode-audio.wav").is_file():
        prepare(folder)
    render(folder, quality)
    assemble(folder)
    report = validate(folder)
    if report["ok"] and not keep_frames:
        removed = cleanup_frames(folder)
        say(f"Studio: removed {removed} frame files after the MP4 passed.")
    return report


def summary(folder: Path) -> dict:
    status = read_status(folder)
    report_path = folder / VALIDATION_FILE
    status["validation"] = json.loads(report_path.read_text(encoding="utf-8")) if report_path.is_file() else None
    timeline_path = folder / "timeline.json"
    if timeline_path.is_file():
        timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
        status["frames"] = timeline["frames"]
        status["seconds"] = timeline["seconds"]
        status["framesDone"] = len(completed_frames(folder / "frames", int(timeline["frames"])))
    return status


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="shorts_worker.kids.pipeline")
    parser.add_argument("step", choices=("run", "prepare", "render", "assemble", "validate", "status", "cleanup"))
    parser.add_argument("folder")
    parser.add_argument("--quality", choices=QUALITIES, default=os.environ.get("KIDS_RENDER_QUALITY", "final"))
    parser.add_argument("--chunk", type=int, default=CHUNK)
    parser.add_argument("--limit", type=int, default=None, help="Render at most this many chunks (testing).")
    parser.add_argument("--keep-frames", action="store_true")
    args = parser.parse_args(argv)
    folder = Path(args.folder).resolve()
    if "shorts.sqlite" in str(folder) or folder.name == ".env":
        print("The kids studio does not touch the Shorts database or .env.", file=sys.stderr)
        return 2
    if not folder.is_dir():
        print(f"{folder} is not an episode folder.", file=sys.stderr)
        return 2
    try:
        if args.step == "run":
            result = run(folder, args.quality, args.keep_frames)
        elif args.step == "prepare":
            result = {k: v for k, v in prepare(folder).items() if k != "timeline"}
        elif args.step == "render":
            result = render(folder, args.quality, args.chunk, args.limit)
        elif args.step == "assemble":
            result = assemble(folder)
        elif args.step == "validate":
            result = validate(folder)
        elif args.step == "cleanup":
            result = {"removed": cleanup_frames(folder)}
        else:
            result = summary(folder)
    except StudioError as exc:
        print("KIDS_STUDIO_JSON:" + json.dumps({"ok": False, "stage": exc.stage, "error": str(exc), "upload": False}, ensure_ascii=False))
        print(str(exc), file=sys.stderr)
        return 1
    except RuntimeError as exc:
        print("KIDS_STUDIO_JSON:" + json.dumps({"ok": False, "stage": args.step, "error": str(exc), "upload": False}, ensure_ascii=False))
        print(str(exc), file=sys.stderr)
        return 1
    print("KIDS_STUDIO_JSON:" + json.dumps(result, ensure_ascii=False, default=str))
    ok = result.get("ok", True) if isinstance(result, dict) else True
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
