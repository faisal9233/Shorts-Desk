"""Hindi narration for the kids studio. Free, local voices only.

Order of preference:
0. Kokoro-82M v1.0 (Apache 2.0, commercial use allowed) with its four Hindi voices, when
   kokoro-onnx is installed and every model file matches its published SHA-256.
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

# Kokoro-82M v1.0, ONNX export by onnx-community, pinned to one revision. Apache 2.0 weights,
# trained on permissive / non-copyrighted audio (model card). The Hindi voices are graded C by
# the author; they passed the pilot listening test on 2026-12-11.
KOKORO_REPO = "onnx-community/Kokoro-82M-v1.0-ONNX"
KOKORO_REVISION = "1939ad2a8e416c0acfeecc08a694d14ef25f2231"
KOKORO_LICENSE = "Apache 2.0 (Kokoro-82M v1.0; commercial use allowed)"
KOKORO_MODELS = {  # file name -> (bytes, sha256); the first one found is used
    "model_quantized.onnx": (92361116, "fbae9257e1e05ffc727e951ef9b9c98418e6d79f1c9b6b13bd59f5c9028a1478"),
    "model_fp16.onnx": (163234740, "ba4527a874b42b21e35f468c10d326fdff3c7fc8cac1f85e9eb6c0dfc35c334a"),
    "model.onnx": (325532232, "8fbea51ea711f2af382e88c833d9e288c6dc82ce5e98421ea61c058ce21a34cb"),
}
KOKORO_VOICES = {
    "hf_alpha": (522240, "040be6a4425411cc01fda5fd06693c76bfa78572632852bc8cda9c99232ffb56"),
    "hf_beta": (522240, "cd83ae0bb9b2e4e4fb92b4973bd8d1822ca0036d3c498bf4fc89aa8e33917cc7"),
    "hm_omega": (522240, "b02d9222d9ed00ce26b302173a862c2c93f96cc40b5c422b8d14910b9ff34137"),
    "hm_psi": (522240, "644daf88ba8aeb7bd08950bbdcd4453bb280864e49dc4df93fabc6be32e03f37"),
}
KOKORO_ID = "kokoro-82m-v1.0"
# Kokoro clips are levelled to this loudness, never above -1 dBFS at the peak.
KOKORO_TARGET_RMS_DB = -15.0
KOKORO_CEILING = 0.89
for _name in KOKORO_VOICES:
    VOICE_LICENSES[f"kokoro-{_name}"] = {"license": KOKORO_LICENSE, "commercial": True, "source": f"huggingface.co/{KOKORO_REPO} voices/{_name}.bin (Apache 2.0)"}
VOICE_LICENSES[KOKORO_ID] = {"license": KOKORO_LICENSE, "commercial": True, "source": f"huggingface.co/{KOKORO_REPO} (Apache 2.0), hexgrad/Kokoro-82M model card"}


def commercial_mode() -> bool:
    return os.environ.get("KIDS_COMMERCIAL_USE", "").strip().lower() in ("1", "true", "yes")


def voice_license(model: Path | str) -> dict:
    """Licence record for a voice model file. Unknown voices are never treated as commercial."""
    stem = Path(str(model)).name.removesuffix(".onnx")
    return VOICE_LICENSES.get(stem, {"license": "unknown (no licence on record)", "commercial": False, "source": ""})

# Each speaker gets a base voice, a pitch factor, and a speaking pace.
# The pitch shift keeps the measured duration of the line.
SPEAKERS = {
    "narrator": {"kokoro": "hf_beta", "voice": "female", "pitch": 1.0, "length": 1.0, "espeak_pitch": 50},
    "bunny": {"kokoro": "hm_psi", "voice": "male", "pitch": 1.22, "length": 0.98, "espeak_pitch": 70},
    "pip": {"kokoro": "hm_omega", "voice": "male", "pitch": 1.4, "length": 0.92, "espeak_pitch": 90},
    "momo": {"kokoro": "hm_omega", "voice": "male", "pitch": 0.94, "length": 1.06, "espeak_pitch": 35},
    "lulu": {"kokoro": "hf_alpha", "voice": "female", "pitch": 1.14, "length": 0.97, "espeak_pitch": 80},
    "tree": {"kokoro": "hm_psi", "voice": "male", "pitch": 0.84, "length": 1.12, "espeak_pitch": 20, "echo": True},
}


# How fast a line is spoken for its emotion (1.0 = the character's own pace).
EMOTION_PACE = {"excited": 1.07, "surprised": 1.05, "happy": 1.03, "proud": 1.0, "scared": 1.06, "worried": 0.96, "sad": 0.9, "calm": 1.0}
# Bumped whenever finish_voice changes, so earlier clips are spoken again.
FINISH_VERSION = "studio-2"


@dataclass
class VoicePlan:
    engine: str  # "kokoro", "piper" or "espeak"
    models: dict  # "female"/"male" -> Path
    piper_cli: str | None
    espeak: str | None
    license: str
    detail: str

    @property
    def commercial_use(self) -> bool:
        if self.engine == "espeak":
            return True
        return bool(self.models) and all(voice_license(name)["commercial"] for name in self.model_ids().values())

    def model_ids(self) -> dict:
        """Names recorded with the episode. Kokoro files are only named as Kokoro once their
        SHA-256 matched (plan_voices checks it), so the licence follows the verified files."""
        if self.engine == "kokoro":
            return {key: (KOKORO_ID if key == "model" else f"kokoro-{key}") for key in self.models}
        return {key: Path(path).name for key, path in self.models.items()}

    def describe(self) -> dict:
        return {
            "engine": self.engine,
            "language": "hi",
            "models": self.model_ids(),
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


def kokoro_dirs() -> list[Path]:
    override = os.environ.get("KIDS_KOKORO_DIR", "").strip()
    found = [Path(override)] if override else []
    return found + [folder / "kokoro" for folder in voice_dirs()]


def _sha256(path: Path) -> str:
    import hashlib

    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _verified(path: Path, size: int, sha: str) -> bool:
    return path.is_file() and path.stat().st_size == size and _sha256(path) == sha


def find_kokoro() -> dict:
    """The Kokoro model and the four Hindi voices, only if every file matches its published
    size and SHA-256. Returns {} when anything is missing or different."""
    for folder in kokoro_dirs():
        model = next((folder / name for name, (size, sha) in KOKORO_MODELS.items() if _verified(folder / name, size, sha)), None)
        if model is None:
            continue
        voices = {name: folder / f"{name}.bin" for name in KOKORO_VOICES}
        if all(_verified(path, *KOKORO_VOICES[name]) for name, path in voices.items()):
            return {"model": model, **voices}
    return {}


def _kokoro_module_available() -> bool:
    try:
        import kokoro_onnx  # noqa: F401
    except ImportError:
        return False
    return True


def kokoro_text(text: str) -> str:
    """The phonemizer drops the Hindi full stop, which runs sentences together."""
    return text.replace("॥", ".").replace("।", ".")


def level_kokoro(audio, target_db: float = KOKORO_TARGET_RMS_DB, ceiling: float = KOKORO_CEILING):
    """Bring a Kokoro clip to the narration loudness without letting the peak pass -1 dBFS."""
    import numpy as np

    audio = np.asarray(audio, dtype=np.float32)
    rms = float(np.sqrt(np.mean(np.square(audio)))) if audio.size else 0.0
    peak = float(np.max(np.abs(audio))) if audio.size else 0.0
    if rms <= 1e-6 or peak <= 1e-6:
        return audio
    gain = min(10 ** (target_db / 20) / rms, ceiling / peak)
    return audio * gain


def _kokoro_engine(plan: "VoicePlan"):
    key = ("kokoro", str(plan.models["model"]))
    engine = _LOADED.get(key)
    if engine is None:
        import logging
        import tempfile

        import numpy as np
        from kokoro_onnx import Kokoro

        logging.getLogger("kokoro_onnx").setLevel(logging.WARNING)
        styles = {name: np.fromfile(str(plan.models[name]), dtype=np.float32).reshape(-1, 1, 256) for name in KOKORO_VOICES}
        # kokoro-onnx wants a voices file; build one from the verified voice files.
        with tempfile.TemporaryDirectory() as folder:
            pack = Path(folder) / "voices-hindi.npz"
            np.savez(pack, **styles)
            engine = (Kokoro(str(plan.models["model"]), str(pack)), styles)
        _LOADED[key] = engine
    return engine


def _kokoro_wav(plan: "VoicePlan", speaker: str, text: str, output: Path, emotion: str = "calm") -> None:
    import numpy as np

    settings = SPEAKERS.get(speaker, SPEAKERS["narrator"])
    kokoro, styles = _kokoro_engine(plan)
    speed = EMOTION_PACE.get(emotion, 1.0) / float(settings["length"])
    audio, rate = kokoro.create(kokoro_text(text), voice=styles[settings["kokoro"]], speed=speed, lang="hi")
    pcm = (np.clip(level_kokoro(audio), -1.0, 1.0) * 32767).astype("<i2")
    with wave.open(str(output), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(int(rate))
        handle.writeframes(pcm.tobytes())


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
    piper_cli = find_piper_cli()
    espeak = find_espeak()
    force = os.environ.get("KIDS_HINDI_ENGINE", "").strip().lower()
    if force in ("", "kokoro"):
        kokoro = find_kokoro() if _kokoro_module_available() else {}
        if kokoro:
            detail = f"Kokoro-82M Hindi voices ({kokoro['model'].name}; " + ", ".join(KOKORO_VOICES) + ")"
            return VoicePlan("kokoro", kokoro, piper_cli, espeak, KOKORO_LICENSE, detail)
        if force == "kokoro":
            reason = "kokoro-onnx is not installed (pip install kokoro-onnx)" if not _kokoro_module_available() else "the Kokoro model and Hindi voices were not found with their published checksums in data/voices/kokoro"
            raise RuntimeError(f"KIDS_HINDI_ENGINE=kokoro, but {reason}.")
    models = find_hindi_models()
    if models and force in ("", "piper") and (_piper_module_available() or piper_cli):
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
        raise RuntimeError("KIDS_COMMERCIAL_USE is on and no commercially licensed natural Hindi voice is installed. Install the Kokoro Hindi voices (KIDS_KOKORO_DOWNLOAD=1 and pip install kokoro-onnx), or set KIDS_HINDI_ENGINE=espeak to accept the robotic eSpeak NG voice.")
    if espeak and espeak_has_hindi(espeak):
        return VoicePlan("espeak", {}, piper_cli, espeak, ESPEAK_LICENSE, "eSpeak NG Hindi voice. It sounds robotic; install the Piper Hindi voices for natural narration.")
    raise RuntimeError(
        "No Hindi voice is installed. Install the Kokoro Hindi voices in data/voices/kokoro (with pip install kokoro-onnx), "
        "or put hi_IN-priyamvada-medium.onnx and hi_IN-pratham-medium.onnx (with their .onnx.json files) in data/voices, "
        "or install eSpeak NG. The English Lessac voice is not used for Hindi."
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


def synthesize_raw(plan: VoicePlan, speaker: str, text: str, output: Path, emotion: str = "calm") -> None:
    """Write the voice's own WAV for one line, before pitch and level are set."""
    settings = SPEAKERS.get(speaker, SPEAKERS["narrator"])
    output.parent.mkdir(parents=True, exist_ok=True)
    if plan.engine == "kokoro":
        _kokoro_wav(plan, speaker, text, output, emotion)
    elif plan.engine == "piper":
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


_FILTERS: dict = {}


def has_filter(name: str, ffmpeg: str = "ffmpeg") -> bool:
    if (ffmpeg, name) not in _FILTERS:
        result = _run([ffmpeg, "-hide_banner", "-filters"])
        listing = (result.stdout or b"").decode("utf-8", "replace") if result.returncode == 0 else ""
        _FILTERS[(ffmpeg, name)] = any(row.split()[1:2] == [name] for row in listing.splitlines())
    return _FILTERS[(ffmpeg, name)]


# Broadcast-style voice chain: clean the low rumble, take out boxiness, add presence and air,
# tame "s" sounds, even out loud and soft words, and keep peaks under -1 dBFS.
STUDIO_CHAIN = [
    "highpass=f=80",
    "equalizer=f=280:t=q:w=1.0:g=-2.5",
    "equalizer=f=3200:t=q:w=1.2:g=2.5",
    "highshelf=f=9000:g=2",
    "deesser=i=0.35",
    "acompressor=threshold=0.08:ratio=3:attack=6:release=90:makeup=1.6",
    "alimiter=limit=0.89:level=false",
]


def voice_filters(speaker: str, rate: int, rubberband: bool) -> list[str]:
    """The ffmpeg filter chain for one character.

    A plain resample shift raises pitch and formants together, which sounds like a sped-up
    tape. With rubberband, half of the shift (in octaves) keeps the formants: the voice
    becomes higher and smaller, like a child or a little bird, but stays natural.
    """
    settings = SPEAKERS.get(speaker, SPEAKERS["narrator"])
    pitch = float(settings["pitch"])
    filters: list[str] = []
    if abs(pitch - 1.0) > 0.005:
        tract = pitch ** 0.5 if rubberband else pitch
        filters += [f"asetrate={int(rate * tract)}", f"aresample={rate}", f"atempo={1.0 / tract:.5f}"]
        if rubberband:
            filters.append(f"rubberband=pitch={pitch / tract:.5f}:formant=preserved:pitchq=quality")
    filters += STUDIO_CHAIN
    if settings.get("echo"):
        filters.append("aecho=0.8:0.6:70:0.22")
    filters.append(f"aresample={SAMPLE_RATE}")
    return filters


def finish_voice(raw: Path, output: Path, speaker: str, ffmpeg: str = "ffmpeg") -> None:
    """Character pitch, studio voice chain, same length, 44.1 kHz mono."""
    with wave.open(str(raw), "rb") as handle:
        rate = handle.getframerate()
    filters = voice_filters(speaker, rate, has_filter("rubberband", ffmpeg))
    result = _run([ffmpeg, "-y", "-v", "error", "-i", str(raw), "-af", ",".join(filters), "-ac", "1", "-c:a", "pcm_s16le", str(output)])
    if result.returncode != 0 or not output.is_file():
        raise RuntimeError("FFmpeg could not finish a narration clip.")
    match_level(output)


VOICE_TARGET_DB = -17.0  # every line, every character: the same speech loudness
VOICE_CEILING = 0.89  # -1 dBFS


def match_level(path: Path) -> None:
    """Bring a finished clip to the same speech level as every other line (pauses are not counted)."""
    with wave.open(str(path), "rb") as handle:
        params = handle.getparams()
        data = handle.readframes(handle.getnframes())
    try:
        import numpy as np
    except ImportError:  # the level stays as the chain left it
        return
    pcm = np.frombuffer(data, dtype="<i2").astype(np.float64) / 32768.0
    if not len(pcm):
        return
    hop = max(1, params.framerate // 50)  # 20 ms blocks
    blocks = pcm[: len(pcm) // hop * hop].reshape(-1, hop) if len(pcm) >= hop else pcm.reshape(1, -1)
    energy = (blocks ** 2).mean(axis=1)
    loud = energy[energy > energy.max() * 10 ** (-40 / 10)]
    rms = float(np.sqrt(loud.mean())) if len(loud) else 0.0
    peak = float(np.abs(pcm).max())
    if rms <= 0 or peak <= 0:
        return
    gain = min(10 ** (VOICE_TARGET_DB / 20) / rms, VOICE_CEILING / peak)
    out = (np.clip(pcm * gain, -1.0, 1.0) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as handle:
        handle.setparams(params)
        handle.writeframes(out.tobytes())


def wav_seconds(path: Path) -> float:
    with wave.open(str(path), "rb") as handle:
        return handle.getnframes() / float(handle.getframerate())


def phonemes(plan: VoicePlan, text: str, speaker: str) -> list[str]:
    """Phonemes for mouth shapes. Piper's own list when it can, then eSpeak, then the script itself."""
    from shorts_worker.kids.visemes import devanagari_phonemes

    settings = SPEAKERS.get(speaker, SPEAKERS["narrator"])
    if plan.engine == "kokoro":
        try:
            kokoro, _styles = _kokoro_engine(plan)
            ipa = kokoro.tokenizer.phonemize(kokoro_text(text), lang="hi")
            if ipa:
                return [char for char in ipa if not char.isspace() or char == " "]
        except Exception:  # noqa: BLE001 - fall back to the next source
            pass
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
