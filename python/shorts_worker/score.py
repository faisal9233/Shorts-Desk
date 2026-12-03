"""Original music bed and short sound effects. No stock audio is read."""

from __future__ import annotations

import math
import struct
import wave
from pathlib import Path


def write_score(path: Path, duration: float, hits: list[float], rate: int = 22050) -> None:
    count = max(int(duration * rate), rate)
    frames = bytearray()
    for index in range(count):
        second = index / rate
        tremolo = 0.75 + 0.25 * math.sin(2 * math.pi * 0.08 * second)
        pad = tremolo * (
            0.09 * math.sin(2 * math.pi * 220 * second)
            + 0.05 * math.sin(2 * math.pi * 277.18 * second)
            + 0.04 * math.sin(2 * math.pi * 329.63 * second)
        )
        effect = 0.0
        for hit in hits:
            elapsed = second - hit
            if 0 <= elapsed < 0.4:
                envelope = (1 - elapsed / 0.4) ** 2
                effect += envelope * 0.22 * math.sin(2 * math.pi * (190 + elapsed * 520) * second)
        sample = max(-1.0, min(1.0, pad + effect))
        frames += struct.pack("<h", int(sample * 3200))
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes(frames)
