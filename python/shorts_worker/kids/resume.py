"""Frame resume for a landscape episode. It never deletes a finished frame."""

from __future__ import annotations

from pathlib import Path

MIN_FRAME_BYTES = 1024


def frame_path(folder: Path, index: int) -> Path:
    if index < 1:
        raise RuntimeError("Frame numbers start at 1.")
    return folder / f"frame_{index:04d}.png"


def completed_frames(folder: Path, total: int, min_bytes: int = MIN_FRAME_BYTES) -> list[int]:
    if total < 1:
        raise RuntimeError("An episode needs at least one frame.")
    found: list[int] = []
    if not folder.exists():
        return found
    for index in range(1, total + 1):
        path = frame_path(folder, index)
        if path.is_file() and path.stat().st_size >= min_bytes:
            found.append(index)
    return found


def next_range(done: list[int], total: int) -> tuple[int, int] | None:
    have = set(done)
    start = next((index for index in range(1, total + 1) if index not in have), None)
    if start is None:
        return None
    end = start
    while end < total and (end + 1) not in have:
        end += 1
    return start, end


def resume_report(folder: Path, total: int) -> dict:
    done = completed_frames(folder, total)
    pending = next_range(done, total)
    return {
        "framesTotal": total,
        "framesDone": len(done),
        "complete": pending is None,
        "nextStart": None if pending is None else pending[0],
        "nextEnd": None if pending is None else pending[1],
    }
