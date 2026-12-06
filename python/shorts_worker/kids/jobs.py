"""Render lock, progress, and resume for a kids episode folder.

A live lock means a render is already running. A lock whose process is gone
is stale, so the next run continues from the finished PNGs.
"""

from __future__ import annotations

import json
import os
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


def frame_status(frames: Path, total: int) -> dict:
    done = completed_frames(frames, total)
    pending = missing_ranges(done, total)
    return {"done": len(done), "total": total, "pending": pending, "complete": not pending}
