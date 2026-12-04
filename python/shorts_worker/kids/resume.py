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
    ranges = missing_ranges(done, total)
    return ranges[0] if ranges else None


def missing_ranges(done: list[int], total: int, first: int = 1, last: int | None = None) -> list[tuple[int, int]]:
    end_at = total if last is None else last
    if first < 1 or end_at > total or first > end_at:
        raise RuntimeError("The frame range is outside the episode.")
    have = set(done)
    ranges: list[tuple[int, int]] = []
    cursor = first
    while cursor <= end_at:
        if cursor in have:
            cursor += 1
            continue
        range_end = cursor
        while range_end < end_at and (range_end + 1) not in have:
            range_end += 1
        ranges.append((cursor, range_end))
        cursor = range_end + 1
    return ranges


def protected_frames(folder: Path, start: int, end: int) -> list[int]:
    if start < 1 or end < start:
        raise RuntimeError("The frame range is outside the episode.")
    done = set(completed_frames(folder, end))
    return [index for index in range(start, end + 1) if index in done]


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
