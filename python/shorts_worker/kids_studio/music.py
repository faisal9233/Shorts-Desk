"""Original background music and sound effects, synthesised with numpy (no samples, nothing licensed)."""

import numpy as np

SR = 22050
BPM = 104
BEAT = 60 / BPM
BAR = 4 * BEAT

def tt_(dur): return np.arange(int(dur * SR)) / SR
fq = lambda mm: 440 * 2 ** ((mm - 69) / 12)
def ks_pluck(freq, dur, amp, bright=0.5):
    n = int(dur * SR); per = max(2, int(SR / freq)); buf = (np.random.rand(per) * 2 - 1)
    out = np.zeros(n, np.float32); b_ = buf.copy(); idx = 0
    for i in range(n):
        v = b_[idx]; nxt = b_[(idx + 1) % per]; b_[idx] = 0.996 * 0.5 * (v + nxt)
        out[i] = v; idx = (idx + 1) % per
    return amp * out * np.minimum(1, np.arange(n) / 40)
_ks = {}
def pluck(m, dur, amp):
    k = (m, round(dur, 2))
    if k not in _ks: _ks[k] = ks_pluck(fq(m), dur, 1.0)
    return amp * _ks[k]
def bell(m, dur, amp):
    tt = tt_(dur); f0 = fq(m)
    return amp * (np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 3) + 0.35 * np.sin(2 * np.pi * f0 * 2.76 * tt) * np.exp(-tt * 7) + 0.15 * np.sin(2 * np.pi * f0 * 5.4 * tt) * np.exp(-tt * 12)) * np.minimum(1, tt * 400)
def pad(ms, dur, amp):
    tt = tt_(dur); env = np.minimum(1, tt / 0.4) * np.minimum(1, (dur - tt) / 0.5)
    out = np.zeros(len(tt))
    for m in ms:
        for det in (-0.12, 0.0, 0.12):
            f0 = fq(m + det)
            out += np.sin(2 * np.pi * f0 * tt) + 0.25 * np.sin(4 * np.pi * f0 * tt)
    return amp * env * out / (len(ms) * 3)
def bass(m, dur, amp):
    tt = tt_(dur); f0 = fq(m)
    return amp * (np.sin(2 * np.pi * f0 * tt) + 0.3 * np.sin(4 * np.pi * f0 * tt)) * np.exp(-tt * 2.5) * np.minimum(1, tt * 300)
def kick():
    tt = tt_(0.25); fr = 50 + 90 * np.exp(-tt * 30); return 0.9 * np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt * 14)
def shaker():
    tt = tt_(0.07); n = np.random.randn(len(tt)); n = n - np.convolve(n, np.ones(4) / 4, "same"); return 0.25 * n * np.exp(-tt * 60)
def clap():
    tt = tt_(0.15); n = np.random.randn(len(tt)); n = n - np.convolve(n, np.ones(8) / 8, "same")
    env = np.exp(-tt * 35) + 0.6 * np.exp(-np.clip(tt - 0.012, 0, None) * 35) * (tt > 0.012); return 0.35 * n * env
PROG = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]   # C G Am F
MEL = [76, None, 79, 76, 74, None, 72, None, 74, None, 76, 74, 71, None, 67, None,
       72, None, 76, 72, 69, None, 72, 74, 72, None, 69, None, 72, None, None, None]
def music(n, energy):
    out = np.zeros(n, np.float32)
    def put(t0, sig, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if 0 <= i < n: out[i:j] += g * sig[:j - i]
    nb = int(n / SR / BEAT) + 1
    for k in range(nb):
        t0 = k * BEAT; bar = k // 4; ch = PROG[bar % 4]; e = energy(t0)
        if k % 4 == 0:
            put(t0, pad([m - 12 for m in ch], BAR, 0.16))
            put(t0, bass(ch[0] - 24, BEAT * 1.8, 0.35))
        if k % 4 == 2: put(t0, bass(ch[0] - 24 + (7 if bar % 2 else 0), BEAT * 1.5, 0.3))
        # ukulele-ish strum on every beat (down) and off-beat (up)
        for j, m in enumerate(sorted(ch)):
            put(t0 + j * 0.012, pluck(m, BEAT * 1.2, 0.06))
            put(t0 + BEAT / 2 + j * 0.01, pluck(m + 12, BEAT * 0.6, 0.025))
        mi = k % 32 if bar % 8 < 4 else (k % 32)
        mel = MEL[(k * 2) % 32], MEL[(k * 2 + 1) % 32]
        for h, mm in enumerate(mel):
            if mm: put(t0 + h * BEAT / 2, bell(mm, 0.9, 0.05 * (0.6 + 0.4 * e)))
        if e > 0.3:
            if k % 2 == 0: put(t0, kick(), 0.35 * e)
            if k % 2 == 1: put(t0, clap(), 0.25 * e)
            put(t0, shaker(), 0.25 * e); put(t0 + BEAT / 2, shaker(), 0.18 * e)
    return out / np.abs(out).max()
