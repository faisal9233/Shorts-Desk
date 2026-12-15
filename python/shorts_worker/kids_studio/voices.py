"""Character voices with Piper (free, offline). Models are downloaded once into data/voices."""
import hashlib, re, os, shutil, subprocess, urllib.request, wave
import numpy as np

SR = 22050
HF = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US"
MODELS = {
    "en_US-lessac-high": f"{HF}/lessac/high/en_US-lessac-high.onnx",
    "en_US-libritts_r-medium": f"{HF}/libritts_r/medium/en_US-libritts_r-medium.onnx",
}
# who -> (model, speaker id, pitch ratio, length scale)
NARRATOR = ("en_US-lessac-high", None, 1.0, 1.05)
FAISAL = ("en_US-libritts_r-medium", 59, 1.08, 1.02)
ANIMALS = {
    "rabbit": ("en_US-libritts_r-medium", 167, 1.15, 1.0), "goat": ("en_US-libritts_r-medium", 81, 1.12, 1.05),
    "horse": ("en_US-libritts_r-medium", 141, 1.12, 1.0), "duck": ("en_US-libritts_r-medium", 66, 1.25, 1.0),
    "cat": ("en_US-libritts_r-medium", 43, 1.05, 1.08), "cow": ("en_US-libritts_r-medium", 132, 1.0, 1.15),
    "sheep": ("en_US-libritts_r-medium", 38, 1.1, 1.05), "chicken": ("en_US-libritts_r-medium", 9, 1.15, 1.0),
    "camel": ("en_US-libritts_r-medium", 132, 0.94, 1.1), "goose": ("en_US-libritts_r-medium", 66, 1.12, 1.0),
    "parrot": ("en_US-libritts_r-medium", 9, 1.3, 0.95), "bird": ("en_US-libritts_r-medium", 167, 1.3, 0.95),
}
VCHAIN = ("highpass=f=75,equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1.5:g=2.5,"
          "equalizer=f=9000:t=q:w=1:g=-3,acompressor=threshold=0.12:ratio=3:attack=8:release=120:makeup=1.6")


def _piper():
    try:
        from piper_tts import PiperVoice, SynthesisConfig  # type: ignore
    except ImportError:
        from piper import PiperVoice, SynthesisConfig  # type: ignore
    return PiperVoice, SynthesisConfig


def ensure_models(folder, log=print):
    os.makedirs(folder, exist_ok=True)
    for name, url in MODELS.items():
        for suffix in (".onnx", ".onnx.json"):
            path = os.path.join(folder, name + suffix)
            if os.path.exists(path) and os.path.getsize(path) > 0: continue
            log(f"Downloading the voice {name}{suffix} (one time).")
            tmp = path + ".part"
            with urllib.request.urlopen(url + (".json" if suffix.endswith(".json") else ""), timeout=120) as r, open(tmp, "wb") as f:
                shutil.copyfileobj(r, f)
            os.replace(tmp, path)


def _read(path):
    with wave.open(path) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        sr = w.getframerate()
    if sr != SR: x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x).astype(np.float32)
    return x


class Voices:
    def __init__(self, folder, cache, ffmpeg="ffmpeg", log=print):
        self.folder = folder; self.cache = cache; self.ffmpeg = ffmpeg; self.log = log
        os.makedirs(cache, exist_ok=True)
        ensure_models(folder, log)
        self._loaded = {}
        filters = subprocess.run([ffmpeg, "-hide_banner", "-filters"], capture_output=True, text=True).stdout
        self.rubberband = " rubberband " in filters

    def spec(self, who, kind):
        if who == "Narrator": return NARRATOR
        if who == "Faisal": return FAISAL
        return ANIMALS.get(kind, ANIMALS["rabbit"])

    def _say(self, who, text):
        t = text
        if who not in ("Narrator", "Faisal"): t = t.replace("Faisal", "Fy-sal")
        t = t.replace("Gigi", "Jee-jee").replace("MooMoo", "Moo-moo")
        # The letter A said on its own ("A is for apple", "A, A, apple!") must sound like "ay", not the word "a".
        t = re.sub(r"\bA\b(?=\s*[,!.?]|\s+is for|\s+a\b|$)", "Ay", t)
        return t

    def line(self, who, text, kind):
        model, spk, pitch, length = self.spec(who, kind)
        text = self._say(who, text)
        key = hashlib.md5(f"{model}|{spk}|{pitch}|{length}|{text}|v1".encode()).hexdigest()[:16]
        final = os.path.join(self.cache, key + ".wav")
        if not os.path.exists(final):
            raw = os.path.join(self.cache, key + "_raw.wav")
            PiperVoice, SynthesisConfig = _piper()
            if model not in self._loaded: self._loaded[model] = PiperVoice.load(os.path.join(self.folder, model + ".onnx"))
            with wave.open(raw, "wb") as w:
                self._loaded[model].synthesize_wav(text, w, SynthesisConfig(speaker_id=spk, length_scale=length, noise_scale=0.6, noise_w_scale=0.8))
            if abs(pitch - 1) < 0.005: shift = ""
            elif self.rubberband: shift = f"rubberband=pitch={pitch}:formant=preserved,"
            else: shift = f"asetrate={int(SR * pitch)},aresample={SR},atempo={1 / pitch:.4f},"
            subprocess.run([self.ffmpeg, "-y", "-loglevel", "error", "-i", raw, "-af", shift + VCHAIN + f",aresample={SR}", "-ac", "1", final], check=True)
            os.remove(raw)
        x = _read(final)
        nz = np.where(np.abs(x) > 0.012)[0]
        if len(nz): x = x[max(0, nz[0] - 1600): nz[-1] + 1800]
        loud = x[np.abs(x) > 0.02]
        x = x / (np.sqrt(np.mean(loud ** 2)) + 1e-6) * 0.16 if len(loud) else x
        fade = np.ones(len(x), np.float32); n = min(400, len(x) // 4); m = min(600, len(x) // 4)
        if n: fade[:n] = np.linspace(0, 1, n)
        if m: fade[-m:] = np.linspace(1, 0, m)
        return (x * fade).astype(np.float32)
