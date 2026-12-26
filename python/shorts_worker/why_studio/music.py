"""Real music under a documentary: one track per chapter (chosen for its mood), crossfaded at chapter changes."""
import subprocess

import numpy as np

FADE = 2.0  # seconds of crossfade between chapter tracks


def decode(path, sr, start=0.0, seconds=None):
    cmd = ["ffmpeg", "-loglevel", "error", "-ss", str(start), "-i", path]
    if seconds: cmd += ["-t", str(seconds)]
    cmd += ["-f", "f32le", "-ac", "1", "-ar", str(sr), "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def level(x, rms=0.12):
    """Brings a track to one loudness so chapters sit at the same level under the voice."""
    cur = float(np.sqrt(np.mean(x ** 2))) if len(x) else 0.0
    return x * (rms / cur) if cur > 1e-5 else x


def chapter_music(total, marks, picks, sr):
    """marks: chapter start times; picks: per chapter {"file", "start"}; returns a float32 track of `total` seconds."""
    n = int(total * sr)
    out = np.zeros(n, np.float32)
    f = int(FADE * sr)
    for i, at in enumerate(marks):
        pick = picks[min(i, len(picks) - 1)] if picks else None
        if not pick: continue
        a = max(0, int(at * sr) - f // 2)
        b = n if i + 1 >= len(marks) else min(n, int(marks[i + 1] * sr) + f // 2)
        need = (b - a) / sr
        x = level(decode(pick["file"], sr, pick.get("start", 0.0), need + 1))
        while len(x) < b - a and len(x) > sr:  # a short track loops with a small overlap
            x = np.concatenate([x, x[: b - a - len(x)]])
        x = np.pad(x, (0, max(0, b - a - len(x))))[: b - a]
        ramp = np.ones(len(x), np.float32)
        k = min(f, len(x) // 2)
        if k:
            ramp[:k] = np.linspace(0, 1, k)
            ramp[-k:] = np.linspace(1, 0, k)
        out[a:b] += x * ramp
    return out
