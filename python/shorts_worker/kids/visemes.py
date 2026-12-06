"""Mouth shapes timed to a Piper narration clip.

The Lessac voice used here does not return sample alignments. The phoneme list
is the one Piper speaks, and each phoneme takes a share of the real clip length.
"""

from __future__ import annotations

VOWEL_OPEN = set("aɑɒɐæʌ")
VOWEL_WIDE = set("eɛɪi")
VOWEL_ROUND = set("oɔuʊ")
CLOSED = set("mbp")
TEETH = set("fv")


def shape_for(phoneme: str) -> str:
    text = phoneme.strip().lower()
    if not text or text in {"ˈ", "ˌ", ".", ",", "!", "?", " "}:
        return "rest"
    if any(char in CLOSED for char in text):
        return "closed"
    if any(char in TEETH for char in text):
        return "teeth"
    if any(char in VOWEL_ROUND for char in text):
        return "oh"
    if any(char in VOWEL_WIDE for char in text):
        return "ee"
    if any(char in VOWEL_OPEN for char in text):
        return "ah"
    if any(char in "əɜ" for char in text):
        return "ah"
    return "small"


def weight_for(phoneme: str) -> float:
    if phoneme == " ":
        return 0.35
    if phoneme.strip() in {"ˈ", "ˌ", ".", ",", "!", "?"}:
        return 0.12
    if shape_for(phoneme) in {"ah", "ee", "oh"}:
        return 1.45
    if shape_for(phoneme) == "closed":
        return 0.7
    return 0.55


_OPEN = {"rest": 0, "teeth": 1, "closed": 1, "small": 2, "ee": 3, "oh": 4, "ah": 5}


def schedule(phonemes: list[str], start: float, duration: float, fps: int = 24) -> list[dict[str, int | str]]:
    if duration <= 0 or fps < 1:
        raise RuntimeError("A narration clip needs a duration and a frame rate.")
    weights = [weight_for(phoneme) for phoneme in phonemes] or [1.0]
    total = sum(weights) or 1.0
    cursor = start
    chosen: dict[int, str] = {}
    source = phonemes or [" "]
    for phoneme, weight in zip(source, weights):
        frame = max(1, int(cursor * fps) + 1)
        shape = shape_for(phoneme)
        previous = chosen.get(frame)
        if previous is None or _OPEN[shape] >= _OPEN[previous]:
            chosen[frame] = shape
        cursor += duration * weight / total
    rest = max(1, int((start + duration) * fps) + 1)
    chosen[rest] = "rest"
    return [{"frame": frame, "shape": chosen[frame]} for frame in sorted(chosen)]


def phonemes_for(text: str, model: str) -> list[str]:
    try:
        from piper.voice import PiperVoice
    except ImportError:
        from piper_tts.voice import PiperVoice
    voice = PiperVoice.load(model)
    sentences = voice.phonemize(text)
    phones: list[str] = []
    for sentence in sentences:
        phones.extend(sentence)
    return phones
