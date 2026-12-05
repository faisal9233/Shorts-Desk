"""Original soundtrack for Benny and the Yellow Flower.

Narration uses Piper when a free local voice model is available. Music and
effects are synthesized here. Nothing is fetched from a paid API.
"""

from __future__ import annotations

import math
import os
import shutil
import struct
import subprocess
import wave
from pathlib import Path

from shorts_worker.kids.plan import STORY

RATE = 44100
SECONDS = 30
LINES = (
    (0.7, STORY["lines"][0]),
    (6.0, STORY["lines"][1]),
    (15.6, STORY["lines"][2]),
    (20.5, STORY["lines"][3]),
    (25.4, STORY["lines"][4]),
)


def _voice_model() -> Path | None:
    candidates = []
    chosen = os.environ.get("KIDS_PIPER_MODEL", "").strip()
    if chosen:
        candidates.append(Path(chosen))
    candidates.append(Path("/tmp/piper-voices/en_US-lessac-medium.onnx"))
    for path in candidates:
        config = path.with_suffix(path.suffix + ".json")
        if path.is_file() and path.stat().st_size > 1_000_000 and config.is_file():
            return path
    return None


def _write_wav(path: Path, samples: list[float]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(RATE)
        frames = bytearray()
        for sample in samples:
            clamped = max(-1.0, min(1.0, sample))
            frames += struct.pack("<h", int(clamped * 32767))
        handle.writeframes(frames)


def _silence(count: int) -> list[float]:
    return [0.0] * count


def music_samples(seconds: int = SECONDS) -> list[float]:
    notes = (262.0, 330.0, 392.0, 494.0, 392.0, 330.0, 294.0, 262.0)
    count = seconds * RATE
    samples = _silence(count)
    for index in range(count):
        time = index / RATE
        note = notes[int(time / 0.75) % len(notes)]
        edge = min(1.0, time * 6.0, max(0.0, seconds - time) * 6.0)
        pulse = 0.65 + 0.35 * math.sin(time * math.tau * 2.0)
        tone = math.sin(math.tau * note * time) * 0.55
        tone += math.sin(math.tau * note * 2.0 * time) * 0.12
        tone += math.sin(math.tau * (note / 2.0) * time) * 0.28
        samples[index] = tone * 0.16 * edge * pulse
    return samples


def effect_samples(seconds: int = SECONDS) -> list[float]:
    count = seconds * RATE
    samples = _silence(count)

    def add(start: float, length: float, frequency: float, amount: float, noise: float) -> None:
        begin = int(start * RATE)
        total = int(length * RATE)
        for offset in range(total):
            position = begin + offset
            if position < 0 or position >= count:
                continue
            fade = 1.0 - offset / total
            body = math.sin(math.tau * frequency * offset / RATE) * fade
            grit = math.sin(offset * 12.9898) * noise * fade
            samples[position] += (body + grit) * amount

    for step in range(20):
        add(5.15 + step * 0.5, 0.12, 95.0, 0.22, 0.08)
    add(15.7, 0.55, 520.0, 0.08, 0.18)
    add(17.3, 0.45, 460.0, 0.07, 0.16)
    add(26.1, 0.28, 70.0, 0.3, 0.05)
    return samples


def _piper(model: Path, text: str, output: Path) -> None:
    piper = shutil.which("piper")
    if piper is None:
        raise RuntimeError("Piper is not on PATH. Narration was not spoken.")
    result = subprocess.run(
        [piper, "-m", str(model), "-c", str(model.with_suffix(model.suffix + ".json")), "-f", str(output), "--length-scale", "0.98"],
        input=text + "\n",
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0 or not output.is_file():
        detail = (result.stderr or result.stdout or "").strip()
        raise RuntimeError(detail or "Piper did not write the narration.")


def _duration(path: Path) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError("ffprobe could not time an audio clip.")
    return float(result.stdout.strip())


def mix_episode(folder: Path) -> dict:
    folder.mkdir(parents=True, exist_ok=True)
    music = folder / "music.wav"
    effects = folder / "effects.wav"
    _write_wav(music, music_samples())
    _write_wav(effects, effect_samples())
    model = _voice_model()
    spoken: list[tuple[float, Path]] = []
    narration_error = ""
    if model is None:
        narration_error = "Piper has no local English voice model. Narration was not generated."
    else:
        try:
            for index, (start, line) in enumerate(LINES):
                clip = folder / f"line-{index + 1}.wav"
                _piper(model, line, clip)
                spoken.append((start, clip))
        except (RuntimeError, OSError) as exc:
            narration_error = str(exc)
            spoken = []
    output = folder / "episode-audio.wav"
    inputs = ["-i", str(music), "-i", str(effects)]
    filters = ["[0:a]volume=0.45[music]", "[1:a]volume=0.28[effects]"]
    mix_inputs = ["[music]", "[effects]"]
    for index, (start, clip) in enumerate(spoken):
        inputs.extend(["-i", str(clip)])
        delay = int(start * 1000)
        filters.append(f"[{index + 2}:a]adelay={delay}|{delay},volume=0.8[line{index}]")
        mix_inputs.append(f"[line{index}]")
    filters.append(
        f"{''.join(mix_inputs)}amix=inputs={len(mix_inputs)}:duration=first:normalize=0,alimiter=limit=0.89:level=disabled[mix]"
    )
    command = ["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filters), "-map", "[mix]", "-t", "30", str(output)]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0 or not output.is_file():
        detail = (result.stderr or "").strip()
        raise RuntimeError(detail or "The soundtrack mix failed.")
    report = {
        "path": str(output),
        "duration": _duration(output),
        "narration": bool(spoken) and not narration_error,
        "lines": len(spoken),
        "music": True,
        "effects": True,
        "piper": str(model) if model else "",
    }
    if narration_error:
        report["narrationError"] = narration_error
    (folder / "narration.txt").write_text("\n".join(STORY["lines"]) + "\n", encoding="utf-8")
    return report


def main() -> int:
    import json
    import sys

    folder = Path(os.environ.get("KIDS_AUDIO_DIR", "kids-animation-test/episode30"))
    try:
        print(json.dumps(mix_episode(folder)))
    except (RuntimeError, OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
