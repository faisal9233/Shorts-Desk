"""One-click Short: Blender scene, female Piper narration, captions, music, and effects."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from shorts_worker.captions import scale_cues, word_cues, write_srt
from shorts_worker.female_voice import FemaleVoice, select_piper_female, synthesize
from shorts_worker.render import ffmpeg_path, find_font, probe_duration, probe_video, refuse_instruction, run
from shorts_worker.score import write_score

BRAND = "EVERYDAY WHY"


def note(message: str) -> None:
    print(message, file=sys.stderr, flush=True)


def render_studio(spec: dict, outdir: Path) -> dict:
    outdir.mkdir(parents=True, exist_ok=True)
    scenes = validate(spec)
    note("Studio: selecting the female English voice")
    voice = select_piper_female()
    note(f"Studio: speaking with {voice.name}")
    narration, cues, hits = speak_scenes(scenes, outdir, voice)
    fitted, cues, duration = fit_narration(narration, outdir, cues)
    hits = [min(hit * (duration / max(probe_duration(narration), 0.1)), duration) for hit in hits]
    note("Studio: building the 3D scene")
    silent = render_picture(spec, outdir, duration)
    note("Studio: mixing music and effects")
    score = outdir / "score.wav"
    write_score(score, duration, hits)
    captions = outdir / "captions.srt"
    write_srt(cues, captions, duration)
    video = outdir / "video.mp4"
    note("Studio: writing captions onto the vertical video")
    mux(silent, fitted, score, captions, video)
    probed = probe_video(video)
    write_srt(cues, captions, float(probed["durationSec"]))
    thumb = outdir / "thumbnail.jpg"
    run(["ffmpeg", "-y", "-ss", "0.4", "-i", str(video), "-frames:v", "1", str(thumb)])
    engine = "fixture" if os.environ.get("SHORTS_STUDIO_FIXTURE") == "1" else "blender"
    return {
        "ok": True,
        "videoPath": str(video),
        "thumbnailPath": str(thumb),
        "captionsPath": str(captions),
        "probe": probed,
        "tools": ["ffmpeg", "ffprobe", f"piper:{voice.model_id}", engine],
        "voice": voice.as_dict(),
        "assets": [
            {
                "kind": "generated",
                "license": "original-generated",
                "commercialUse": True,
                "source": "Blender 3D scene, Piper female English voice, original music, and effects generated on this computer. No stock clips and no copyrighted music.",
            }
        ],
    }


def validate(spec: dict) -> list[dict]:
    scenes = spec.get("scenes") or []
    if len(scenes) < 4:
        raise RuntimeError("A Short needs at least four scenes. Nothing was rendered.")
    narration = " ".join((scene.get("narration") or "").strip() for scene in scenes).strip()
    visible = " ".join(f"{scene.get('heading') or ''} {scene.get('body') or ''} {scene.get('narration') or ''}" for scene in scenes)
    refuse_instruction(narration)
    refuse_instruction(visible)
    if len(narration) < 40:
        raise RuntimeError("Narration is too short to be a meaningful Short.")
    visuals = [str(scene.get("visual") or "") for scene in scenes]
    if any(not item or item in {"card", "generic", "text"} for item in visuals):
        raise RuntimeError("The scenes are not distinct pictures. A text card was not rendered.")
    if len({f"{item}:{scene.get('stage')}" for item, scene in zip(visuals, scenes)}) < 4:
        raise RuntimeError("The scenes repeat one picture. Nothing was rendered.")
    return scenes


def speak_scenes(scenes: list[dict], outdir: Path, voice: FemaleVoice) -> tuple[Path, list[tuple[str, float, float]], list[float]]:
    parts: list[Path] = []
    cues: list[tuple[str, float, float]] = []
    hits: list[float] = []
    cursor = 0.0
    for index, scene in enumerate(scenes):
        text = (scene.get("narration") or "").strip()
        part = outdir / f"line-{index}.wav"
        synthesize(text, part, voice)
        length = probe_duration(part)
        hits.append(cursor)
        cues.extend(word_cues(text, cursor, cursor + length))
        parts.append(part)
        cursor += length
    narration = outdir / "narration.wav"
    playlist = outdir / "lines.txt"
    playlist.write_text("".join(f"file '{part.resolve().as_posix()}'\n" for part in parts), encoding="utf-8")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(playlist), "-c", "copy", str(narration)])
    return narration, cues, hits


def fit_narration(wav: Path, outdir: Path, cues: list[tuple[str, float, float]]) -> tuple[Path, list[tuple[str, float, float]], float]:
    duration = probe_duration(wav)
    fitted = outdir / "narration-fit.wav"
    if duration > 42:
        tempo = duration / 34
        filters: list[str] = []
        remaining = tempo
        while remaining > 2:
            filters.append("atempo=2.0")
            remaining /= 2
        filters.append(f"atempo={max(remaining, 0.5):.4f}")
        run(["ffmpeg", "-y", "-i", str(wav), "-af", ",".join(filters), str(fitted)])
        factor = probe_duration(fitted) / duration
        return fitted, scale_cues(cues, factor), probe_duration(fitted)
    if duration < 15:
        run(["ffmpeg", "-y", "-i", str(wav), "-af", "apad=whole_dur=16", str(fitted)])
        return fitted, cues, probe_duration(fitted)
    return wav, cues, duration


def render_picture(spec: dict, outdir: Path, duration: float) -> Path:
    frames = max(24 * 15, min(24 * 45, int(round(duration * 24))))
    silent = outdir / "silent.mp4"
    spec_path = outdir / "scene.json"
    spec_path.write_text(json.dumps(spec), encoding="utf-8")
    if os.environ.get("SHORTS_STUDIO_FIXTURE") == "1":
        seconds = frames / 24
        run(
            [
                "ffmpeg",
                "-y",
                "-f",
                "lavfi",
                "-i",
                f"color=c=0x1A160E:s=1080x1920:r=24:d={seconds:.3f}",
                "-c:v",
                "libx264",
                "-preset",
                "ultrafast",
                "-pix_fmt",
                "yuv420p",
                str(silent),
            ]
        )
        return silent
    blender = find_blender()
    if blender is None:
        raise RuntimeError("Blender 5.3 was not found. The 3D scene was not rendered.")
    script = Path(__file__).with_name("blender_studio.py")
    log_path = outdir / "blender.log"
    command = [
        str(blender),
        "--background",
        "--python",
        str(script),
        "--",
        "--out",
        str(silent),
        "--spec",
        str(spec_path),
        "--frames",
        str(frames),
    ]
    with log_path.open("w", encoding="utf-8") as log:
        try:
            completed = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, text=True, timeout=20 * 60)
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError("Blender was still rendering after 20 minutes. The video was not finished.") from exc
    if completed.returncode != 0 or not silent.is_file() or silent.stat().st_size < 100_000:
        tail = log_path.read_text(encoding="utf-8", errors="replace")[-1500:]
        raise RuntimeError(f"Blender did not finish the 3D scene. {tail}".strip())
    return silent


def find_blender() -> Path | None:
    override = os.environ.get("SHORTS_BLENDER")
    candidates = [
        override,
        r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe",
        r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe",
        r"C:\Program Files\Blender Foundation\Blender 4.2\blender.exe",
    ]
    which = shutil_which("blender")
    if which:
        candidates.append(which)
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return Path(candidate)
    return None


def shutil_which(name: str) -> str | None:
    import shutil

    return shutil.which(name)


def mux(silent: Path, voice: Path, score: Path, captions: Path, video: Path) -> None:
    font = ffmpeg_path(find_font())
    brand = captions.with_name("brand.txt")
    brand.write_text(BRAND, encoding="utf-8")
    style = "FontSize=18,PrimaryColour=&H00E8F1F6,OutlineColour=&H00141210,BorderStyle=1,Outline=2,Alignment=2,MarginV=180"
    video_filter = ",".join(
        [
            f"subtitles='{ffmpeg_path(captions)}':force_style='{style}'",
            f"drawtext=fontfile='{font}':textfile='{ffmpeg_path(brand)}':fontsize=28:fontcolor=0xE2A13A:x=72:y=86",
        ]
    )
    audio_filter = "[1:a]volume=1.0[voice];[2:a]volume=0.16[bed];[voice][bed]amix=inputs=2:duration=first:dropout_transition=0,loudnorm=I=-16:TP=-2:LRA=11,alimiter=limit=0.79:level=disabled[a]"
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(silent),
            "-i",
            str(voice),
            "-i",
            str(score),
            "-filter_complex",
            audio_filter,
            "-map",
            "0:v:0",
            "-map",
            "[a]",
            "-vf",
            video_filter,
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-shortest",
            str(video),
        ]
    )
