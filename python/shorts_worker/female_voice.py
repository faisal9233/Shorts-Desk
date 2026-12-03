"""Offline female English narration.

Piper neural voices only. eSpeak is not called. A male voice is never selected.
The installed default, en_US-lessac-medium, is the published US English female
Lessac voice. A measured pitch below a female speaking range rejects the file.
"""

from __future__ import annotations

import json
import os
import shutil
import struct
import subprocess
import sys
import wave
from dataclasses import dataclass
from pathlib import Path

from shorts_worker.render import wav_is_speech

# Published single-speaker female English Piper models. Male models are absent on purpose.
FEMALE_MODELS: dict[str, tuple[str, str]] = {
    "en_US-lessac-medium": ("en-US", "Lessac"),
    "en_US-lessac-high": ("en-US", "Lessac"),
    "en_US-amy-medium": ("en-US", "Amy"),
    "en_US-amy-low": ("en-US", "Amy"),
    "en_US-ljspeech-medium": ("en-US", "LJ Speech"),
    "en_US-ljspeech-high": ("en-US", "LJ Speech"),
    "en_GB-alba-medium": ("en-GB", "Alba"),
    "en_GB-cori-medium": ("en-GB", "Cori"),
    "en_GB-cori-high": ("en-GB", "Cori"),
    "en_GB-jenny_dioco-medium": ("en-GB", "Jenny Dioco"),
    "en_GB-southern_english_female-low": ("en-GB", "Southern English Female"),
}

PREFERRED = (
    "en_US-lessac-medium",
    "en_US-lessac-high",
    "en_US-amy-medium",
    "en_GB-cori-medium",
    "en_US-ljspeech-medium",
    "en_GB-alba-medium",
    "en_GB-jenny_dioco-medium",
    "en_US-amy-low",
    "en_US-ljspeech-high",
    "en_GB-cori-high",
    "en_GB-southern_english_female-low",
)

PITCH_FLOOR_HZ = 160
CHECK_SENTENCE = "The light is low, and the shadow grows longer."
REFUSAL = "A female English voice was not used. eSpeak was not used. A male voice was not used."


@dataclass(frozen=True)
class FemaleVoice:
    model_id: str
    name: str
    language: str
    gender: str
    onnx: Path
    pitch_hz: float

    def as_dict(self) -> dict:
        return {"id": self.model_id, "name": self.name, "gender": self.gender, "language": self.language}


def voice_root() -> Path:
    override = os.environ.get("SHORTS_VOICE_DIR")
    if override:
        return Path(override)
    return Path.cwd() / "data" / "voices"


def find_piper() -> Path | None:
    override = os.environ.get("SHORTS_PIPER")
    candidates: list[Path] = []
    if override:
        candidates.append(Path(override))
    root = Path.cwd() / "tools" / "piper"
    candidates.extend(
        [
            root / "piper.exe",
            root / "piper",
            root / "piper" / "piper.exe",
            root / "piper" / "piper",
        ]
    )
    for name in ("piper", "piper.exe"):
        found = shutil.which(name)
        if found:
            candidates.append(Path(found))
    for path in candidates:
        if path.is_file():
            return path
    return None


def _config_is_female_english(model_id: str, config_path: Path) -> None:
    if model_id not in FEMALE_MODELS:
        raise RuntimeError(f"{model_id} is not a female English voice. {REFUSAL}")
    try:
        data = json.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"The voice file for {model_id} could not be read. {REFUSAL}") from exc
    language = str((data.get("espeak") or {}).get("voice") or "")
    dataset = str(data.get("dataset") or "")
    blob = f"{model_id} {dataset}".lower()
    if not language.lower().startswith("en"):
        raise RuntimeError(f"{model_id} is not an English voice. {REFUSAL}")
    if "male" in blob.split() or "male" in blob.replace("-", " ").replace("_", " ").split():
        raise RuntimeError(f"{model_id} is not a female voice. {REFUSAL}")


def _candidate(root: Path, model_id: str) -> tuple[Path, Path] | None:
    folders = [root, root / model_id]
    for folder in folders:
        onnx = folder / f"{model_id}.onnx"
        config = folder / f"{model_id}.onnx.json"
        if onnx.is_file() and config.is_file() and onnx.stat().st_size > 1_000_000:
            return onnx, config
    return None


def measure_pitch(path: Path) -> float | None:
    with wave.open(str(path), "rb") as handle:
        if handle.getnchannels() != 1 or handle.getsampwidth() != 2:
            return None
        rate = handle.getframerate()
        frames = handle.readframes(handle.getnframes())
    count = len(frames) // 2
    if count < rate // 2:
        return None
    samples = struct.unpack("<" + "h" * count, frames[: count * 2])
    window = int(rate * 0.04)
    hop = int(rate * 0.02)
    min_lag = int(rate / 350)
    max_lag = int(rate / 80)
    pitches: list[float] = []
    for start in range(0, count - window - max_lag, hop):
        chunk = samples[start : start + window]
        energy = sum(sample * sample for sample in chunk) / window
        if energy < 250_000:
            continue
        best = 0
        best_lag = 0
        for lag in range(min_lag, max_lag, 2):
            score = 0
            for index in range(0, window - lag, 4):
                score += chunk[index] * chunk[index + lag]
            if score > best:
                best = score
                best_lag = lag
        if best_lag:
            pitches.append(rate / best_lag)
    if len(pitches) < 8:
        return None
    pitches.sort()
    return pitches[len(pitches) // 2]


def synthesize(text: str, wav: Path, voice: FemaleVoice) -> None:
    spoken = " ".join(text.split())
    if not spoken:
        raise RuntimeError(f"There was no narration to speak. {REFUSAL}")
    wav.parent.mkdir(parents=True, exist_ok=True)
    binary = find_piper()
    binary_error = ""
    if binary is not None:
        try:
            completed = subprocess.run(
                [str(binary), "--model", str(voice.onnx), "--output_file", str(wav)],
                input=spoken,
                capture_output=True,
                text=True,
                timeout=90,
            )
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(f"The female voice {voice.model_id} took too long. {REFUSAL}") from exc
        if completed.returncode == 0 and wav.exists() and wav_is_speech(wav):
            return
        binary_error = (completed.stderr or completed.stdout or "Piper did not write the narration.").strip()
    try:
        _synthesize_module(spoken, wav, voice)
    except RuntimeError:
        if binary_error:
            raise RuntimeError(f"The female voice {voice.model_id} did not speak. {binary_error} {REFUSAL}") from None
        raise
    if not wav.exists() or not wav_is_speech(wav):
        detail = binary_error or "The female voice produced no audible speech."
        raise RuntimeError(f"{detail} {REFUSAL}")


_LOADED: dict[str, object] = {}


def _synthesize_module(text: str, wav: Path, voice: FemaleVoice) -> None:
    try:
        import warnings

        warnings.filterwarnings("ignore", category=DeprecationWarning)
        from piper import PiperVoice
    except ImportError as exc:
        raise RuntimeError(f"Piper is not installed, so the female voice could not speak. {REFUSAL}") from exc
    key = str(voice.onnx)
    loaded = _LOADED.get(key)
    if loaded is None:
        loaded = PiperVoice.load(key)
        _LOADED[key] = loaded
    with wave.open(str(wav), "wb") as handle:
        loaded.synthesize_wav(text, handle)


def _confirm_pitch(model_id: str, onnx: Path, language: str, name: str) -> FemaleVoice:
    cache_path = onnx.parent / f"{model_id}.pitch.json"
    size = onnx.stat().st_size
    if cache_path.is_file():
        try:
            cached = json.loads(cache_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            cached = {}
        if cached.get("bytes") == size and cached.get("ok") is True and float(cached.get("median") or 0) >= PITCH_FLOOR_HZ:
            return FemaleVoice(model_id, name, language, "F", onnx, float(cached["median"]))
        if cached.get("bytes") == size and cached.get("ok") is False:
            raise RuntimeError(f"{model_id} measured {cached.get('median')} Hz, which is not a female speaking pitch. {REFUSAL}")
    provisional = FemaleVoice(model_id, name, language, "F", onnx, 0)
    sample = onnx.parent / f"{model_id}.pitch.wav"
    synthesize(CHECK_SENTENCE, sample, provisional)
    median = measure_pitch(sample)
    sample.unlink(missing_ok=True)
    ok = median is not None and median >= PITCH_FLOOR_HZ
    cache_path.write_text(json.dumps({"bytes": size, "median": median, "ok": ok}), encoding="utf-8")
    if not ok:
        raise RuntimeError(f"{model_id} measured {median} Hz, which is not a female speaking pitch. {REFUSAL}")
    return FemaleVoice(model_id, name, language, "F", onnx, float(median))


def select_piper_female() -> FemaleVoice:
    root = voice_root()
    problems: list[str] = []
    for model_id in PREFERRED:
        found = _candidate(root, model_id)
        if found is None:
            continue
        onnx, config = found
        language, name = FEMALE_MODELS[model_id]
        try:
            _config_is_female_english(model_id, config)
            return _confirm_pitch(model_id, onnx, language, name)
        except RuntimeError as exc:
            problems.append(str(exc))
    detail = problems[-1] if problems else f"No female English Piper voice is installed in {root}."
    raise RuntimeError(f"{detail} {REFUSAL}")


def main() -> int:
    try:
        voice = select_piper_female()
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 1
    print(json.dumps({"ok": True, "id": voice.model_id, "name": voice.name, "gender": voice.gender, "language": voice.language, "pitchHz": round(voice.pitch_hz, 1)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
