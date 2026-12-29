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


# ---- Choosing the tracks -------------------------------------------------------------------------------------------
# data/music.json lists freely licensed instrumental tracks (CC0 from the Free Music Archive, with their pages) and
# simple sound measures. Each chapter names a mood; the best-fitting tracks for that mood form a pool, and each video
# walks through the pool by its topic number, so neighbouring videos never share a track and a video never repeats one.
MOODS = ("mystery", "epic", "emotional", "warm", "festive", "upbeat", "modern")


def _z(rows, key):
    vals = [float(r.get(key) or 0) for r in rows]
    mean = sum(vals) / len(vals)
    sd = (sum((v - mean) ** 2 for v in vals) / len(vals)) ** 0.5 or 1.0
    return {r["id"]: (float(r.get(key) or 0) - mean) / sd for r in rows}


def mood_score(rows):
    """{mood: {track id: score}}: a higher score fits the mood better."""
    z = {k: _z(rows, k) for k in ("bpm", "loud", "dyn", "cent", "perc", "low")}
    out = {}
    for m in MOODS:
        s = {}
        for r in rows:
            g = lambda k: z[k][r["id"]]
            t = (r.get("text") or "").lower()
            minor = 1 if r.get("minor") else -1
            if m == "mystery": v = -g("bpm") - g("cent") - g("perc") + minor + (1 if "ambient" in t else 0)
            elif m == "epic": v = g("loud") + g("dyn") + g("low") + (1 if "soundtrack" in t or "cinematic" in t else 0)
            elif m == "emotional": v = -g("perc") - g("bpm") + 0.5 * (minor > 0) + (1 if "piano" in t or "classical" in t else 0)
            elif m == "warm": v = -abs(g("bpm")) - g("perc") - minor * 0.5 + (1 if "folk" in t or "acoustic" in t else 0)
            elif m == "festive": v = g("perc") + g("bpm") - minor + (1 if "folk" in t else 0)
            elif m == "upbeat": v = g("bpm") + g("perc") + g("cent") * 0.5 - minor * 0.5
            else: v = g("cent") + g("perc") * 0.5 + (1 if "electronic" in t else 0)  # modern
            s[r["id"]] = v
        out[m] = s
    return out


def load_catalog(path=None):
    import json, os
    path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "music.json")
    with open(path, encoding="utf-8") as fh: return json.load(fh)


def pools(rows):
    """Splits the catalog into one pool per mood (each track in exactly one pool): the moods take turns picking
    their best-fitting track that is still free, so the pools are even and never share a track."""
    scores = mood_score(rows)
    order = {m: sorted(scores[m], key=lambda i: -scores[m][i]) for m in MOODS}
    free, out = {r["id"] for r in rows}, {m: [] for m in MOODS}
    while free:
        for m in MOODS:
            pick = next((i for i in order[m] if i in free), None)
            if pick is None: break
            out[m].append(pick); free.discard(pick)
    return out


def choose(moods, number, rows=None):
    """One track per chapter: moods is the chapter moods in order, number the topic number. Returns catalog rows.
    A video uses each track once; the next video's tracks for a mood follow on in that mood's pool."""
    rows = rows or load_catalog()
    by_id = {r["id"]: r for r in rows}
    pool = pools(rows)
    moods = [m if m in pool else "mystery" for m in moods]
    seen, picked = {}, []
    for mood in moods:
        width = moods.count(mood)
        k = seen.get(mood, 0); seen[mood] = k + 1
        p = pool[mood]
        picked.append(by_id[p[(number * width + k) % len(p)]])
    return picked


def music_start(path, sr=8000):
    """Seconds of near-silence at the start of a track, skipped so the music comes in at once."""
    x = decode(path, sr, 0.0, 40)
    if not len(x): return 0.0
    r = np.sqrt((x[: len(x) // 800 * 800].reshape(-1, 800) ** 2).mean(1))
    on = np.nonzero(r > np.median(r) * 0.6)[0]
    return round(float(on[0]) * 0.1, 1) if len(on) else 0.0


def fetch(rows, folder):
    """Downloads the chosen tracks once (kept for later videos). Returns the local paths."""
    import os, urllib.request
    os.makedirs(folder, exist_ok=True)
    paths = []
    for r in rows:
        path = os.path.join(folder, r["id"] + os.path.splitext(r["url"].split("?")[0])[1])
        if not os.path.exists(path) or os.path.getsize(path) < 50_000:
            req = urllib.request.Request(r["url"], headers={"User-Agent": "ShortsDesk/1.0"})
            with urllib.request.urlopen(req, timeout=180) as resp, open(path + ".part", "wb") as fh: fh.write(resp.read())
            os.replace(path + ".part", path)
        paths.append(path)
    return paths


def credit(r):
    return f"Music: {r['artist']} – {r['title']} ({r['licence']}) {r.get('page') or ''}".strip()


def prepare(ep, number, folder):
    """Fills ep["music"] from the chapter moods (unless the script already chose tracks). Returns credit lines."""
    if ep.get("music") or not any(c.get("mood") for c in ep["chapters"]): return []
    rows = choose([c.get("mood") or "mystery" for c in ep["chapters"]], number)
    paths = fetch(rows, folder)
    ep["music"] = [{"file": p, "start": music_start(p), "mood": c.get("mood")} for p, c in zip(paths, ep["chapters"])]
    return list(dict.fromkeys(credit(r) for r in rows))
