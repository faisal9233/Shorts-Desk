"""Assemble the garden test MP4. Finished PNG frames are only read."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from shorts_worker.kids.resume import completed_frames, missing_ranges

WIDTH = 1920
HEIGHT = 1080
FPS = 24


def frame_rate(value: object) -> float:
    text = str(value or "")
    if "/" in text:
        numerator, denominator = text.split("/", 1)
        if float(denominator) == 0:
            raise RuntimeError("The picture has no frame rate.")
        return float(numerator) / float(denominator)
    if not text:
        raise RuntimeError("The picture has no frame rate.")
    return float(text)


def validate_probe(probe: dict, frames: int, fps: int = FPS) -> dict:
    if frames < 1:
        raise RuntimeError("The picture check needs at least one frame.")
    streams = probe.get("streams") or []
    video = [stream for stream in streams if stream.get("codec_type") == "video"]
    audio = [stream for stream in streams if stream.get("codec_type") == "audio"]
    if len(video) != 1:
        raise RuntimeError("The MP4 needs exactly one video stream.")
    stream = video[0]
    width = int(stream.get("width") or 0)
    height = int(stream.get("height") or 0)
    if width != WIDTH or height != HEIGHT:
        raise RuntimeError(f"The MP4 is {width}x{height}, not {WIDTH}x{HEIGHT}.")
    rate = frame_rate(stream.get("avg_frame_rate") or stream.get("r_frame_rate"))
    if abs(rate - fps) > 0.01:
        raise RuntimeError(f"The MP4 is {rate:g} fps, not {fps}.")
    counted = stream.get("nb_frames")
    if counted not in (None, "", "N/A") and int(counted) != frames:
        raise RuntimeError(f"The MP4 has {counted} frames, not {frames}.")
    duration = float((probe.get("format") or {}).get("duration") or stream.get("duration") or 0)
    expected = frames / fps
    if abs(duration - expected) > 0.08:
        raise RuntimeError(f"The MP4 is {duration:.3f} seconds, not {expected:.3f}.")
    if audio:
        raise RuntimeError("This picture test must not contain an audio stream.")
    return {
        "width": width,
        "height": height,
        "fps": rate,
        "duration": duration,
        "frames": frames,
        "audioStreams": 0,
    }


def snapshot(folder: Path) -> dict[str, tuple[int, int]]:
    found: dict[str, tuple[int, int]] = {}
    if not folder.exists():
        return found
    for path in folder.glob("frame_*.png"):
        stat = path.stat()
        found[path.name] = (stat.st_size, stat.st_mtime_ns)
    return found


def ffmpeg_command(ffmpeg: str, folder: Path, output: Path, frames: int, fps: int = FPS) -> list[str]:
    return [
        ffmpeg,
        "-y",
        "-framerate",
        str(fps),
        "-start_number",
        "1",
        "-i",
        str(folder / "frame_%04d.png"),
        "-frames:v",
        str(frames),
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-r",
        str(fps),
        str(output),
    ]


def assemble_mp4(folder: Path, output: Path, frames: int, probe_path: Path, fps: int = FPS) -> dict:
    pending = missing_ranges(completed_frames(folder, frames), frames)
    if pending:
        raise RuntimeError("Frames are still missing. The MP4 was not written.")
    before = snapshot(folder)
    command = ffmpeg_command("ffmpeg", folder, output, frames, fps)
    result = subprocess.run(command, check=False, capture_output=True, text=True)
    if snapshot(folder) != before:
        raise RuntimeError("FFmpeg changed a finished frame.")
    if result.returncode != 0 or not output.is_file():
        detail = (result.stderr or "").strip()
        raise RuntimeError(detail or "FFmpeg did not write the MP4.")
    probed = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(output)],
        check=False,
        capture_output=True,
        text=True,
    )
    if probed.returncode != 0:
        raise RuntimeError("ffprobe could not read the MP4.")
    probe_path.write_text(probed.stdout, encoding="utf-8")
    return validate_probe(json.loads(probed.stdout), frames, fps)


def validate_episode(probe: dict, frames: int, fps: int = FPS) -> dict:
    streams = probe.get("streams") or []
    video = [stream for stream in streams if stream.get("codec_type") == "video"]
    audio = [stream for stream in streams if stream.get("codec_type") == "audio"]
    if len(audio) != 1:
        raise RuntimeError("The episode needs exactly one audio stream.")
    summary = validate_probe({"streams": video, "format": probe.get("format") or {}}, frames, fps)
    summary["audioStreams"] = 1
    return summary


def assemble_episode(folder: Path, output: Path, frames: int, probe_path: Path, audio: Path, fps: int = FPS) -> dict:
    pending = missing_ranges(completed_frames(folder, frames), frames)
    if pending:
        raise RuntimeError("Frames are still missing. The MP4 was not written.")
    if not audio.is_file() or audio.stat().st_size < 44:
        raise RuntimeError("The episode soundtrack is missing. The MP4 was not written.")
    before = snapshot(folder)
    command = [
        "ffmpeg",
        "-y",
        "-framerate",
        str(fps),
        "-start_number",
        "1",
        "-i",
        str(folder / "frame_%04d.png"),
        "-i",
        str(audio),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-frames:v",
        str(frames),
        "-t",
        f"{frames / fps:.3f}",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "160k",
        "-r",
        str(fps),
        str(output),
    ]
    result = subprocess.run(command, check=False, capture_output=True, text=True)
    if snapshot(folder) != before:
        raise RuntimeError("FFmpeg changed a finished frame.")
    if result.returncode != 0 or not output.is_file():
        detail = (result.stderr or "").strip()
        raise RuntimeError(detail or "FFmpeg did not write the episode.")
    probed = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(output)],
        check=False,
        capture_output=True,
        text=True,
    )
    if probed.returncode != 0:
        raise RuntimeError("ffprobe could not read the episode.")
    probe_path.write_text(probed.stdout, encoding="utf-8")
    return validate_episode(json.loads(probed.stdout), frames, fps)


def assemble_from_env() -> int:
    summary = assemble_mp4(
        Path(os.environ["KIDS_FRAMES"]),
        Path(os.environ["KIDS_OUTPUT"]),
        int(os.environ["KIDS_FRAMES_EXPECTED"]),
        Path(os.environ["KIDS_PROBE"]),
    )
    print(json.dumps(summary))
    return 0


def main() -> int:
    try:
        return assemble_from_env()
    except (RuntimeError, OSError, json.JSONDecodeError, KeyError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
