import json
import math
import re
import struct
import subprocess
from pathlib import Path

from shorts_worker.voice import SelectedVoice, select_female_english

FONT_CANDIDATES = [
    Path("/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
    Path("/usr/share/fonts/truetype/macos/Inter-Regular.ttf"),
    Path("C:/Windows/Fonts/arial.ttf"),
    Path("C:/Windows/Fonts/segoeui.ttf"),
]


def find_font() -> Path:
    for path in FONT_CANDIDATES:
        if path.exists():
            return path
    raise FileNotFoundError("No TTF font was found for drawtext. Install Noto Sans or Arial and retry. No video was rendered.")


def wrap_lines(text: str, width: int, limit: int) -> str:
    words = text.replace("\n", " ").split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = word if not current else f"{current} {word}"
        if len(trial) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    clipped = lines[:limit]
    if len(lines) > limit and clipped:
        clipped[-1] = clipped[-1].rstrip(".") + "…"
    return "\n".join(clipped)


def stamp(seconds: float) -> str:
    millis = max(0, int(round(seconds * 1000)))
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def write_srt(scenes: list[dict], duration: float, path: Path) -> None:
    weights = [max(len(scene.get("narration") or ""), 1) for scene in scenes]
    total = sum(weights) or 1
    cursor = 0.0
    blocks: list[str] = []
    for index, scene in enumerate(scenes):
        end = duration if index == len(scenes) - 1 else cursor + duration * (weights[index] / total)
        text = (scene.get("heading") or scene.get("narration") or "").strip()
        blocks.append(f"{index + 1}\n{stamp(cursor)} --> {stamp(end)}\n{text}\n")
        cursor = end
    path.write_text("\n".join(blocks), encoding="utf-8")


def ffmpeg_path(path: Path) -> str:
    return str(path).replace("\\", "/").replace(":", "\\:")


def run(args: list[str]) -> subprocess.CompletedProcess[str]:
    completed = subprocess.run(args, capture_output=True, text=True)
    if completed.returncode != 0:
        tail = (completed.stderr or completed.stdout or "ffmpeg failed")[-1800:]
        raise RuntimeError(tail)
    return completed


def probe_duration(path: Path) -> float:
    completed = run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)]
    )
    return float(json.loads(completed.stdout)["format"]["duration"])


BRAND = "EVERYDAY WHY"
INSTRUCTION = re.compile(
    r"only what you supplied|walk through|leave out any number|your note says|plain explanation, then stop|production instruction|do not narrate",
    re.IGNORECASE,
)


def refuse_instruction(text: str) -> None:
    if INSTRUCTION.search(text or ""):
        raise RuntimeError("Internal production text was sent to the video. Rendering stopped. No text card was made.")
MOTIFS = {
    "heat": ("0x1A120E", "0xE25822", "0xE2A13A"),
    "water": ("0x0E1A22", "0x2E8C9A", "0x7ED0D8"),
    "sky": ("0x10182A", "0x3A6FE0", "0xD6E4FF"),
    "light": ("0x1A160E", "0xF0C14A", "0xFFF4D0"),
    "plant": ("0x10180F", "0x3E8F4A", "0xC6E6A8"),
    "sound": ("0x161222", "0x8A6AD8", "0xE4D8FF"),
    "body": ("0x1A1216", "0xC46A7A", "0xF3D0D4"),
    "earth": ("0x16140F", "0x8A6A3A", "0xE6D2A8"),
    "motion": ("0x12141C", "0x4C6FA8", "0xE2A13A"),
}
MOTIF_WORDS = {
    "heat": ("steam", "heat", "kettle", "boil", "fire", "warm", "hot"),
    "water": ("water", "ice", "rain", "float", "liquid", "wave", "ocean"),
    "sky": ("sky", "cloud", "air", "blue", "wind"),
    "light": ("light", "mirror", "sun", "color", "shadow", "reflect"),
    "plant": ("plant", "leaf", "tree", "green", "seed"),
    "sound": ("sound", "rattle", "noise", "echo", "hear"),
    "body": ("body", "breath", "heart", "skin", "eye"),
    "earth": ("rock", "soil", "metal", "ground", "earth"),
}


def motif_for(scene: dict) -> str:
    named = str(scene.get("kicker") or "").strip().lower()
    if named in MOTIFS:
        return named
    text = str(scene.get("narration") or "").lower()
    for name, words in MOTIF_WORDS.items():
        if any(word in text for word in words):
            return name
    return "motion"


def emphasis(text: str) -> str:
    words = [word.strip(".,!?;:\"'") for word in text.split()]
    long = [word for word in words if len(word) > 4]
    return (long[0] if long else (words[0] if words else "Why")).upper()


PLATE_W = 1280
PLATE_H = 2160
PLATES = {
    "heat": {"top": (32, 16, 12), "bottom": (86, 32, 16), "glow": (226, 96, 36), "accent": (242, 186, 78), "ink": (64, 28, 18)},
    "water": {"top": (8, 28, 42), "bottom": (10, 72, 86), "glow": (46, 150, 166), "accent": (150, 220, 224), "ink": (18, 48, 62)},
    "sky": {"top": (10, 18, 48), "bottom": (36, 78, 150), "glow": (246, 214, 140), "accent": (214, 228, 255), "ink": (20, 36, 78)},
    "light": {"top": (22, 16, 10), "bottom": (48, 32, 14), "glow": (255, 214, 110), "accent": (255, 244, 210), "ink": (72, 48, 18)},
    "plant": {"top": (10, 24, 14), "bottom": (18, 58, 28), "glow": (70, 150, 72), "accent": (198, 230, 150), "ink": (16, 42, 22)},
    "sound": {"top": (18, 14, 34), "bottom": (36, 24, 64), "glow": (150, 110, 220), "accent": (228, 214, 255), "ink": (36, 24, 58)},
    "body": {"top": (32, 16, 22), "bottom": (64, 28, 40), "glow": (210, 110, 124), "accent": (255, 214, 214), "ink": (72, 32, 42)},
    "earth": {"top": (22, 18, 12), "bottom": (58, 42, 24), "glow": (150, 110, 58), "accent": (230, 206, 150), "ink": (48, 34, 20)},
    "motion": {"top": (14, 16, 28), "bottom": (24, 32, 52), "glow": (70, 110, 170), "accent": (226, 168, 64), "ink": (24, 32, 52)},
}


def _gradient(width: int, height: int, top: tuple[int, int, int], bottom: tuple[int, int, int]) -> bytearray:
    buf = bytearray(width * height * 3)
    span = max(height - 1, 1)
    for y in range(height):
        mix = y / span
        color = bytes(int(top[channel] * (1 - mix) + bottom[channel] * mix) for channel in range(3))
        start = y * width * 3
        buf[start : start + width * 3] = color * width
    return buf


def _blend_disk(buf: bytearray, width: int, height: int, cx: float, cy: float, radius: float, color: tuple[int, int, int], strength: float) -> None:
    if radius <= 1 or strength <= 0:
        return
    radius_sq = radius * radius
    x0 = max(0, int(cx - radius))
    x1 = min(width, int(cx + radius) + 1)
    y0 = max(0, int(cy - radius))
    y1 = min(height, int(cy + radius) + 1)
    red, green, blue = color
    for y in range(y0, y1):
        dy = y - cy
        dy2 = dy * dy
        row = y * width
        for x in range(x0, x1):
            dx = x - cx
            dist = dy2 + dx * dx
            if dist >= radius_sq:
                continue
            fade = 1 - dist / radius_sq
            alpha = strength * fade * fade
            index = (row + x) * 3
            keep = 1 - alpha
            buf[index] = int(buf[index] * keep + red * alpha)
            buf[index + 1] = int(buf[index + 1] * keep + green * alpha)
            buf[index + 2] = int(buf[index + 2] * keep + blue * alpha)


def _solid_disk(buf: bytearray, width: int, height: int, cx: float, cy: float, radius: float, color: tuple[int, int, int]) -> None:
    _blend_disk(buf, width, height, cx, cy, radius, color, 1)
    inner = radius * 0.86
    radius_sq = inner * inner
    x0 = max(0, int(cx - inner))
    x1 = min(width, int(cx + inner) + 1)
    y0 = max(0, int(cy - inner))
    y1 = min(height, int(cy + inner) + 1)
    red, green, blue = color
    for y in range(y0, y1):
        dy2 = (y - cy) * (y - cy)
        row = y * width
        for x in range(x0, x1):
            if dy2 + (x - cx) * (x - cx) > radius_sq:
                continue
            index = (row + x) * 3
            buf[index] = red
            buf[index + 1] = green
            buf[index + 2] = blue


def _thick_line(buf: bytearray, width: int, height: int, x0: float, y0: float, x1: float, y1: float, color: tuple[int, int, int], thickness: int) -> None:
    steps = max(int(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5) // 5, 1)
    for step in range(steps + 1):
        mix = step / steps
        _blend_disk(buf, width, height, x0 + (x1 - x0) * mix, y0 + (y1 - y0) * mix, thickness, color, 0.95)


def _ring(buf: bytearray, width: int, height: int, cx: float, cy: float, radius: float, color: tuple[int, int, int]) -> None:
    for step in range(72):
        angle = step / 72 * 6.28318
        _blend_disk(buf, width, height, cx + radius * math.cos(angle), cy + radius * math.sin(angle), 7, color, 0.8)


def _paint_subject(buf: bytearray, motif: str, index: int, palette: dict) -> None:
    width, height = PLATE_W, PLATE_H
    glow, accent, ink = palette["glow"], palette["accent"], palette["ink"]
    cx, cy = 640, 760 + (index % 3) * 28
    if motif == "heat":
        lift = 120 if index % 5 == 3 else 0
        body = (186, 104, 52)
        lid = (228, 164, 86)
        _solid_disk(buf, width, height, cx, cy + 80, 150, body)
        _solid_disk(buf, width, height, cx, cy + 96, 62, (96, 48, 24))
        _solid_disk(buf, width, height, cx, cy - 150 - lift, 78, lid)
        _solid_disk(buf, width, height, cx, cy - 224 - lift, 16, accent)
        _thick_line(buf, width, height, cx + 120, cy + 10, cx + 290, cy - 80, body, 16)
        _solid_disk(buf, width, height, cx - 200, cy + 24, 30, body)
        if index % 5 != 1:
            for puff in range(6):
                _blend_disk(buf, width, height, cx + (puff % 2) * 22 - 10, cy - 250 - lift - puff * 52, 22 - puff * 2, accent, 0.42)
        return
    if motif == "water":
        _thick_line(buf, width, height, 180, cy + 80, width - 180, cy + 80, accent, 8)
        _blend_disk(buf, width, height, cx, cy - 40 - (index % 4) * 18, 110, glow, 0.9)
        _blend_disk(buf, width, height, cx, cy - 40 - (index % 4) * 18, 48, accent, 0.55)
        for step in range(14):
            _blend_disk(buf, width, height, 200 + step * 64, cy + 150 + (step % 3) * 16, 10, accent, 0.45)
        return
    if motif == "sky":
        _blend_disk(buf, width, height, 860, 620, 120, glow, 0.95)
        for speck in range(18):
            _blend_disk(buf, width, height, 160 + (speck * 67) % 980, 480 + (speck * 53) % 700, 4, accent, 0.8)
        return
    if motif == "light":
        _blend_disk(buf, width, height, cx, cy, 90, glow, 1)
        for spoke in range(8):
            angle = spoke / 8 * 6.28318
            _thick_line(buf, width, height, cx + 120 * math.cos(angle), cy + 120 * math.sin(angle), cx + 280 * math.cos(angle), cy + 280 * math.sin(angle), accent, 6)
        return
    if motif == "sound":
        for ring in range(4):
            _ring(buf, width, height, cx, cy, 90 + ring * 78 + index * 6, accent)
        _blend_disk(buf, width, height, cx, cy, 28, glow, 1)
        return
    if motif == "plant":
        _thick_line(buf, width, height, cx, cy + 220, cx, cy - 180, ink, 10)
        _blend_disk(buf, width, height, cx - 70, cy - 20, 70, glow, 0.9)
        _blend_disk(buf, width, height, cx + 74, cy - 90, 64, glow, 0.85)
        _blend_disk(buf, width, height, cx, cy - 210, 36, accent, 0.9)
        return
    _blend_disk(buf, width, height, cx, cy, 210, glow, 0.82)
    _blend_disk(buf, width, height, cx + 190, cy + 120, 84, accent, 0.75)
    _ring(buf, width, height, cx, cy, 300, accent)


def _rect(buf: bytearray, width: int, height: int, x: float, y: float, w: float, h: float, color: tuple[int, int, int]) -> None:
    x0, y0 = max(0, int(x)), max(0, int(y))
    x1, y1 = min(width, int(x + w)), min(height, int(y + h))
    red, green, blue = color
    for row in range(y0, y1):
        start = (row * width + x0) * 3
        end = (row * width + x1) * 3
        buf[start:end] = bytes((red, green, blue)) * (x1 - x0)


def _paint_shadow(buf: bytearray, stage: int) -> None:
    width, height = PLATE_W, PLATE_H
    _rect(buf, width, height, 0, 1480, width, 680, (86, 92, 78))
    _rect(buf, width, height, 0, 1480, width, 18, (120, 126, 104))
    suns = [(980, 360), (980, 360), (300, 820), (170, 1080), (210, 980)]
    lengths = [150, 150, 340, 620, 560]
    sun_x, sun_y = suns[min(stage, 4)]
    shadow = lengths[min(stage, 4)]
    _rect(buf, width, height, 600, 860, 80, 620, (92, 64, 48))
    _rect(buf, width, height, 680, 1460, shadow, 46, (42, 46, 40))
    _solid_disk(buf, width, height, sun_x, sun_y, 78, (255, 214, 90))
    _blend_disk(buf, width, height, sun_x, sun_y, 150, (255, 214, 90), 0.35)
    if stage == 1:
        _rect(buf, width, height, 680, 1452, 150, 62, (24, 26, 22))
    if stage >= 2:
        _thick_line(buf, width, height, sun_x, sun_y, 640, 860, (255, 236, 170), 4)
        _thick_line(buf, width, height, sun_x, sun_y, 680 + shadow, 1484, (255, 236, 170), 4)
    if stage == 4:
        _thick_line(buf, width, height, sun_x, sun_y, 640, 900, (255, 248, 210), 6)


def _paint_kettle(buf: bytearray, stage: int) -> None:
    _paint_subject(buf, "heat", stage, PLATES["heat"])
    if stage >= 3:
        _thick_line(buf, PLATE_W, PLATE_H, 520, 620, 760, 560, (228, 164, 86), 10)


def _paint_named(buf: bytearray, visual: str, stage: int, palette: dict) -> None:
    if visual == "shadow":
        _paint_shadow(buf, stage)
        return
    if visual == "kettle":
        _paint_kettle(buf, stage)
        return
    if visual == "spoon":
        _rect(buf, PLATE_W, PLATE_H, 280, 980, 70, 520, (186, 190, 196) if stage % 2 == 0 else (150, 104, 62))
        _rect(buf, PLATE_W, PLATE_H, 760, 980, 70, 520, (150, 104, 62) if stage % 2 == 0 else (186, 190, 196))
        _blend_disk(buf, PLATE_W, PLATE_H, 640, 760, 90, (232, 164, 140), 0.9)
        if stage >= 2:
            _thick_line(buf, PLATE_W, PLATE_H, 640, 820, 320, 1100, (226, 96, 36), 8)
        return
    if visual == "glass":
        _rect(buf, PLATE_W, PLATE_H, 500, 760, 280, 640, (186, 214, 220))
        _rect(buf, PLATE_W, PLATE_H, 530, 820, 220, 520, (120, 170, 190))
        if stage >= 3:
            for drop in range(12):
                _blend_disk(buf, PLATE_W, PLATE_H, 540 + (drop % 4) * 50, 860 + (drop // 4) * 90, 10, (230, 240, 245), 0.9)
        return
    if visual == "road":
        _rect(buf, PLATE_W, PLATE_H, 0, 1200, PLATE_W, 700, (36, 40, 44))
        if stage != 3:
            _rect(buf, PLATE_W, PLATE_H, 180, 1320, 920, 80, (180, 190, 200))
        if stage == 3:
            for drop in range(16):
                _blend_disk(buf, PLATE_W, PLATE_H, 160 + drop * 70, 500 + (drop % 5) * 80, 8, (180, 200, 220), 0.8)
        return
    if visual == "window":
        _rect(buf, PLATE_W, PLATE_H, 360, 520, 560, 760, (210, 216, 220))
        _rect(buf, PLATE_W, PLATE_H, 390, 560, 230, 320, (120, 160, 190))
        _rect(buf, PLATE_W, PLATE_H, 660, 560, 230, 320, (120, 160, 190))
        shift = 24 if stage >= 2 else 0
        _rect(buf, PLATE_W, PLATE_H, 340 + shift, 500, 28, 800, (90, 70, 52))
        if stage >= 1:
            _thick_line(buf, PLATE_W, PLATE_H, 160, 700, 340, 760, palette["accent"], 8)
        return
    if visual == "pump":
        _rect(buf, PLATE_W, PLATE_H, 520, 700, 240, 760, (70, 78, 86))
        piston = 640 - stage * 40
        _rect(buf, PLATE_W, PLATE_H, 560, piston, 160, 40, (210, 170, 90))
        _blend_disk(buf, PLATE_W, PLATE_H, 640, 1200, 70 + stage * 8, (226, 120, 70), 0.45)
        return
    if visual == "ice":
        _rect(buf, PLATE_W, PLATE_H, 300, 1100, 680, 420, (70, 130, 160))
        _rect(buf, PLATE_W, PLATE_H, 430, 980 - stage * 10, 420, 160, (220, 236, 242))
        return
    if visual == "mirror":
        _rect(buf, PLATE_W, PLATE_H, 430, 520, 420, 900, (210, 220, 226))
        _rect(buf, PLATE_W, PLATE_H, 470, 580, 340, 760, (150, 176, 190))
        _thick_line(buf, PLATE_W, PLATE_H, 240, 900, 470, 800, palette["accent"], 6)
        _thick_line(buf, PLATE_W, PLATE_H, 470, 800, 240, 700, palette["glow"], 6)
        return
    if visual == "storm":
        _thick_line(buf, PLATE_W, PLATE_H, 700, 420, 560, 980, (230, 230, 255), 8)
        for ring in range(stage + 1):
            _ring(buf, PLATE_W, PLATE_H, 640, 1200, 80 + ring * 70, palette["accent"])
        return
    if visual == "breath":
        _blend_disk(buf, PLATE_W, PLATE_H, 640, 980, 80, (232, 180, 160), 0.8)
        for puff in range(4 + stage):
            _blend_disk(buf, PLATE_W, PLATE_H, 640, 860 - puff * 70, 30 + puff * 6, (230, 236, 240), 0.55)
        return
    if visual == "sky":
        _paint_subject(buf, "sky", stage, palette)
        return
    raise RuntimeError(f"No illustrated scene exists for {visual}. A text card was not drawn.")


def write_plate(path: Path, visual: str, stage: int = 0) -> None:
    kind = str(visual or "").strip().lower()
    palette = PLATES.get({"kettle": "heat", "spoon": "heat", "pump": "heat", "glass": "water", "road": "water", "ice": "water", "breath": "water", "window": "motion", "storm": "sound", "mirror": "light", "shadow": "light", "sky": "sky"}.get(kind, ""), PLATES["light"])
    buf = _gradient(PLATE_W, PLATE_H, palette["top"], palette["bottom"])
    _blend_disk(buf, PLATE_W, PLATE_H, 640, 700, 380, palette["glow"], 0.16)
    _paint_named(buf, kind, int(stage), palette)
    path.write_bytes(f"P6\n{PLATE_W} {PLATE_H}\n255\n".encode("ascii") + buf)


def wav_is_speech(path: Path) -> bool:
    data = path.read_bytes()
    marker = data.find(b"data")
    if data[:4] != b"RIFF" or marker < 0 or marker + 8 >= len(data):
        return False
    payload = data[marker + 8 :]
    count = len(payload) // 2
    if count < 1000:
        return False
    total = 0
    for index in range(0, count * 2, 2):
        total += abs(struct.unpack_from("<h", payload, index)[0])
    return total / count > 180


def synthesize(text: str, wav: Path, voice: SelectedVoice) -> None:
    if voice.gender != "F" or not voice.language.startswith("en"):
        raise RuntimeError("Narration requires a female English voice. Rendering stopped. A male voice was not used.")
    completed = subprocess.run(
        [voice.binary, "-v", voice.voice_id, "-s", "148", "-w", str(wav), text],
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0 or not wav.exists() or wav.stat().st_size < 1000 or not wav_is_speech(wav):
        tail = (completed.stderr or completed.stdout or "The female voice did not speak.").strip()
        raise RuntimeError(f"The female voice {voice.voice_id} did not produce audible speech. {tail} Rendering stopped. A male voice was not used.")


def fit_audio(wav: Path, outdir: Path) -> Path:
    duration = probe_duration(wav)
    fitted = outdir / "narration-fit.wav"
    if duration > 42:
        tempo = duration / 34
        filters: list[str] = []
        remaining = tempo
        while remaining > 2:
            filters.append("atempo=2.0")
            remaining /= 2
        filters.append(f"atempo={max(remaining, 0.5):.4f}")
        run(["ffmpeg", "-y", "-i", str(wav), "-af", ",".join(filters), str(fitted)])
        return fitted
    if duration < 15:
        run(["ffmpeg", "-y", "-i", str(wav), "-af", "apad=whole_dur=16", str(fitted)])
        return fitted
    return wav


def crossfade(clips: list[Path], durations: list[float], destination: Path) -> None:
    fade = 0.28
    if len(clips) < 2 or any(item <= fade + 0.25 for item in durations):
        playlist = destination.with_name("clips.txt")
        playlist.write_text("".join(f"file '{str(clip).replace(chr(92), '/')}'\n" for clip in clips), encoding="utf-8")
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(playlist), "-c", "copy", str(destination)])
        return
    args = ["ffmpeg", "-y"]
    for clip in clips:
        args.extend(["-i", str(clip)])
    filters: list[str] = []
    offset = durations[0] - fade
    previous = "[0:v]"
    for index in range(1, len(clips)):
        label = "[vout]" if index == len(clips) - 1 else f"[v{index}]"
        filters.append(
            f"{previous}[{index}:v]xfade=transition=fade:duration={fade:.3f}:offset={max(offset, 0):.3f}{label}"
        )
        previous = label
        offset += durations[index] - fade
    missing = fade * (len(clips) - 1)
    filters.append(f"[vout]tpad=stop_mode=clone:stop_duration={missing:.3f}[padded]")
    args.extend(
        [
            "-filter_complex",
            ";".join(filters),
            "-map",
            "[padded]",
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "ultrafast",
            "-pix_fmt",
            "yuv420p",
            str(destination),
        ]
    )
    run(args)


def render_short(spec: dict, outdir: Path) -> dict:
    outdir.mkdir(parents=True, exist_ok=True)
    scenes = spec.get("scenes") or []
    if len(scenes) < 4:
        raise RuntimeError("A Short needs at least four scenes. Nothing was rendered.")
    narration = " ".join((scene.get("narration") or "").strip() for scene in scenes).strip()
    visible = " ".join(f"{scene.get('heading') or ''} {scene.get('body') or ''} {scene.get('narration') or ''}" for scene in scenes)
    refuse_instruction(narration)
    refuse_instruction(visible)
    if len(narration) < 40:
        raise RuntimeError("Narration is too short to be a meaningful Short.")
    visuals = [str(scene.get("visual") or "") for scene in scenes]
    if any(not item or item in {"card", "generic", "text"} for item in visuals) or len({f"{item}:{scene.get('stage')}" for item, scene in zip(visuals, scenes)}) < 4:
        raise RuntimeError("The scenes are not distinct illustrated pictures. A text card was not rendered.")
    voice = select_female_english()
    wav = outdir / "narration.wav"
    synthesize(narration, wav, voice)
    (outdir / "voice.json").write_text(json.dumps(voice.as_dict()), encoding="utf-8")
    fitted = fit_audio(wav, outdir)
    duration = probe_duration(fitted)
    captions = outdir / "captions.srt"
    write_srt(scenes, duration, captions)
    font = ffmpeg_path(find_font())
    caption_filters: list[str] = []
    weights = [max(len(scene.get("narration") or ""), 1) for scene in scenes]
    total = sum(weights)
    cursor = 0.0
    brand_file = outdir / "brand.txt"
    brand_file.write_text(BRAND, encoding="utf-8")
    caption_filters.append(
        f"drawtext=fontfile='{font}':textfile='{ffmpeg_path(brand_file)}':fontsize=28:fontcolor=0xE2A13A@0.9:x=72:y=86"
    )
    clips: list[Path] = []
    clip_durations: list[float] = []
    for index, scene in enumerate(scenes):
        end = duration if index == len(scenes) - 1 else cursor + duration * (weights[index] / total)
        enable = f"between(t\\,{cursor:.3f}\\,{end:.3f})"
        plate = outdir / f"plate-{index}.ppm"
        write_plate(plate, str(scene.get("visual") or ""), int(scene.get("stage") or 0))
        clip = outdir / f"clip-{index}.mp4"
        phase = index * 0.9
        run(
            [
                "ffmpeg",
                "-y",
                "-loop",
                "1",
                "-i",
                str(plate),
                "-vf",
                f"crop=1080:1920:x='70+50*sin(t/2.6+{phase:.2f})':y='90+40*sin(t/3.2+{phase:.2f})',fps=30,vignette=PI/5",
                "-t",
                f"{max(end - cursor, 0.4):.3f}",
                "-an",
                "-c:v",
                "libx264",
                "-preset",
                "ultrafast",
                "-pix_fmt",
                "yuv420p",
                str(clip),
            ]
        )
        clips.append(clip)
        clip_durations.append(max(end - cursor, 0.4))
        caption_filters.append(f"drawbox=x=64:y=1660:w=952:h=180:color=0x12141C@0.55:t=fill:enable='{enable}'")
        word_file = outdir / f"word-{index}.txt"
        caption_file = outdir / f"caption-{index}.txt"
        caption = (scene.get("heading") or "").strip()
        kicker = (scene.get("kicker") or "everyday why").strip()
        refuse_instruction(caption)
        refuse_instruction(kicker)
        word_file.write_text(kicker.upper(), encoding="utf-8")
        caption_file.write_text(wrap_lines(caption, 28, 2), encoding="utf-8")
        common = f"fontfile='{font}':enable='{enable}'"
        caption_filters.append(
            f"drawtext={common}:textfile='{ffmpeg_path(word_file)}':fontsize=26:fontcolor=0xE2A13A:x=96:y=1692"
        )
        caption_filters.append(
            f"drawtext={common}:textfile='{ffmpeg_path(caption_file)}':fontsize=46:fontcolor=0xF6F1E8:x=96:y=1736:line_spacing=8"
        )
        cursor = end
    joined = outdir / "joined.mp4"
    crossfade(clips, clip_durations, joined)
    video = outdir / "video.mp4"
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(joined),
            "-i",
            str(fitted),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-vf",
            ",".join(caption_filters),
            "-af",
            "loudnorm=I=-16:TP=-2:LRA=11,alimiter=limit=0.79:level=disabled",
            "-c:v",
            "libx264",
            "-preset",
            "ultrafast",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-shortest",
            str(video),
        ]
    )
    thumb = outdir / "thumbnail.jpg"
    run(["ffmpeg", "-y", "-ss", "0.5", "-i", str(video), "-frames:v", "1", str(thumb)])
    return {
        "ok": True,
        "videoPath": str(video),
        "thumbnailPath": str(thumb),
        "captionsPath": str(captions),
        "probe": probe_video(video),
        "tools": ["ffmpeg", "ffprobe", f"espeak-ng:{voice.voice_id}"],
        "voice": voice.as_dict(),
        "assets": [
            {
                "kind": "generated",
                "license": "original-generated",
                "commercialUse": True,
                "source": "FFmpeg frames and one female espeak-ng voice, generated on this computer. No stock clips and no music bed.",
            }
        ],
    }


def probe_video(path: Path) -> dict:
    completed = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=codec_type,width,height",
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
    )
    data = json.loads(completed.stdout or "{}")
    streams = data.get("streams") or []
    video = next((item for item in streams if item.get("codec_type") == "video"), {})
    duration = float((data.get("format") or {}).get("duration") or 0)
    volume = detect_volume(path)
    return {
        "exists": path.exists() and path.stat().st_size > 0,
        "playable": completed.returncode == 0 and duration > 0 and bool(video),
        "width": int(video.get("width") or 0),
        "height": int(video.get("height") or 0),
        "durationSec": duration,
        "hasAudio": any(item.get("codec_type") == "audio" for item in streams),
        "meanVolumeDb": volume["mean"],
        "maxVolumeDb": volume["max"],
        "captionCueCount": 0,
        "captionEndSec": 0,
    }


def detect_volume(path: Path) -> dict:
    completed = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    mean = maximum = None
    for line in completed.stderr.splitlines():
        if "mean_volume:" in line:
            mean = float(line.split("mean_volume:")[1].split("dB")[0].strip())
        if "max_volume:" in line:
            maximum = float(line.split("max_volume:")[1].split("dB")[0].strip())
    return {"mean": mean, "max": maximum}
