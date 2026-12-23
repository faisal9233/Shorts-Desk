"""Character voices with Kokoro (free, offline, Apache-2.0, so a monetised channel may use it).

The Kokoro model files are downloaded once into data/voices/kokoro (the same files Everyday Why uses).
The older Piper voices (lessac is research-only) are no longer used.
"""
import hashlib, re, os, subprocess, wave
import numpy as np

from .. import kokoro_voice

SR = 22050
# who -> (Kokoro voice, pitch ratio, speed)
NARRATOR = ("af_heart", 1.0, 0.95)
FAISAL = ("am_puck", 1.1, 1.0)
ANIMALS = {
    "rabbit": ("af_sky", 1.14, 1.0), "goat": ("am_echo", 1.1, 0.97),
    "horse": ("am_michael", 1.06, 1.0), "duck": ("af_nicole", 1.2, 1.0),
    "cat": ("af_bella", 1.08, 0.95), "cow": ("am_onyx", 1.0, 0.9),
    "sheep": ("af_sarah", 1.1, 0.97), "chicken": ("af_jessica", 1.16, 1.02),
    "camel": ("am_fenrir", 0.96, 0.92), "goose": ("af_kore", 1.12, 1.0),
    "parrot": ("af_nova", 1.25, 1.05), "bird": ("af_river", 1.25, 1.05),
}
VCHAIN = ("highpass=f=75,equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1.5:g=2.5,"
          "equalizer=f=9000:t=q:w=1:g=-3,acompressor=threshold=0.12:ratio=3:attack=8:release=120:makeup=1.6")


def write_wav(path, samples, sr):
    data = (np.clip(samples, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(data.tobytes())


def _read(path):
    with wave.open(path) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        sr = w.getframerate()
    if sr != SR: x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x).astype(np.float32)
    return x


class Voices:
    def __init__(self, folder, cache, ffmpeg="ffmpeg", log=print):
        self.folder = os.path.join(folder, "kokoro"); self.cache = cache; self.ffmpeg = ffmpeg; self.log = log
        os.makedirs(cache, exist_ok=True)
        kokoro_voice.ensure_files(self.folder, log)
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
        voice, pitch, speed = self.spec(who, kind)
        text = self._say(who, text)
        key = hashlib.md5(f"kokoro|{voice}|{pitch}|{speed}|{text}|v2".encode()).hexdigest()[:16]
        final = os.path.join(self.cache, key + ".wav")
        if not os.path.exists(final):
            raw = os.path.join(self.cache, key + "_raw.wav")
            write_wav(raw, kokoro_voice.speak(self.folder, text, voice=voice, speed=speed, log=self.log), kokoro_voice.SR)
            if abs(pitch - 1) < 0.005: shift = ""
            elif self.rubberband: shift = f"rubberband=pitch={pitch}:formant=preserved,"
            else: shift = f"asetrate={int(kokoro_voice.SR * pitch)},aresample={kokoro_voice.SR},atempo={1 / pitch:.4f},"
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
