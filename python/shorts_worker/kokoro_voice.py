"""Kokoro text-to-speech (free, offline, Apache-2.0, commercial use allowed). Shared by both studios.

The model files are downloaded once into <folder> from the kokoro-onnx release on GitHub.
"""
import os, re, threading, urllib.request

import numpy as np

SR = 24000
RELEASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
FILES = {"kokoro-v1.0.int8.onnx": 80_000_000, "voices-v1.0.bin": 20_000_000}
_lock = threading.Lock()
_engines = {}


def ensure_files(folder, log=print):
    os.makedirs(folder, exist_ok=True)
    for name, smallest in FILES.items():
        path = os.path.join(folder, name)
        if os.path.exists(path) and os.path.getsize(path) >= smallest: continue
        log(f"Downloading the Kokoro voice file {name} (one time, about {smallest // 1_000_000 + 10} MB).")
        part = path + ".part"
        urllib.request.urlretrieve(f"{RELEASE}/{name}", part)
        if os.path.getsize(part) < smallest: raise RuntimeError(f"The download of {name} was cut short. It will try again.")
        os.replace(part, path)
    return folder


def engine(folder, log=print):
    with _lock:
        if folder not in _engines:
            ensure_files(folder, log)
            try:
                from kokoro_onnx import Kokoro  # type: ignore
            except ImportError as error:
                raise RuntimeError("The kokoro-onnx package is missing.") from error
            _engines[folder] = Kokoro(os.path.join(folder, "kokoro-v1.0.int8.onnx"), os.path.join(folder, "voices-v1.0.bin"))
        return _engines[folder]


def clean(text):
    """Words the voice reads badly, written the way they are said."""
    text = text.replace("\u2019", "'").replace("\u2014", ", ").replace("\u2013", " to ")
    text = re.sub(r"(\d),(\d{3})", r"\1\2", text)
    return re.sub(r"\s+", " ", text).strip()


def speak(folder, text, voice="am_michael", speed=1.0, log=print):
    """One line of speech as float32 samples at 24 kHz."""
    eng = engine(folder, log)
    lang = {"a": "en-us", "b": "en-gb", "h": "hi"}.get(voice[:1], "en-us")
    samples, rate = eng.create(clean(text), voice=voice, speed=speed, lang=lang)
    samples = np.asarray(samples, dtype=np.float32)
    if rate != SR: raise RuntimeError(f"Kokoro gave {rate} Hz; expected {SR}.")
    # Trim the silence Kokoro leaves at both ends, so our own pauses decide the pacing.
    loud = np.where(np.abs(samples) > 0.01)[0]
    if len(loud): samples = samples[max(0, loud[0] - 240): loud[-1] + 480]
    return samples
