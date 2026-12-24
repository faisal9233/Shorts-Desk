"""An original suspense score for documentary episodes, made here with numpy (nothing is sampled).

Returns two stems so the mixer can treat them differently:
  bed: a dark drone in D minor, a low pulsing ostinato that grows towards each chapter's end,
       and a heartbeat in the last seconds before a reveal;
  fx:  a rising swell before every chapter, a deep boom on each chapter start, and smaller hits.
"""
import numpy as np
from scipy.signal import fftconvolve, lfilter

CHORDS = [(38, 41, 45), (34, 38, 41), (31, 34, 38), (33, 37, 40)]   # Dm, Bb, Gm, A (low register)
BAR = 8.0


def _f(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def _reverb(x, sr, seconds=2.6, wet=0.35, seed=3):
    n = int(seconds * sr)
    rnd = np.random.default_rng(seed)
    ir = rnd.standard_normal(n) * np.exp(-np.arange(n) / sr / (seconds / 5))
    ir = lfilter([0.25], [1, -0.75], ir)                     # darker tail
    ir /= np.sqrt(np.sum(ir ** 2)) or 1
    tail = fftconvolve(x, ir)[: len(x)]
    return (1 - wet) * x + wet * tail


def _lowpass(x, a):
    return lfilter([1 - a], [1, -a], x)


def _boom(sr, scale=1.0, seed=0):
    n = int(3.2 * sr)
    t = np.arange(n) / sr
    freq = 28 + 70 * np.exp(-t * 5)
    sub = np.sin(2 * np.pi * np.cumsum(freq) / sr) * np.exp(-t * 1.5)
    rnd = np.random.default_rng(seed)
    noise = _lowpass(rnd.standard_normal(n), 0.97) * np.exp(-t * 7) * 3
    metal = sum(np.sin(2 * np.pi * f * t + i) for i, f in enumerate((92, 131, 177, 241))) * np.exp(-t * 3) * 0.12
    x = sub + noise + metal
    return (x / np.max(np.abs(x)) * scale).astype(np.float32)


def _riser(sr, seconds=4.0, seed=0):
    n = int(seconds * sr)
    t = np.arange(n) / sr
    k = t / seconds
    rnd = np.random.default_rng(seed)
    noise = rnd.standard_normal(n)
    out = np.zeros(n)
    # Noise opening up: four bands of a lowpass with a rising corner.
    for i, (a0, a1) in enumerate(((0.995, 0.9), (0.99, 0.7))):
        a = a0 + (a1 - a0) * k ** 2
        y, prev = np.empty(n), 0.0
        for j in range(n):                      # a time-varying one-pole filter
            prev = a[j] * prev + (1 - a[j]) * noise[j]
            y[j] = prev
        out += y * (2.5 if i == 0 else 1.2)
    glide = np.sin(2 * np.pi * np.cumsum(140 * 2 ** (2.6 * k)) / sr) * 0.35
    trem = 0.75 + 0.25 * np.sin(2 * np.pi * (4 + 10 * k) * t)
    x = (out + glide) * trem * k ** 2.2
    return (x / (np.max(np.abs(x)) or 1)).astype(np.float32)


def _thump(sr):
    n = int(0.28 * sr)
    t = np.arange(n) / sr
    return (np.sin(2 * np.pi * np.cumsum(38 + 30 * np.exp(-t * 30)) / sr) * np.exp(-t * 16)).astype(np.float32)


def _add(dst, src, at, gain=1.0):
    i = int(at)
    if i >= len(dst) or i + len(src) <= 0: return
    a, b = max(0, -i), min(len(src), len(dst) - i)
    dst[i + a: i + b] += src[a:b] * gain


def suspense_score(seconds, chapter_starts, hits=(), seed=1, sr=24000):
    n = int(seconds * sr)
    t = np.arange(n) / sr
    rnd = np.random.default_rng(seed)
    starts = sorted(chapter_starts)
    ends = starts[1:] + [seconds]

    # How tense each moment is: low after a chapter starts, rising to full just before the next one.
    tension = np.full(n, 0.3, np.float32)
    for s, e in zip(starts, ends):
        i0, i1 = int(s * sr), min(n, int(e * sr))
        if i1 > i0: tension[i0:i1] = 0.25 + 0.75 * np.linspace(0, 1, i1 - i0) ** 1.6

    # Drone: each chord fades into the next; a few soft harmonics, slightly detuned.
    drone = np.zeros(n, np.float32)
    blk = int(BAR * sr); fade = int(1.5 * sr)
    tt = np.arange(blk + fade) / sr
    env = np.minimum(1, tt / 1.5) * np.minimum(1, (BAR + 1.5 - tt) / 1.5)
    pieces = []
    for chord in CHORDS:
        x = np.zeros(len(tt))
        for m in chord:
            for det in (-0.06, 0.06):
                ph = rnd.uniform(0, 6.28)
                for h, amp in ((1, 1.0), (2, 0.35), (3, 0.15)):
                    x += amp * np.sin(2 * np.pi * _f(m + det) * h * tt + ph)
        x += 1.2 * np.sin(2 * np.pi * _f(chord[0] - 12) * tt)
        pieces.append((x * env).astype(np.float32))
    pos, k = 0, 0
    while pos < n:
        _add(drone, pieces[k % 4], pos); pos += blk; k += 1
    drone *= 0.8 + 0.2 * np.sin(2 * np.pi * t / 11)

    # Ostinato: short low plucks on sixteenths at 96 bpm, louder as tension grows.
    osti = np.zeros(n, np.float32)
    step = 60 / 96 / 4
    pl = int(0.3 * sr); pt = np.arange(pl) / sr
    pattern = [0, 0, 2, 0, 1, 0, 2, 1]
    j = 0
    while j * step < seconds:
        at = j * step
        chord = CHORDS[int(at // BAR) % 4]
        m = chord[pattern[j % 8]] + 12
        note = sum(np.sin(2 * np.pi * _f(m) * h * pt) / h for h in (1, 2, 3, 4)) * np.exp(-pt * (13 if j % 2 else 9))
        _add(osti, note.astype(np.float32), at * sr, 1.0 if j % 4 == 0 else 0.6)
        j += 1
    osti = _lowpass(osti, 0.8).astype(np.float32)
    osti *= np.clip((tension - 0.35) / 0.65, 0, 1) ** 1.3

    # Heartbeat in the last 12 seconds before each reveal.
    heart = np.zeros(n, np.float32)
    beat = _thump(sr)
    for s in starts[1:]:
        b = s - 12
        while b < s - 1.2:
            g = 0.4 + 0.6 * (1 - (s - b) / 12)
            _add(heart, beat, b * sr, g); _add(heart, beat, (b + 0.24) * sr, g * 0.7)
            b += 0.86
    bed = 0.55 * drone / (np.max(np.abs(drone)) or 1) + 0.38 * osti / (np.max(np.abs(osti)) or 1) + 0.6 * heart
    bed = _reverb(bed, sr, 2.2, 0.3)
    # Silence just before each boom, so the hit lands.
    gap = np.ones(n, np.float32)
    for s in starts[1:]:
        i0, i1 = int((s - 0.35) * sr), int(s * sr)
        if 0 < i0 < n: gap[i0:min(n, i1)] = np.linspace(1, 0.15, min(n, i1) - i0)
        i2 = min(n, int((s + 2.0) * sr))
        if i1 < n: gap[i1:i2] = np.linspace(0.15, 1, i2 - i1)
    bed = (bed * gap).astype(np.float32)

    fx = np.zeros(n, np.float32)
    rise = _riser(sr, 4.0, seed)
    for s in starts[1:]:
        _add(fx, rise[: len(rise) - int(0.3 * sr)], (s - 4.0) * sr, 0.5)
        _add(fx, _boom(sr, 1.0, seed), s * sr)
    small = _boom(sr, 0.45, seed + 1)
    for h in hits: _add(fx, small, h * sr)
    fx = _reverb(fx, sr, 3.0, 0.4, seed + 2).astype(np.float32)
    bed /= np.max(np.abs(bed)) or 1
    fx /= np.max(np.abs(fx)) or 1
    return bed, fx
