"""Hindi narration for the kids studio. Free, local voices only.

Order of preference:
1. Piper with the official Hindi voices from rhasspy/piper-voices
   (hi_IN-priyamvada-medium for the narrator and girls, hi_IN-pratham-medium
   for the boys and the tree). Both are CC BY-NC-SA 4.0: free, but NOT for
   commercial use. The report says so on every episode.
2. eSpeak NG with its Hindi voice (GPL software; the audio it makes is yours).
   It is robotic, but commercially safe.

The English Lessac voice is never used for Hindi text.

Monetized channels: set KIDS_COMMERCIAL_USE=1. Narration then refuses every voice whose
licence is not recorded below as allowing commercial use, and it does not silently fall back
to eSpeak (choose that yourself with KIDS_HINDI_ENGINE=espeak).
"""

from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import sys
import wave
from dataclasses import dataclass
from pathlib import Path

SAMPLE_RATE = 44100

HINDI_VOICES = {
    "female": "hi_IN-priyamvada-medium",
    "male": "hi_IN-pratham-medium",
}
HINDI_VOICE_BYTES = 63516050
HINDI_VOICE_LICENSE = "CC BY-NC-SA 4.0 (non-commercial)"

# What each voice's own model card says (checked 2026-12-11). commercial: True only when the
# licence of the model and of its training data was read and allows commercial use.
VOICE_LICENSES = {
    "hi_IN-priyamvada-medium": {"license": "CC BY-NC-SA 4.0 (non-commercial)", "commercial": False, "source": "rhasspy/piper-voices hi/hi_IN/priyamvada/medium/MODEL_CARD"},
    "hi_IN-pratham-medium": {"license": "CC BY-NC-SA 4.0 (non-commercial)", "commercial": False, "source": "rhasspy/piper-voices hi/hi_IN/pratham/medium/MODEL_CARD"},
    "hi_IN-rohan-medium": {"license": "IIT Madras Indic TTS licence (not yet read)", "commercial": False, "source": "rhasspy/piper-voices hi/hi_IN/rohan/medium/MODEL_CARD"},
}
ESPEAK_LICENSE = "eSpeak NG (GPL-3.0 program; generated audio is free to use)"


def commercial_mode() -> bool:
    return os.environ.get("KIDS_COMMERCIAL_USE", "").strip().lower() in ("1", "true", "yes")


def voice_license(model: Path | str) -> dict:
    """Licence record for a voice model file. Unknown voices are never treated as commercial."""
    stem = Path(str(model)).name.removesuffix(".onnx")
    return VOICE_LICENSES.get(stem, {"license": "unknown (no licence on record)", "commercial": False, "source": ""})

# Each speaker gets a base voice, a pitch factor, and a speaking pace.
# The pitch shift keeps the measured duration of the line.
SPEAKERS = {
    "narrator": {"voice": "female", "pitch": 1.0, "length": 1.0, "espeak_pitch": 50},
    "bunny": {"voice": "male", "pitch": 1.22, "length": 0.98, "espeak_pitch": 70},
    "pip": {"voice": "male", "pitch": 1.4, "length": 0.92, "espeak_pitch": 90},
    "momo": {"voice": "male", "pitch": 0.94, "length": 1.06, "espeak_pitch": 35},
    "lulu": {"voice": "female", "pitch": 1.14, "length": 0.97, "espeak_pitch": 80},
    "tree": {"voice": "male", "pitch": 0.84, "length": 1.12, "espeak_pitch": 20, "echo": True},
}


@dataclass
class VoicePlan:
    engine: str  # "piper" or "espeak"
    models: dict  # "female"/"male" -> Path
    piper_cli: str | None
    espeak: str | None
    license: str
    detail: str

    @property
    def commercial_use(self) -> bool:
        if self.engine == "espeak":
            return True
        return bool(self.models) and all(voice_license(path)["commercial"] for path in self.models.values())

    def describe(self) -> dict:
        return {
            "engine": self.engine,
            "language": "hi",
            "models": {key: Path(path).name for key, path in self.models.items()},
            "license": self.license,
            "commercialUse": self.commercial_use,
            "commercialMode": commercial_mode(),
            "detail": self.detail,
        }


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def voice_dirs() -> list[Path]:
    dirs: list[Path] = []
    for name in ("KIDS_HINDI_VOICE_DIR", "SHORTS_VOICE_DIR"):
        value = os.environ.get(name, "").strip()
        if value:
            dirs.append(Path(value))
    dirs.append(Path.cwd() / "data" / "voices")
    dirs.append(_repo_root() / "data" / "voices")
    unique: list[Path] = []
    for item in dirs:
        if item not in unique:
            unique.append(item)
    return unique


def find_hindi_models() -> dict:
    """Return the Hindi Piper models that are really on disk, with their config files."""
    found: dict = {}
    for role, name in HINDI_VOICES.items():
        override = os.environ.get(f"KIDS_HINDI_{role.upper()}_MODEL", "").strip()
        candidates = [Path(override)] if override else [folder / f"{name}.onnx" for folder in voice_dirs()]
        for path in candidates:
            config = path.with_suffix(path.suffix + ".json")
            if path.is_file() and path.stat().st_size > 1_000_000 and config.is_file():
                try:
                    language = json.loads(config.read_text(encoding="utf-8")).get("language", {}).get("code", "")
                except (OSError, ValueError):
                    language = ""
                if str(language).lower().startswith("hi"):
                    found[role] = path
                    break
    return found


def _piper_module():
    """piper-tts 1.4+ is imported as piper_tts; older releases only as piper (gone in 2.0)."""
    import importlib

    for name in ("piper_tts", "piper"):
        try:
            return importlib.import_module(name)
        except ImportError:
            continue
    return None


def _piper_module_available() -> bool:
    return _piper_module() is not None


def find_piper_cli() -> str | None:
    chosen = os.environ.get("SHORTS_PIPER", "").strip()
    if chosen and Path(chosen).is_file():
        return chosen
    on_path = shutil.which("piper")
    if on_path:
        return on_path
    for candidate in (_repo_root() / "tools" / "piper" / "piper.exe", Path.cwd() / "tools" / "piper" / "piper.exe"):
        if candidate.is_file():
            return str(candidate)
    return None


def find_espeak() -> str | None:
    chosen = os.environ.get("SHORTS_ESPEAK", "").strip()
    if chosen and Path(chosen).is_file():
        return chosen
    for name in ("espeak-ng", "espeak"):
        found = shutil.which(name)
        if found:
            return found
    for candidate in (r"C:\Program Files\eSpeak NG\espeak-ng.exe", r"C:\Program Files (x86)\eSpeak NG\espeak-ng.exe"):
        if Path(candidate).is_file():
            return candidate
    return None


def espeak_has_hindi(binary: str) -> bool:
    try:
        result = subprocess.run([binary, "--voices=hi"], capture_output=True, text=True, timeout=20, check=False)
    except (OSError, subprocess.SubprocessError):
        return False
    return result.returncode == 0 and any(line.split()[1:2] == ["hi"] for line in result.stdout.splitlines()[1:] if line.split())


def plan_voices() -> VoicePlan:
    models = find_hindi_models()
    piper_cli = find_piper_cli()
    espeak = find_espeak()
    force = os.environ.get("KIDS_HINDI_ENGINE", "").strip().lower()
    if models and force != "espeak" and (_piper_module_available() or piper_cli):
        if "female" not in models:
            models["female"] = models["male"]
        if "male" not in models:
            models["male"] = models["female"]
        detail = "Piper Hindi voices: " + ", ".join(sorted({Path(path).name for path in models.values()}))
        licenses = sorted({voice_license(path)["license"] for path in models.values()})
        plan = VoicePlan("piper", models, piper_cli, espeak, "; ".join(licenses), detail)
        if commercial_mode() and not plan.commercial_use:
            raise RuntimeError(
                "KIDS_COMMERCIAL_USE is on, but the installed Hindi voices are not cleared for commercial use ("
                + "; ".join(licenses)
                + "). Install a commercially licensed Hindi voice, or choose eSpeak NG yourself with KIDS_HINDI_ENGINE=espeak."
            )
        return plan
    if commercial_mode() and force != "espeak":
        raise RuntimeError("KIDS_COMMERCIAL_USE is on and no commercially licensed natural Hindi voice is installed. Set KIDS_HINDI_ENGINE=espeak to accept the robotic eSpeak NG voice.")
    if espeak and espeak_has_hindi(espeak):
        return VoicePlan("espeak", {}, piper_cli, espeak, ESPEAK_LICENSE, "eSpeak NG Hindi voice. It sounds robotic; install the Piper Hindi voices for natural narration.")
    raise RuntimeError(
        "No Hindi voice is installed. Put hi_IN-priyamvada-medium.onnx and hi_IN-pratham-medium.onnx "
        "(with their .onnx.json files) in data/voices, or install eSpeak NG. The English Lessac voice is not used for Hindi."
    )


_LOADED: dict = {}


def _piper_wav_bytes(model: Path, text: str, length_scale: float) -> bytes:
    piper = _piper_module()
    PiperVoice = piper.PiperVoice

    key = str(model)
    voice = _LOADED.get(key)
    if voice is None:
        voice = PiperVoice.load(str(model))
        _LOADED[key] = voice
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as handle:
        if hasattr(voice, "synthesize_wav"):
            config_type = getattr(piper, "SynthesisConfig", None) or getattr(getattr(piper, "config", None), "SynthesisConfig", None)
            if config_type is not None:
                voice.synthesize_wav(text, handle, syn_config=config_type(length_scale=length_scale))
            else:
                voice.synthesize_wav(text, handle)
        else:
            voice.synthesize(text, handle, length_scale=length_scale)
    return buffer.getvalue()


def _run(command: list[str], **kwargs) -> subprocess.CompletedProcess:
    return subprocess.run(command, capture_output=True, check=False, **kwargs)


def synthesize_raw(plan: VoicePlan, speaker: str, text: str, output: Path) -> None:
    """Write the voice's own WAV for one line, before pitch and level are set."""
    settings = SPEAKERS.get(speaker, SPEAKERS["narrator"])
    output.parent.mkdir(parents=True, exist_ok=True)
    if plan.engine == "piper":
        model = Path(plan.models[settings["voice"]])
        if _piper_module_available():
            output.write_bytes(_piper_wav_bytes(model, text, float(settings["length"])))
        else:
            if not plan.piper_cli:
                raise RuntimeError("Piper is not installed. The Hindi line was not spoken.")
            result = _run(
                [plan.piper_cli, "-m", str(model), "-c", str(model.with_suffix(model.suffix + ".json")), "-f", str(output), "--length_scale", str(settings["length"])],
                input=(text + "\n").encode("utf-8"),
            )
            if result.returncode != 0:
                raise RuntimeError((result.stderr or b"").decode("utf-8", "replace").strip() or "Piper did not speak the line.")
    else:
        if not plan.espeak:
            raise RuntimeError("eSpeak NG is not installed. The Hindi line was not spoken.")
        result = _run([plan.espeak, "-v", "hi", "-s", "135", "-p", str(settings["espeak_pitch"]), "-w", str(output), text])
        if result.returncode != 0:
            raise RuntimeError("eSpeak NG did not speak the Hindi line.")
    if not output.is_file() or output.stat().st_size < 1000:
        raise RuntimeError("The voice did not write any audio for a Hindi line.")


def finish_voice(raw: Path, output: Path, speaker: str, ffmpeg: str = "ffmpeg") -> None:
    """Shift the pitch for the character, keep the length, and write 44.1 kHz mono."""
    settings = SPEAKERS.get(speaker, SPEAKERS["narrator"])
    pitch = float(settings["pitch"])
    with wave.open(str(raw), "rb") as handle:
        rate = handle.getframerate()
    filters = []
    if abs(pitch - 1.0) > 0.005:
        filters.append(f"asetrate={int(rate * pitch)}")
        filters.append(f"aresample={rate}")
        filters.append(f"atempo={1.0 / pitch:.5f}")
    if settings.get("echo"):
        filters.append("aecho=0.8:0.6:70:0.22")
    filters.append(f"aresample={SAMPLE_RATE}")
    result = _run([ffmpeg, "-y", "-v", "error", "-i", str(raw), "-af", ",".join(filters), "-ac", "1", "-c:a", "pcm_s16le", str(output)])
    if result.returncode != 0 or not output.is_file():
        raise RuntimeError("FFmpeg could not finish a narration clip.")


def wav_seconds(path: Path) -> float:
    with wave.open(str(path), "rb") as handle:
        return handle.getnframes() / float(handle.getframerate())


def phonemes(plan: VoicePlan, text: str, speaker: str) -> list[str]:
    """Phonemes for mouth shapes. Piper's own list when it can, then eSpeak, then the script itself."""
    from shorts_worker.kids.visemes import devanagari_phonemes

    settings = SPEAKERS.get(speaker, SPEAKERS["narrator"])
    if plan.engine == "piper" and _piper_module_available():
        try:
            PiperVoice = _piper_module().PiperVoice

            model = str(plan.models[settings["voice"]])
            voice = _LOADED.get(model) or PiperVoice.load(model)
            _LOADED[model] = voice
            phones: list[str] = []
            for sentence in voice.phonemize(text):
                phones.extend(sentence)
            if phones:
                return phones
        except Exception:  # noqa: BLE001 - fall back to the next source
            pass
    if plan.espeak:
        result = _run([plan.espeak, "-q", "-v", "hi", "--ipa", text])
        ipa = (result.stdout or b"").decode("utf-8", "replace").strip()
        if result.returncode == 0 and ipa:
            return [char for char in ipa if not char.isspace() or char == " "]
    return devanagari_phonemes(text)


def check(save: Path | None = None) -> dict:
    """Small self-check used by the Windows preflight. It speaks one short Hindi line,
    and keeps the WAV at `save` when given so a person can listen to it."""
    plan = plan_voices()
    import tempfile

    with tempfile.TemporaryDirectory() as folder:
        raw = Path(folder) / "raw.wav"
        done = Path(folder) / "done.wav"
        synthesize_raw(plan, "narrator", "नमस्ते बच्चो। आज हम एक नई कहानी सुनेंगे।", raw)
        finish_voice(raw, done, "narrator")
        seconds = wav_seconds(done)
        if save is not None:
            save.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(done, save)
    report = plan.describe()
    report["sampleSeconds"] = round(seconds, 3)
    report["ok"] = seconds > 0.3
    if save is not None:
        report["sample"] = str(save)
    return report


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    save = Path(argv[argv.index("--save") + 1]) if "--save" in argv and argv.index("--save") + 1 < len(argv) else None
    try:
        print(json.dumps(check(save), ensure_ascii=False))
    except (RuntimeError, OSError) as exc:
        print(json.dumps({"ok": False, "detail": str(exc)}, ensure_ascii=False))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
