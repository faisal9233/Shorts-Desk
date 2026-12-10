"""Original music, ambience, and sound effects for a kids episode, and the final mix.

Everything is synthesized here from sine waves and filtered noise, so there is no
licence question and nothing is downloaded. NumPy does the arithmetic.
"""

from __future__ import annotations

import math
import subprocess
import wave
from pathlib import Path

import numpy as np

RATE = 44100

# Semitone offsets from the scene's key note, for each mood.
MOODS = {
    "gentle": {"root": 60, "bpm": 84, "scale": (0, 2, 4, 7, 9), "chords": ((0, 4, 7), (5, 9, 12), (7, 11, 14), (0, 4, 7)), "bells": 0.0, "shaker": 0.0},
    "joy": {"root": 62, "bpm": 112, "scale": (0, 2, 4, 7, 9), "chords": ((0, 4, 7), (7, 11, 14), (9, 12, 16), (5, 9, 12)), "bells": 0.2, "shaker": 0.5},
    "adventure": {"root": 57, "bpm": 118, "scale": (0, 2, 3, 7, 9), "chords": ((0, 3, 7), (8, 12, 15), (3, 7, 10), (10, 14, 17)), "bells": 0.0, "shaker": 0.8},
    "tense": {"root": 55, "bpm": 76, "scale": (0, 2, 3, 7, 8), "chords": ((0, 3, 7), (1, 5, 8), (0, 3, 7), (-2, 2, 5)), "bells": 0.0, "shaker": 0.0},
    "magic": {"root": 64, "bpm": 72, "scale": (0, 2, 4, 6, 9, 11), "chords": ((0, 4, 7, 11), (2, 6, 9, 14), (4, 7, 11, 14), (-3, 0, 4, 7)), "bells": 0.9, "shaker": 0.0},
    "night": {"root": 58, "bpm": 64, "scale": (0, 2, 4, 7, 9), "chords": ((0, 4, 7, 11), (5, 9, 12, 16), (-3, 0, 4, 7), (-5, -1, 2, 7)), "bells": 0.4, "shaker": 0.0},
}


def midi_hz(note: float) -> float:
    return 440.0 * 2 ** ((note - 69) / 12)


def _env(count: int, attack: float, release: float) -> np.ndarray:
    env = np.ones(count, dtype=np.float32)
    a = max(1, int(attack * RATE))
    r = max(1, int(release * RATE))
    a = min(a, count)
    r = min(r, count)
    env[:a] = np.linspace(0, 1, a, dtype=np.float32)
    env[count - r :] *= np.linspace(1, 0, r, dtype=np.float32)
    return env


def _add(buffer: np.ndarray, start: float, signal: np.ndarray, gain: float = 1.0) -> None:
    begin = int(start * RATE)
    if begin >= len(buffer) or begin + len(signal) <= 0:
        return
    if begin < 0:
        signal = signal[-begin:]
        begin = 0
    end = min(len(buffer), begin + len(signal))
    buffer[begin:end] += signal[: end - begin] * gain


def _tone(freq: float, seconds: float, harmonics=((1, 1.0),), attack=0.01, release=0.2, decay: float | None = None) -> np.ndarray:
    count = max(1, int(seconds * RATE))
    time = np.arange(count, dtype=np.float32) / RATE
    wave_ = np.zeros(count, dtype=np.float32)
    for multiple, amount in harmonics:
        wave_ += np.sin(2 * np.pi * freq * multiple * time).astype(np.float32) * amount
    env = _env(count, attack, release)
    if decay:
        env *= np.exp(-time / decay).astype(np.float32)
    return wave_ * env


def _noise(seconds: float, seed: int, low: float, high: float) -> np.ndarray:
    """Band-limited noise made in the frequency domain."""
    count = max(2, int(seconds * RATE))
    rng = np.random.default_rng(seed)
    spectrum = np.fft.rfft(rng.standard_normal(count).astype(np.float32))
    freqs = np.fft.rfftfreq(count, 1 / RATE)
    spectrum[(freqs < low) | (freqs > high)] = 0
    out = np.fft.irfft(spectrum, count).astype(np.float32)
    peak = float(np.max(np.abs(out))) or 1.0
    return out / peak


def music_for_scene(mood: str, seconds: float, seed: int) -> np.ndarray:
    spec = MOODS.get(mood, MOODS["gentle"])
    buffer = np.zeros(int(seconds * RATE) + RATE, dtype=np.float32)
    rng = np.random.default_rng(seed)
    beat = 60.0 / spec["bpm"]
    bar = beat * 4
    root = spec["root"] + int(rng.integers(-2, 3))
    bars = int(math.ceil(seconds / bar)) + 1
    melody_note = 0
    for index in range(bars):
        at = index * bar
        chord = spec["chords"][index % len(spec["chords"])]
        for note in chord:  # soft pad
            _add(buffer, at, _tone(midi_hz(root + note - 12), bar + 0.4, ((1, 0.6), (2, 0.18), (3, 0.06)), attack=0.6, release=0.8), 0.07)
        _add(buffer, at, _tone(midi_hz(root + chord[0] - 24), bar, ((1, 1.0), (2, 0.3)), attack=0.02, release=0.3, decay=1.2), 0.16)
        for step in range(8):  # gentle arpeggio
            if spec["bpm"] < 80 and step % 2:
                continue
            note = chord[step % len(chord)] + (12 if step >= 4 else 0)
            _add(buffer, at + step * beat / 2, _tone(midi_hz(root + note), 0.6, ((1, 1.0), (2, 0.25), (4, 0.05)), attack=0.005, release=0.25, decay=0.25), 0.08)
        for step in range(4):  # simple melody walking the scale
            if rng.random() < 0.3:
                continue
            melody_note = int(np.clip(melody_note + rng.integers(-2, 3), 0, len(spec["scale"]) * 2 - 1))
            octave, degree = divmod(melody_note, len(spec["scale"]))
            note = root + 12 + spec["scale"][degree] + 12 * octave
            _add(buffer, at + step * beat, _tone(midi_hz(note), beat * 0.95, ((1, 1.0), (3, 0.12)), attack=0.02, release=0.2, decay=0.6), 0.07)
        if spec["bells"] and rng.random() < spec["bells"]:
            note = root + 24 + spec["scale"][int(rng.integers(0, len(spec["scale"])))]
            _add(buffer, at + beat * float(rng.integers(0, 4)), _tone(midi_hz(note), 1.6, ((1, 1.0), (2.76, 0.4), (5.4, 0.15)), attack=0.002, release=0.6, decay=0.5), 0.06)
        if spec["shaker"]:
            for step in range(8):
                hit = _noise(0.06, seed + index * 8 + step, 5000, 12000) * _env(int(0.06 * RATE), 0.002, 0.05)
                _add(buffer, at + step * beat / 2, hit, 0.025 * spec["shaker"] * (1.0 if step % 2 else 0.6))
    return buffer[: int(seconds * RATE)]


# ---------------------------------------------------------------- effects


def sfx(kind: str, seed: int = 0) -> np.ndarray:
    if kind == "hop":
        time = np.arange(int(0.16 * RATE)) / RATE
        sweep = np.sin(2 * np.pi * (170 - 500 * time) * time).astype(np.float32)
        return sweep * _env(len(time), 0.003, 0.1) * 0.8
    if kind == "step":
        return _noise(0.09, seed, 80, 900) * _env(int(0.09 * RATE), 0.004, 0.07) * 0.5
    if kind == "flap":
        return _noise(0.12, seed, 200, 1600) * _env(int(0.12 * RATE), 0.03, 0.08) * 0.35
    if kind == "whoosh":
        sound = _noise(0.7, seed, 300, 3500)
        return sound * np.sin(np.linspace(0, np.pi, len(sound))).astype(np.float32) * 0.6
    if kind == "splash":
        burst = _noise(0.8, seed, 400, 7000) * _env(int(0.8 * RATE), 0.005, 0.7) * np.exp(-np.arange(int(0.8 * RATE)) / (0.25 * RATE)).astype(np.float32)
        for offset in range(5):
            bubble = _tone(600 + 180 * offset, 0.08, attack=0.002, release=0.05)
            _add(burst, 0.15 + offset * 0.09, bubble, 0.15)
        return burst
    if kind == "chime":
        out = np.zeros(int(2.2 * RATE), dtype=np.float32)
        for offset, note in enumerate((84, 88, 91, 96)):
            _add(out, offset * 0.12, _tone(midi_hz(note), 1.8, ((1, 1.0), (2.76, 0.35)), attack=0.002, release=0.8, decay=0.6), 0.35)
        return out
    if kind == "sparkle":
        out = np.zeros(int(3.0 * RATE), dtype=np.float32)
        rng = np.random.default_rng(seed)
        for _ in range(16):
            note = float(rng.choice((88, 91, 93, 96, 98, 100, 103)))
            _add(out, float(rng.uniform(0, 2.0)), _tone(midi_hz(note), 0.9, ((1, 1.0), (2.76, 0.3)), attack=0.002, release=0.4, decay=0.25), 0.18)
        return out
    if kind == "rustle":
        sound = _noise(0.9, seed, 1500, 9000)
        flutter = (0.5 + 0.5 * np.sin(np.arange(len(sound)) / RATE * 2 * np.pi * 14)).astype(np.float32)
        return sound * flutter * _env(len(sound), 0.1, 0.4) * 0.35
    if kind == "crunch":
        out = np.zeros(int(0.7 * RATE), dtype=np.float32)
        for index in range(4):
            _add(out, index * 0.16, _noise(0.07, seed + index, 900, 6000) * _env(int(0.07 * RATE), 0.002, 0.05), 0.5)
        return out
    if kind in ("pop", "clap"):
        if kind == "clap":
            out = np.zeros(int(0.5 * RATE), dtype=np.float32)
            for index in range(2):
                _add(out, index * 0.22, _noise(0.05, seed + index, 800, 6000) * _env(int(0.05 * RATE), 0.001, 0.04), 0.6)
            return out
        return _tone(880, 0.12, ((1, 1.0), (2, 0.3)), attack=0.002, release=0.08, decay=0.05) * 0.6
    if kind == "thunder":
        sound = _noise(2.5, seed, 30, 300)
        return sound * _env(len(sound), 0.05, 1.8) * np.exp(-np.arange(len(sound)) / (0.9 * RATE)).astype(np.float32) * 0.9
    if kind == "rain":
        sound = _noise(4.0, seed, 2000, 10000)
        return sound * _env(len(sound), 0.6, 1.2) * 0.3
    if kind == "cheer":
        return sfx("sparkle", seed)
    return np.zeros(1, dtype=np.float32)


def ambience(place: str, time: str, weather: str, seconds: float, seed: int, glow: float = 0.0) -> np.ndarray:
    count = int(seconds * RATE)
    out = np.zeros(count, dtype=np.float32)
    if count == 0:
        return out
    rng = np.random.default_rng(seed)
    out += _noise(seconds, seed, 60, 500) * 0.12  # soft air
    night = time == "night"
    if place == "river":
        water = _noise(seconds, seed + 1, 250, 3000)
        wobble = (0.75 + 0.25 * np.sin(np.arange(count) / RATE * 2 * np.pi * 0.35)).astype(np.float32)
        out += water * wobble * 0.32
    if not night and place in ("garden", "forest", "meadow", "river"):
        chirps = int(seconds * (0.9 if place == "forest" else 0.5))
        for _ in range(chirps):
            start = float(rng.uniform(0, max(0.1, seconds - 0.5)))
            base = float(rng.uniform(2600, 4200))
            for note in range(int(rng.integers(2, 5))):
                length = 0.07
                t = np.arange(int(length * RATE)) / RATE
                chirp = np.sin(2 * np.pi * (base + 3000 * t) * t).astype(np.float32) * _env(len(t), 0.005, 0.04)
                _add(out, start + note * 0.1, chirp, 0.07)
    if night:
        for start in np.arange(0, seconds, 0.9):
            if rng.random() < 0.7:
                for pulse in range(3):
                    _add(out, float(start + pulse * 0.06), _tone(4600, 0.035, attack=0.003, release=0.02), 0.04)
    if place == "magic_tree" and glow > 0.3:
        for start in np.arange(0, seconds, 1.7):
            note = float(rng.choice((96, 98, 100, 103)))
            _add(out, float(start + rng.uniform(0, 1.2)), _tone(midi_hz(note), 1.4, ((1, 1.0), (2.76, 0.2)), attack=0.01, release=0.8, decay=0.6), 0.03 * glow)
    if weather == "rain":
        out += _noise(seconds, seed + 7, 2000, 10000) * 0.28
    return out


# ---------------------------------------------------------------- mix


def _read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as handle:
        if handle.getframerate() != RATE or handle.getsampwidth() != 2:
            raise RuntimeError(f"{path.name} is not 44.1 kHz 16-bit audio.")
        data = np.frombuffer(handle.readframes(handle.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        if handle.getnchannels() == 2:
            data = data.reshape(-1, 2).mean(axis=1)
    return data


def _write_wav(path: Path, samples: np.ndarray, channels: int = 1) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(samples, -1.0, 1.0)
    pcm = (clipped * 32767).astype(np.int16)
    if channels == 2:
        pcm = np.repeat(pcm[:, None], 2, axis=1).reshape(-1)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(channels)
        handle.setsampwidth(2)
        handle.setframerate(RATE)
        handle.writeframes(pcm.tobytes())


def _ramp_gain(count: int, intervals: list[tuple[float, float]], low: float, ramp: float = 0.25) -> np.ndarray:
    """1.0 everywhere, dipping to `low` inside the speech intervals."""
    gain = np.ones(count, dtype=np.float32)
    ramp_n = max(1, int(ramp * RATE))
    for start, end in intervals:
        a = max(0, int(start * RATE) - ramp_n)
        b = min(count, int(end * RATE) + ramp_n)
        if b <= a:
            continue
        segment = np.full(b - a, low, dtype=np.float32)
        rise = min(ramp_n, len(segment))
        segment[:rise] = np.minimum(segment[:rise], np.linspace(1, low, rise, dtype=np.float32))
        segment[-rise:] = np.maximum(segment[-rise:], np.linspace(low, 1, rise, dtype=np.float32))
        gain[a:b] = np.minimum(gain[a:b], segment)
    return gain


def movement_effects(timeline: dict) -> list[dict]:
    """Footsteps, hops, and wing flaps that follow the planned moves."""
    events = []
    for who, track in timeline["tracks"].items():
        for segment in track["segments"]:
            t0, t1, action = float(segment["t0"]), float(segment["t1"]), segment["action"]
            if t1 <= t0:
                continue
            step = {"walk": 0.42, "run": 0.24, "hop": 0.45, "fly": 0.3}.get(action)
            kind = {"walk": "step", "run": "step", "hop": "hop", "fly": "flap"}.get(action)
            if not step:
                continue
            at = t0 + (step if action == "hop" else 0.05)
            while at < t1:
                events.append({"time": round(at, 3), "kind": kind, "who": who})
                at += step
    return events


def build_soundtrack(timeline: dict, folder: Path) -> dict:
    folder = Path(folder)
    total = float(timeline["seconds"])
    count = int(round(total * RATE))
    music = np.zeros(count, dtype=np.float32)
    amb = np.zeros(count, dtype=np.float32)
    voice = np.zeros(count, dtype=np.float32)
    effects = np.zeros(count, dtype=np.float32)
    fade = 1.2
    for scene in timeline["scenes"]:
        start, end = float(scene["start"]), float(scene["end"])
        length = end - start + fade
        seed = 1000 + scene["index"] * 17
        piece = music_for_scene(scene["mood"], length, seed)
        piece *= _env(len(piece), fade, fade)
        _add(music, start - (fade / 2 if scene["index"] else 0), piece)
        glow = max([key[1] for key in scene.get("treeGlow") or [[0, 0]]])
        bed = ambience(scene["place"], scene["time"], scene.get("weather") or "clear", end - start, seed + 3, glow)
        bed *= _env(len(bed), 0.4, 0.4)
        _add(amb, start, bed)
    speech: list[tuple[float, float]] = []
    clips = timeline.get("clips") or []
    lines = [line for scene in timeline["scenes"] for line in scene["lines"]]
    if len(clips) != len(lines):
        raise RuntimeError("The narration clips do not match the story lines. The soundtrack was not mixed.")
    for line, clip in zip(lines, clips):
        data = _read_wav(folder / clip)
        _add(voice, float(line["start"]), data)
        speech.append((float(line["start"]), float(line["start"]) + len(data) / RATE))
    all_events = list(timeline.get("events") or []) + movement_effects(timeline)
    for number, event in enumerate(all_events):
        gain = 0.28 if event["kind"] in ("step", "flap", "hop") else 0.5
        _add(effects, float(event["time"]), sfx(event["kind"], seed=number), gain)
    music *= _ramp_gain(count, speech, 0.35)
    amb *= _ramp_gain(count, speech, 0.6)
    mix = voice * 1.0 + music * 0.55 + amb * 0.22 + effects * 0.45
    peak = float(np.max(np.abs(mix))) or 1.0
    mix *= 0.89 / peak
    raw = folder / "mix-raw.wav"
    _write_wav(raw, mix, channels=2)
    _write_wav(folder / "music.wav", music * 0.55 / max(peak, 1e-6))
    output = folder / "episode-audio.wav"
    result = subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(RATE), "-ac", "2", "-c:a", "pcm_s16le", str(output)],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0 or not output.is_file():
        raise RuntimeError((result.stderr or "").strip() or "FFmpeg could not level the soundtrack.")
    raw.unlink(missing_ok=True)
    with wave.open(str(output), "rb") as handle:
        seconds = handle.getnframes() / handle.getframerate()
    if abs(seconds - total) > 0.05:
        # loudnorm can add a few samples at the end; trim or pad to the exact length.
        data = _read_stereo(output)
        wanted = int(round(total * RATE))
        data = data[:wanted] if len(data) >= wanted else np.pad(data, (0, wanted - len(data)))
        _write_wav(output, data, channels=2)
        seconds = len(data) / RATE
    return {
        "path": str(output),
        "seconds": round(seconds, 3),
        "lines": len(lines),
        "speechSeconds": round(sum(end - start for start, end in speech), 2),
        "effects": len(all_events),
        "music": "original, synthesized on this machine",
        "upload": False,
    }


def _read_stereo(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as handle:
        data = np.frombuffer(handle.readframes(handle.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        if handle.getnchannels() == 2:
            data = data.reshape(-1, 2).mean(axis=1)
    return data
