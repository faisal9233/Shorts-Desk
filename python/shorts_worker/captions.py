"""Word captions timed from the spoken length of each sentence."""

from __future__ import annotations

from pathlib import Path


def word_cues(text: str, start: float, end: float) -> list[tuple[str, float, float]]:
    words = [word for word in text.replace("\n", " ").split(" ") if word]
    if not words:
        return []
    weights = [max(len(word.strip(".,!?;:\"'")), 1) for word in words]
    total = sum(weights)
    span = max(end - start, 0.08)
    cursor = start
    cues: list[tuple[str, float, float]] = []
    for index, (word, weight) in enumerate(zip(words, weights)):
        nxt = end if index == len(words) - 1 else cursor + span * (weight / total)
        cues.append((word, cursor, max(nxt, cursor + 0.04)))
        cursor = nxt
    return cues


def scale_cues(cues: list[tuple[str, float, float]], factor: float) -> list[tuple[str, float, float]]:
    return [(word, start * factor, end * factor) for word, start, end in cues]


def stamp(seconds: float) -> str:
    whole = max(seconds, 0)
    millis = int(round((whole - int(whole)) * 1000))
    if millis == 1000:
        whole += 1
        millis = 0
    hours, remain = divmod(int(whole), 3600)
    minutes, secs = divmod(remain, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def write_srt(cues: list[tuple[str, float, float]], path: Path, duration: float | None = None) -> None:
    timed = list(cues)
    if duration is not None and timed:
        word, start, _end = timed[-1]
        timed[-1] = (word, start, max(duration, start + 0.04))
    blocks = []
    for index, (word, start, end) in enumerate(timed, start=1):
        blocks.append(f"{index}\n{stamp(start)} --> {stamp(end)}\n{word}\n")
    path.write_text("\n".join(blocks), encoding="utf-8")
