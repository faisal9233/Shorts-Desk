"""Render lock, progress, and resume for a kids episode folder.

A live lock means a render is already running. A lock whose process is gone
is stale, so the next run continues from the finished PNGs.
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

from shorts_worker.kids.resume import completed_frames, missing_ranges


def progress_path(folder: Path) -> Path:
    return folder / "progress.json"


def lock_path(folder: Path) -> Path:
    return folder / "render.lock"


def write_progress(folder: Path, done: int, total: int, phase: str) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    payload = {"phase": phase, "framesDone": done, "frames": total, "upload": False}
    progress_path(folder).write_text(json.dumps(payload), encoding="utf-8")


def read_progress(folder: Path) -> dict:
    path = progress_path(folder)
    if not path.is_file():
        return {"phase": "waiting", "framesDone": 0, "frames": 0, "upload": False}
    return json.loads(path.read_text(encoding="utf-8"))


def process_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    else:
        return True


def claim_render(folder: Path) -> None:
    path = lock_path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    if path.is_file():
        text = path.read_text(encoding="utf-8").strip()
        pid = int(text) if text.isdigit() else 0
        if process_alive(pid):
            raise RuntimeError("This episode is already rendering. A second render was not started.")
    path.write_text(str(os.getpid()), encoding="utf-8")


def release_render(folder: Path) -> None:
    path = lock_path(folder)
    if not path.is_file():
        return
    text = path.read_text(encoding="utf-8").strip()
    if text == str(os.getpid()):
        path.unlink()


def _probe_duration(path: Path, kind: str) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0" if kind == "video" else "a:0", "-show_entries", "stream=duration", "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0 or not result.stdout.strip():
        raise RuntimeError(f"The episode is not complete. The {kind} could not be read.")
    return float(result.stdout.strip())


def mark_complete(folder: Path, frames: int | None = None, fps: int = 24) -> dict:
    """Write phase complete only when the frames, MP4, and soundtrack all exist."""
    folder = Path(folder)
    manifest_path = folder / "render.json"
    output_name = "episode.mp4"
    expected = frames
    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        output_name = str(manifest.get("output") or output_name)
        if expected is None:
            expected = int(manifest.get("frames") or 0)
    if expected is None or expected < 1:
        plan_path = folder / "render-spec.json"
        if not plan_path.is_file():
            plan_path = folder / "episode.json"
        if plan_path.is_file():
            expected = int(json.loads(plan_path.read_text(encoding="utf-8")).get("frames") or 0)
    if expected is None or expected < 1:
        raise RuntimeError("The episode is not complete. The frame count is missing.")
    video = folder / output_name
    if not video.is_file():
        alt = folder / "picnic-180.mp4"
        video = alt if alt.is_file() else video
    audio = folder / "episode-audio.wav"
    if not video.is_file() or video.stat().st_size < 10000:
        raise RuntimeError("The episode is not complete. The MP4 is missing.")
    if not audio.is_file() or audio.stat().st_size < 1000:
        raise RuntimeError("The episode is not complete. The narration audio is missing.")
    pending = missing_ranges(completed_frames(folder / "frames", expected), expected)
    if pending:
        raise RuntimeError("The episode is not complete. Frames are still missing.")
    picture = _probe_duration(video, "video")
    sound = _probe_duration(audio, "audio")
    target = expected / fps
    if abs(picture - target) > 0.15:
        raise RuntimeError(f"The episode is not complete. The picture is {picture:.3f} seconds.")
    if abs(sound - target) > 0.15:
        raise RuntimeError(f"The episode is not complete. The soundtrack is {sound:.3f} seconds.")
    write_progress(folder, expected, expected, "complete")
    return {"phase": "complete", "frames": expected, "picture": picture, "audio": sound, "upload": False}


def frame_status(frames: Path, total: int) -> dict:
    done = completed_frames(frames, total)
    pending = missing_ranges(done, total)
    return {"done": len(done), "total": total, "pending": pending, "complete": not pending}
