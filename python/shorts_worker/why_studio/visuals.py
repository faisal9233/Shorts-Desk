"""The pictures of Dunya Ki Sair, in a documentary style: thin glowing lines, outline symbols, labels with
leader lines and real measurements on a dark, quiet background. No cartoon shapes.

Every drawer is draw(img, d, args, t, dur, seed): it paints the area above the subtitles on a transparent
layer at time t (seconds since the scene started) of a scene lasting dur seconds. The glow comes from the
bloom pass in look.py, so lines here are simply drawn bright.
"""
import math, random

import numpy as np
from PIL import Image, ImageDraw

from . import look as L
from .text import draw_block, is_urdu, measure, font, block_height

W, H = 1920, 1080
TOP, BOTTOM = 120, 850          # the picture area; subtitles sit below BOTTOM

BG = (8, 11, 16)
NAVY = BG                        # fades start from the background colour
NAVY2 = (18, 28, 42)
WHITE = TXT = (232, 238, 245)
DIM = MUTED = (128, 144, 160)
LINE = (70, 90, 110)
ACC = CYAN = (90, 200, 255)
WARM = ORANGE = (255, 170, 80)
YELLOW = (255, 206, 90)
CORAL = (255, 110, 100)
GREEN = (110, 220, 150)
PURPLE = (170, 140, 255)
RAINBOW = [(235, 64, 52), (255, 140, 40), (255, 214, 50), (80, 200, 90), (60, 120, 255), (140, 80, 220)]
ACCENTS = [ACC, WARM, GREEN, PURPLE, CORAL, YELLOW]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def appear(t, start, length=0.6):
    return ease((t - start) / length)


def mix(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


def rgba(c, k=1.0):
    return tuple(c[:3]) + (int(255 * max(0.0, min(1.0, k))),)


def base_frame(kind="", seed=0, t=0.0):
    """The documentary backdrop, as RGBA."""
    return L.backdrop(seed, t)


def split_label(text):
    """'Heading: detail' becomes (heading, detail); works with the Urdu colon too."""
    for sep in (":", "؛"):
        if sep in text:
            a, b = text.split(sep, 1)
            return a.strip(), b.strip()
    return text.strip(), ""


# ---------------------------------------------------------------- drawing helpers
_widths = {}


def text_width(d, text, size, weight="bold"):
    key = (text, size, weight)
    if key not in _widths: _widths[key] = measure(d, text, size, weight)[0]
    return _widths[key]


def ring(d, cx, cy, r, col, width=3, k=1.0):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=rgba(col, k), width=width)


def dot(d, cx, cy, r, col, k=1.0):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=rgba(col, k))


def line(d, pts, col, width=3, k=1.0):
    d.line(pts, fill=rgba(col, k), width=width, joint="curve")


def partial(d, pts, frac, col, width=3, k=1.0):
    """Draws the first `frac` of a polyline, so lines can be drawn on."""
    if frac <= 0 or len(pts) < 2: return None
    seg = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    goal = sum(seg) * min(1.0, frac)
    out = [pts[0]]
    for (a, b), s in zip(zip(pts, pts[1:]), seg):
        if goal >= s:
            out.append(b); goal -= s
        else:
            f = goal / s if s else 0
            out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)); break
    line(d, out, col, width, k)
    return out[-1]


def dashed(d, a, b, col, dash=14, gap=10, width=2, k=1.0):
    length = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
    ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
    s = 0.0
    while s < length:
        e = min(length, s + dash)
        d.line([(a[0] + ux * s, a[1] + uy * s), (a[0] + ux * e, a[1] + uy * e)], fill=rgba(col, k), width=width)
        s += dash + gap


def arrow(d, a, b, color, width=3, head=18, k=1.0):
    line(d, [a, b], color, width, k)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    p1 = (b[0] - head * math.cos(ang - 0.42), b[1] - head * math.sin(ang - 0.42))
    p2 = (b[0] - head * math.cos(ang + 0.42), b[1] - head * math.sin(ang + 0.42))
    d.line([p1, b, p2], fill=rgba(color, k), width=width, joint="curve")


def corners(d, box, col, size=26, width=3, k=1.0):
    """HUD corner marks round a box."""
    x0, y0, x1, y1 = box
    for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([(x, y + sy * size), (x, y), (x + sx * size, y)], fill=rgba(col, k), width=width)


def frame_box(d, box, col, k=1.0, fill_alpha=0.10, width=2, radius=14):
    """A thin outlined panel with a faint tint."""
    d.rounded_rectangle(box, radius=radius, fill=tuple(col[:3]) + (int(255 * fill_alpha * k),), outline=rgba(col, 0.75 * k), width=width)


def label(d, text, cx, top, size=60, fill=TXT, maxw=1500, lines=2):
    return draw_block(d, text, cx, top, size, fill, maxw, lines)


def kicker(d, text, x, y, col=ACC, k=1.0, anchor="lm"):
    """A small Latin caption in capitals, like a documentary lower-third."""
    d.text((x, y), text, font=font(26, False, "black"), fill=rgba(col, k), anchor=anchor)


def tag(d, px, py, tx, ty, text, col=ACC, k=1.0, size=40):
    """A label with a leader line: a ring on the thing, a thin line, then the words on an underline."""
    if k <= 0 or not text: return
    ring(d, px, py, 8, col, 3, k)
    line(d, [(px, py), (tx, ty)], DIM, 2, k)
    w = min(520, text_width(d, text, size) + 24)
    x2 = tx - w if tx < px else tx + w
    line(d, [(tx, ty), (x2, ty)], DIM, 2, k)
    h = block_height(d, text, size, 520, 1)
    draw_block(d, text, (tx + x2) / 2, ty - h - 4, size, mix(BG, TXT, k), 520, 1)


# ---------------------------------------------------------------- outline symbols
def heart_points(cx, cy, r, n=60):
    pts = []
    for i in range(n + 1):
        s = i / n * 2 * math.pi
        x = 16 * math.sin(s) ** 3
        y = 13 * math.cos(s) - 5 * math.cos(2 * s) - 2 * math.cos(3 * s) - math.cos(4 * s)
        pts.append((cx + x * r / 17, cy - y * r / 17))
    return pts


def icon(d, name, cx, cy, r, t=0.0, col=ACC, k=1.0):
    """Outline symbols drawn with thin bright lines."""
    name = (name or "").lower().strip()
    if r < 4: return
    w = max(3, int(r * 0.035))
    thin = max(2, w - 1)
    if name == "sun":
        ring(d, cx, cy, r * 0.55, WARM, w, k)
        for i in range(12):
            a = i * math.pi / 6 + t * 0.2
            line(d, [(cx + math.cos(a) * r * 0.75, cy + math.sin(a) * r * 0.75), (cx + math.cos(a) * r * 0.98, cy + math.sin(a) * r * 0.98)], WARM, w, k)
    elif name == "moon":
        d.arc((cx - r * 0.7, cy - r * 0.7, cx + r * 0.7, cy + r * 0.7), 70, 290, fill=rgba(TXT, k), width=w)
        d.arc((cx - r * 0.35, cy - r * 0.62, cx + r * 0.75, cy + r * 0.62), 105, 255, fill=rgba(TXT, k), width=w)
    elif name in ("earth", "planet", "globe"):
        ring(d, cx, cy, r * 0.8, col, w, k)
        for f in (0.35, 0.7):
            d.ellipse((cx - r * 0.8 * f, cy - r * 0.8, cx + r * 0.8 * f, cy + r * 0.8), outline=rgba(col, 0.55 * k), width=thin)
        for f in (-0.4, 0, 0.4):
            y = cy + f * r * 0.8
            half = math.sqrt(max(0, (r * 0.8) ** 2 - (f * r * 0.8) ** 2))
            line(d, [(cx - half, y), (cx + half, y)], col, thin, 0.55 * k)
        if name == "planet":
            d.arc((cx - r * 1.25, cy - r * 0.32, cx + r * 1.25, cy + r * 0.32), 195, 345, fill=rgba(WARM, k), width=w)
    elif name == "eye":
        blink = 1.0 if (t % 5) > 0.18 else 0.15
        h = r * 0.42 * blink
        us = np.linspace(-1, 1, 41)
        line(d, [(cx + r * u, cy - h * (1 - u * u)) for u in us], TXT, w, k)
        line(d, [(cx + r * u, cy + h * (1 - u * u)) for u in us], TXT, w, k)
        if blink > 0.5:
            ring(d, cx, cy, r * 0.3, col, w, k)
            dot(d, cx, cy, r * 0.11, col, k)
    elif name in ("mountain", "mountains"):
        pts = [(cx - r, cy + r * 0.6), (cx - r * 0.45, cy - r * 0.35), (cx - r * 0.15, cy + r * 0.05), (cx + r * 0.25, cy - r * 0.7), (cx + r, cy + r * 0.6)]
        line(d, pts, TXT, w, k)
        line(d, [(cx - r * 1.1, cy + r * 0.6), (cx + r * 1.1, cy + r * 0.6)], DIM, thin, k)
    elif name in ("drop", "water"):
        pts = []
        for a in np.linspace(0, 2 * math.pi, 50):
            pts.append((cx + r * 0.5 * math.sin(a) * math.sin(a / 2), cy - r * 0.75 * math.cos(a / 2) + r * 0.2))
        line(d, pts, col, w, k)
    elif name in ("ice", "cube"):
        s = r * 0.6
        line(d, [(cx - s, cy - s * 0.3), (cx, cy - s * 0.8), (cx + s, cy - s * 0.3), (cx, cy + s * 0.2), (cx - s, cy - s * 0.3)], col, w, k)
        line(d, [(cx - s, cy - s * 0.3), (cx - s, cy + s * 0.7), (cx, cy + s * 1.2), (cx + s, cy + s * 0.7), (cx + s, cy - s * 0.3)], col, w, k)
        line(d, [(cx, cy + s * 0.2), (cx, cy + s * 1.2)], col, w, k)
    elif name == "brain":
        d.ellipse((cx - r * 0.75, cy - r * 0.6, cx + r * 0.05, cy + r * 0.55), outline=rgba(col, k), width=w)
        d.ellipse((cx - r * 0.05, cy - r * 0.6, cx + r * 0.75, cy + r * 0.55), outline=rgba(col, k), width=w)
        for i in range(3):
            y = cy - r * 0.3 + i * r * 0.28
            d.arc((cx - r * 0.6, y - r * 0.15, cx - r * 0.1, y + r * 0.15), 200, 340, fill=rgba(col, 0.6 * k), width=thin)
            d.arc((cx + r * 0.1, y - r * 0.15, cx + r * 0.6, y + r * 0.15), 200, 340, fill=rgba(col, 0.6 * k), width=thin)
    elif name == "heart":
        beat = 1 + 0.05 * math.sin(t * 6)
        line(d, heart_points(cx, cy, r * 0.8 * beat), CORAL, w, k)
    elif name in ("atom", "molecule"):
        for i in range(3):
            a = i * math.pi / 3 + t * 0.4
            pts = [(cx + math.cos(s) * r * 0.9 * math.cos(a) - math.sin(s) * r * 0.32 * math.sin(a), cy + math.cos(s) * r * 0.9 * math.sin(a) + math.sin(s) * r * 0.32 * math.cos(a)) for s in np.linspace(0, 2 * math.pi, 60)]
            line(d, pts, col, thin, k)
        dot(d, cx, cy, r * 0.1, WARM, k)
    elif name in ("bulb", "idea"):
        d.arc((cx - r * 0.5, cy - r * 0.85, cx + r * 0.5, cy + r * 0.15), 140, 400, fill=rgba(YELLOW, k), width=w)
        for i in range(3): line(d, [(cx - r * 0.25, cy + r * (0.25 + i * 0.12)), (cx + r * 0.25, cy + r * (0.25 + i * 0.12))], TXT, w, k)
    elif name == "cloud":
        for (dx, dy, s, a0, a1) in ((-0.45, 0.1, 0.35, 90, 280), (0.0, -0.1, 0.45, 180, 360), (0.45, 0.1, 0.35, 250, 450)):
            d.arc((cx + dx * r - s * r, cy + dy * r - s * r, cx + dx * r + s * r, cy + dy * r + s * r), a0, a1, fill=rgba(TXT, k), width=w)
        line(d, [(cx - r * 0.45, cy + r * 0.45), (cx + r * 0.45, cy + r * 0.45)], TXT, w, k)
    elif name in ("fire", "flame"):
        f = 1 + 0.06 * math.sin(t * 8)
        pts = [(cx + r * 0.45 * math.sin(a) * math.sin(a / 2), cy + r * 0.55 - r * 1.1 * f * (1 - math.cos(a / 2)) / 2) for a in np.linspace(0, 2 * math.pi, 50)]
        line(d, pts, WARM, w, k)
    elif name in ("clock", "time"):
        ring(d, cx, cy, r * 0.8, col, w, k)
        for i in range(12):
            a = i * math.pi / 6
            line(d, [(cx + math.cos(a) * r * 0.68, cy + math.sin(a) * r * 0.68), (cx + math.cos(a) * r * 0.76, cy + math.sin(a) * r * 0.76)], DIM, 2, k)
        a = t * 0.8 - math.pi / 2
        line(d, [(cx, cy), (cx + math.cos(a) * r * 0.62, cy + math.sin(a) * r * 0.62)], TXT, w, k)
        line(d, [(cx, cy), (cx + math.cos(a / 12) * r * 0.4, cy + math.sin(a / 12) * r * 0.4)], WARM, w + 1, k)
    elif name in ("thermometer", "heat", "cold"):
        d.rounded_rectangle((cx - r * 0.14, cy - r * 0.85, cx + r * 0.14, cy + r * 0.45), radius=int(r * 0.14), outline=rgba(TXT, k), width=w)
        ring(d, cx, cy + r * 0.6, r * 0.24, TXT, w, k)
        level = 0.5 + 0.3 * math.sin(t)
        line(d, [(cx, cy + r * 0.5), (cx, cy + r * 0.45 - level * r * 1.1)], CORAL, max(3, int(r * 0.1)), k)
    elif name in ("plant", "leaf", "tree"):
        line(d, [(cx, cy + r * 0.8), (cx, cy - r * 0.4)], GREEN, w, k)
        sway = math.sin(t) * 0.06
        for s in (-1, 1):
            pts = [(cx + s * r * (0.6 + sway) * math.sin(a), cy - r * 0.1 - r * 0.45 * (1 - math.cos(a)) / 2) for a in np.linspace(0, math.pi, 20)]
            line(d, pts, GREEN, w, k)
    elif name == "magnet":
        d.arc((cx - r * 0.6, cy - r * 0.6, cx + r * 0.6, cy + r * 0.6), 180, 360, fill=rgba(CORAL, k), width=w)
        d.arc((cx - r * 0.3, cy - r * 0.3, cx + r * 0.3, cy + r * 0.3), 180, 360, fill=rgba(CORAL, k), width=w)
        for s in (-1, 1):
            line(d, [(cx + s * r * 0.6, cy), (cx + s * r * 0.6, cy + r * 0.6), (cx + s * r * 0.3, cy + r * 0.6), (cx + s * r * 0.3, cy)], CORAL, w, k)
    else:
        ring(d, cx, cy, r * 0.75, col, w, k)
        d.text((cx, cy), "?", font=font(int(r * 0.9), False, "black"), fill=rgba(col, k), anchor="mm")


def guess_icon(text):
    words = {
        "sun": ("سورج", "sun"), "moon": ("چاند", "moon"), "earth": ("زمین", "earth"), "planet": ("مریخ", "mars", "planet", "سیارہ"),
        "eye": ("آنکھ", "eye"), "drop": ("پانی", "water"), "ice": ("برف", "ice"), "brain": ("دماغ", "brain"), "heart": ("دل", "heart"),
        "atom": ("مالیکیول", "molecule", "atom", "ایٹم"), "cloud": ("بادل", "cloud"), "fire": ("آگ", "fire"), "clock": ("وقت", "time"),
        "thermometer": ("گرم", "ٹھنڈ", "heat", "cold"), "plant": ("پودا", "plant"), "mountain": ("پہاڑ", "mountain"),
    }
    low = (text or "").lower()
    for name, keys in words.items():
        if any(k in low for k in keys): return name
    return None


# ---------------------------------------------------------------- sky: a real sky gradient with the sun's path
SKIES = {
    "day": ((22, 70, 150), (120, 175, 225)),
    "sunset": ((20, 24, 60), (235, 120, 60)),
    "night": ((4, 6, 14), (14, 22, 44)),
    "hazy": ((120, 140, 165), (205, 210, 212)),
}
HORIZON = 720


def _sky_ramp(top, bottom):
    def make():
        k = np.linspace(0, 1, HORIZON)[:, None] ** 1.4
        rows = np.array(top)[None, :] * (1 - k) + np.array(bottom)[None, :] * k
        return Image.fromarray(np.repeat(rows[:, None, :], W, axis=1).astype(np.uint8), "RGB")
    return L._cached(("sky", top, bottom), make)


def _horizon_glow(colour):
    def make():
        band = Image.new("RGBA", (W, 70), tuple(colour) + (0,))
        band.putalpha(Image.fromarray(np.linspace(120, 0, 70).astype(np.uint8)[:, None].repeat(W, 1)))
        return band
    return L._cached(("horizon", colour), make)


def draw_sky(img, d, args, t, dur, seed):
    mode = (args[0] if args else "day").lower()
    top, horizon = SKIES.get(mode, SKIES["day"])
    img.paste(_sky_ramp(top, horizon), (0, 0))
    d.rectangle((0, HORIZON, W, H), fill=rgba(BG))
    L.over(img, _horizon_glow(horizon), 0, HORIZON)
    line(d, [(0, HORIZON), (W, HORIZON)], TXT, 2, 0.5)
    if mode == "night":
        rnd = random.Random(seed)
        for _ in range(220):
            x, y = rnd.uniform(0, W), rnd.uniform(0, HORIZON - 40)
            tw = 0.4 + 0.6 * (0.5 + 0.5 * math.sin(t * rnd.uniform(0.6, 2) + x))
            dot(d, x, y, rnd.uniform(0.8, 2.0), TXT, tw)
        kicker(d, "NIGHT SKY", 80, HORIZON + 50, DIM, appear(t, 1.0, 0.8))
        return
    cx, R = W / 2, 760
    path = [(cx + math.cos(a) * R, HORIZON + 40 - math.sin(a) * R * 0.78) for a in np.linspace(math.pi * 0.98, math.pi * 0.02, 70)]
    for a_, b_ in zip(path[::2], path[1::2]): line(d, [a_, b_], TXT, 2, 0.3)
    pos = {"sunset": 0.06, "hazy": 0.30, "day": 0.40}.get(mode, 0.4) + 0.015 * t / max(1.0, dur)
    a = math.pi * (1 - pos)
    sx, sy = cx + math.cos(a) * R, HORIZON + 40 - math.sin(a) * R * 0.78
    L.glow(d, sx, sy, 320, (255, 210, 150) if mode != "sunset" else (255, 140, 70))
    L.glow(d, sx, sy, 120, (255, 250, 235))
    dot(d, sx, sy, 32, (255, 250, 238))
    k = appear(t, 1.0, 0.8)
    altitude = max(1, round(math.degrees(math.atan2(HORIZON + 40 - sy, 760 * 0.78))))
    kicker(d, {"sunset": "SUNSET", "hazy": "HAZY DAY", "day": "CLEAR DAY"}.get(mode, "SKY"), 80, HORIZON + 50, TXT, k)
    kicker(d, f"SUN ALTITUDE ~{altitude}°", 80, HORIZON + 90, DIM, k)


# ---------------------------------------------------------------- scenes
def draw_title(img, d, args, t, dur, seed, title=""):
    k = appear(t, 0.2, 0.9)
    cx, cy, R = W / 2, 480, 380
    d.arc((cx - R - 30, cy - R - 30, cx + R + 30, cy + R + 30), -90, -90 + 360 * appear(t, 0.1, 1.6), fill=rgba(ACC, 0.8), width=3)
    ring(d, cx, cy, R, LINE, 2, 0.5 * k)
    for i in range(48):
        a = i * math.pi / 24 + t * 0.04
        r1, r2 = (R + 6, R + 16) if i % 4 else (R, R + 24)
        line(d, [(cx + math.cos(a) * r1, cy + math.sin(a) * r1), (cx + math.cos(a) * r2, cy + math.sin(a) * r2)], DIM, 2, 0.6 * k)
    h = block_height(d, title, 84, 640, 3)
    draw_block(d, title, cx, cy - h / 2 - 20, 84, mix(BG, TXT, appear(t, 0.6, 0.9)), 640, 3)
    a = appear(t, 1.2, 0.8)
    line(d, [(cx - 120 * a, cy + h / 2 + 20), (cx + 120 * a, cy + h / 2 + 20)], ACC, 2, a)
    kicker(d, args[0] if args else "DUNYA KI SAIR", cx, cy + h / 2 + 55, ACC, a, "mm")


def draw_question(img, d, args, t, dur, seed):
    text = args[0] if args else ""
    k = appear(t, 0.1, 0.8)
    h = block_height(d, text, 76, 1400, 3)
    top = 470 - h / 2
    corners(d, (220, top - 80, W - 220, top + h + 60), ACC, 34, 3, k)
    kicker(d, args[1] if len(args) > 1 else "THE QUESTION", W / 2, top - 40, ACC, k, "mm")
    draw_block(d, text, W / 2, top + 10, 76, mix(BG, TXT, appear(t, 0.4, 0.8)), 1400, 3)


def draw_spectrum(img, d, args, t, dur, seed):
    px, py = 860, 470
    partial(d, [(60, py), (px - 40, py)], appear(t, 0.2, 1.0), TXT, 4)
    tri = [(px - 140, py + 150), (px + 140, py + 150), (px, py - 165), (px - 140, py + 150)]
    d.polygon(tri[:3], fill=(200, 230, 255, 22))
    partial(d, tri, appear(t, 0.0, 1.2), TXT, 3)
    fan = appear(t, 1.3, 1.6)
    names = ["سرخ", "نارنجی", "پیلا", "ہرا", "نیلا", "جامنی"]
    nms = [700, 620, 580, 530, 470, 420]
    for i, col in enumerate(RAINBOW):
        ang = -0.2 + i * 0.08
        if fan > 0: line(d, [(px + 50, py), (px + 50 + math.cos(ang) * 820 * fan, py + math.sin(ang) * 820 * fan)], col, 4)
        a = appear(t, 2.8 + i * 0.3, 0.5)
        if a > 0:
            xe, ye = min(px + 50 + math.cos(ang) * 860 + 40, W - 200), py + math.sin(ang) * 860
            draw_block(d, names[i], xe, ye - 34, 38, mix(BG, col, a), 200, 1)
            d.text((xe + 70, ye + 4), f"{nms[i]} nm", font=font(22, False, "bold"), fill=rgba(DIM, a), anchor="lm")
    kicker(d, "WHITE LIGHT  >  PRISM  >  SPECTRUM", 80, 800, DIM, appear(t, 0.6, 0.6))


def draw_wave(img, d, args, t, dur, seed):
    rows = args or ["Long", "Short"]
    for i, text in enumerate(rows[:3]):
        head, detail = split_label(text)
        y = 320 + i * 300
        low = (head + detail).lower()
        short = any(w in low for w in ("short", "چھوٹ", "نیل", "blue", "جامنی"))
        color = (90, 150, 255) if short else (240, 90, 70)
        if "جامنی" in low or "violet" in low: color = PURPLE
        wl = 120 if short else 380
        k = appear(t, 0.3 + i * 0.6, 1.2)
        line(d, [(140, y), (1360, y)], LINE, 1, 0.6 * k)
        pts = [(x, y + 70 * math.sin(2 * math.pi * (x - t * 140) / wl)) for x in range(140, int(140 + 1220 * k), 5)]
        if len(pts) > 1: line(d, pts, color, 4)
        if k > 0.9:
            x0 = 420
            line(d, [(x0, y - 110), (x0 + wl, y - 110)], TXT, 2)
            for x in (x0, x0 + wl): line(d, [(x, y - 122), (x, y - 98)], TXT, 2)
            d.text((x0 + wl / 2, y - 138), "λ", font=font(30, False, "black"), fill=rgba(TXT), anchor="mm")
        a = appear(t, 0.8 + i * 0.6, 0.6)
        draw_block(d, head, 1640, y - 64, 54, mix(BG, color, a), 480, 1)
        if detail: draw_block(d, detail, 1640, y + 26, 42, mix(BG, DIM, a), 480, 1)


def draw_layers(img, d, args, t, dur, seed):
    items = args or ["", "", ""]
    n = len(items)
    urdu = is_urdu("".join(items))
    h = (BOTTOM - TOP - 60) / n
    tints = [mix((40, 50, 110), (80, 160, 255), i / max(1, n - 1)) for i in range(n)]
    if n > 1: tints[-1] = (90, 160, 120)
    for i, text in enumerate(items):
        k = appear(t, 0.3 + i * 0.6, 0.7)
        if k <= 0: continue
        y0 = TOP + 30 + i * h
        d.rectangle((160, y0, W - 160, y0 + h - 6), fill=tuple(tints[i]) + (int(36 * k),))
        dashed(d, (160, y0 + h - 6), (W - 160, y0 + h - 6), tints[i], 16, 10, 2, k)
        draw_block(d, text, W - 240 if urdu else 240, y0 + h / 2 - 40, 56, mix(BG, TXT, k), 900, 1, align="right" if urdu else "left")
        kicker(d, f"{i + 1:02d}", 200 if urdu else W - 200, y0 + 30, tints[i], k, "lm" if urdu else "rm")
    if n >= 2:
        k = appear(t, 0.3 + n * 0.6, 1.4)
        end = partial(d, [(1500, TOP + 20), (1180, BOTTOM - 40)], k, WARM, 4)
        if end and k > 0.05:
            L.glow(d, end[0], end[1], 60, WARM)
            dot(d, end[0], end[1], 7, (255, 240, 220))


def draw_scatter(img, d, args, t, dur, seed):
    rnd = random.Random(seed)
    mols = [(rnd.uniform(760, 1520), rnd.uniform(240, 780)) for _ in range(24)]
    k = appear(t, 0.1, 0.8)
    for (x, y) in mols: ring(d, x, y, 9, DIM, 2, k)
    partial(d, [(60, 500), (700, 500)], appear(t, 0.3, 1.0), (255, 240, 210), 4)
    for i in range(4):
        x = (t * 520 + i * 470) % 1900
        if 700 < x < 1600:
            L.glow(d, x, 500, 40, WARM); dot(d, x, 500, 5, (255, 230, 200))
    rnd2 = random.Random(seed + 7)
    for i in range(80):
        start = rnd2.uniform(0.8, max(1.0, dur))
        ox, oy = mols[rnd2.randrange(len(mols))]
        ang = rnd2.uniform(0, 2 * math.pi)
        age = t - start
        if age < 0 or age > 1.8: continue
        dist = age * 280
        x, y = ox + math.cos(ang) * dist, oy + math.sin(ang) * dist
        tail = (ox + math.cos(ang) * max(0, dist - 90), oy + math.sin(ang) * max(0, dist - 90))
        line(d, [tail, (x, y)], ACC, 3, 1 - age / 1.8)
    mx, my = min(mols, key=lambda p: p[1])
    tag(d, mx, my, mx - 240, 190, "ہوا کا مالیکیول", ACC, appear(t, 1.5, 0.6))
    kicker(d, "RAYLEIGH SCATTERING", 80, 200, DIM, appear(t, 0.8, 0.6))


def draw_compare(img, d, args, t, dur, seed):
    items = (args + ["", ""])[:2]
    urdu = is_urdu("".join(items))
    order = [1, 0] if urdu else [0, 1]
    line(d, [(W / 2, TOP + 40), (W / 2, BOTTOM - 40)], LINE, 2, appear(t, 0.1, 0.6))
    for slot, idx in enumerate(order):
        text = items[idx]
        head, detail = split_label(text)
        k = appear(t, 0.2 + idx * 0.8, 0.7)
        if k <= 0: continue
        cx = W / 4 + slot * W / 2
        low = text.lower()
        tint = ACC
        for keys, col in ((("سرخ", "red", "غروب", "sunset", "مریخ", "mars", "گرم", "hot"), WARM), (("نیل", "blue", "دوپہر", "midday", "زمین", "earth", "ٹھنڈ", "cold"), ACC)):
            if any(w in low for w in keys): tint = col; break
        name = guess_icon(text)
        if name: icon(d, name, cx, TOP + 180, 110, t, tint, k)
        else:
            ring(d, cx, TOP + 180, 80, tint, 3, k); dot(d, cx, TOP + 180, 10, tint, k)
        draw_block(d, head, cx, TOP + 340, 64, mix(BG, TXT, k), 760, 2)
        line(d, [(cx - 70 * k, TOP + 460), (cx + 70 * k, TOP + 460)], tint, 3, k)
        if detail: draw_block(d, detail, cx, TOP + 490, 48, mix(BG, tint, k), 760, 2)
    a = appear(t, 1.0, 0.5)
    if a > 0:
        d.ellipse((W / 2 - 34, 450 - 34, W / 2 + 34, 450 + 34), fill=rgba(BG), outline=rgba(DIM, a), width=2)
        d.text((W / 2, 450), "VS", font=font(26, False, "black"), fill=rgba(DIM, a), anchor="mm")


def draw_fact(img, d, args, t, dur, seed):
    text = args[0] if args else ""
    k = appear(t, 0.1, 0.8)
    h = block_height(d, text, 76, 1360, 3)
    top = 480 - h / 2
    corners(d, (200, top - 90, W - 200, top + h + 70), WARM, 34, 3, k)
    kicker(d, args[1] if len(args) > 1 else "KEY FACT", W / 2, top - 50, WARM, k, "mm")
    draw_block(d, text, W / 2, top, 76, mix(BG, TXT, appear(t, 0.4, 0.8)), 1360, 3)


def _nodes(d, items, t, dur, ring_layout=False):
    n = len(items)
    urdu = is_urdu("".join(items))
    gap = (dur * 0.7) / max(1, n)
    if ring_layout:
        cx, cy, R = W / 2, 480, 300
        spots = [(cx + R * math.cos(-math.pi / 2 + i * 2 * math.pi / n), cy + R * math.sin(-math.pi / 2 + i * 2 * math.pi / n)) for i in range(n)]
    else:
        per = min(n, 4)
        rows = math.ceil(n / per)
        spots = []
        for i in range(n):
            r_, c_ = divmod(i, per)
            if urdu: c_ = per - 1 - c_
            spots.append((W / 2 + (c_ - (per - 1) / 2) * 440, 320 + r_ * 300 + (0 if rows > 1 else 150)))
    bw, bh = 170, 95
    for i, (text, (x, y)) in enumerate(zip(items, spots)):
        k = appear(t, 0.3 + i * gap, 0.6)
        if k <= 0: continue
        col = ACCENTS[i % len(ACCENTS)]
        if i > 0 and not ring_layout:
            px, py = spots[i - 1]
            dx, dy = x - px, y - py
            dist = math.hypot(dx, dy) or 1
            a = (px + dx / dist * (bw + 10), py + dy / dist * (bh * 0.4))
            b = (x - dx / dist * (bw + 14), y - dy / dist * (bh * 0.4))
            arrow(d, a, (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k), DIM, 2, 14)
            if k >= 1:
                f = (t * 0.6 + i * 0.3) % 1.0
                L.glow(d, a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, 30, col)
        frame_box(d, (x - bw, y - bh, x + bw, y + bh), col, k)
        kicker(d, f"{i + 1:02d}", x - bw + 4, y - bh - 22, col, k)
        draw_block(d, text, x, y - block_height(d, text, 44, 300, 3) / 2, 44, mix(BG, TXT, k), 300, 3)
    if ring_layout and n > 1:
        a = t * 0.6
        L.glow(d, W / 2 + 300 * math.cos(a), 480 + 300 * math.sin(a), 50, ACC)
        dot(d, W / 2 + 300 * math.cos(a), 480 + 300 * math.sin(a), 7, (220, 245, 255))


def draw_flow(img, d, args, t, dur, seed):
    _nodes(d, args, t, dur)


def draw_cycle(img, d, args, t, dur, seed):
    ring(d, W / 2, 480, 300, LINE, 2, appear(t, 0.1, 0.6))
    _nodes(d, args, t, dur, ring_layout=True)


def draw_steps(img, d, args, t, dur, seed):
    n = max(1, len(args))
    urdu = is_urdu("".join(args))
    gap = (dur * 0.75) / n
    row = min(150, (BOTTOM - TOP - 40) / n)
    current = min(n - 1, int(max(0, t - 0.3) / gap)) if gap > 0 else 0
    for i, text in enumerate(args):
        k = appear(t, 0.3 + i * gap, 0.5)
        if k <= 0: continue
        y = TOP + 40 + i * row
        on = i == current
        d.text((W - 230 if urdu else 230, y + row / 2 - 10), f"{i + 1:02d}", font=font(48, False, "black"), fill=rgba(ACC if on else DIM, k), anchor="mm")
        tx = W - 330 if urdu else 330
        draw_block(d, text, tx, y + row / 2 - 10 - block_height(d, text, 52, 1250, 1) / 2, 52, mix(BG, TXT if on else DIM, k), 1250, 1, align="right" if urdu else "left")
        line(d, [(180, y + row - 14), (W - 180, y + row - 14)], LINE, 1, k)
        if on:
            bar_x = W - 168 if urdu else 168
            line(d, [(bar_x, y + 14), (bar_x, y + row - 30)], ACC, 5, k)


def draw_icon(img, d, args, t, dur, seed):
    name = args[0] if args else ""
    k = appear(t, 0.1, 0.9)
    cx, cy = W / 2, 470
    d.arc((cx - 300, cy - 300, cx + 300, cy + 300), t * 20, t * 20 + 250 * k, fill=rgba(LINE, 0.9), width=2)
    d.arc((cx - 340, cy - 340, cx + 340, cy + 340), -t * 14, -t * 14 + 120 * k, fill=rgba(ACC, 0.7), width=2)
    for i in range(4):
        a = i * math.pi / 2
        line(d, [(cx + math.cos(a) * 360, cy + math.sin(a) * 360), (cx + math.cos(a) * 390, cy + math.sin(a) * 390)], DIM, 2, k)
    icon(d, name, cx, cy, 230 * (0.8 + 0.2 * k), t, ACC, k)


def draw_bars(img, d, args, t, dur, seed):
    items = []
    for part in args:
        if "=" in part:
            name, value = part.rsplit("=", 1)
            try: items.append((name.strip(), float(value)))
            except ValueError: pass
    if not items: return
    top = max(v for _, v in items) or 1
    urdu = is_urdu("".join(n for n, _ in items))
    row = min(140, (BOTTOM - TOP - 40) / len(items))
    x_axis = 1320 if urdu else 600
    line(d, [(x_axis, TOP + 30), (x_axis, TOP + 40 + row * len(items))], LINE, 2)
    for i, (name, value) in enumerate(items):
        k = appear(t, 0.4 + i * 0.5, 1.0)
        y = TOP + 40 + i * row
        length = 900 * (value / top) * k
        col = ACCENTS[i % len(ACCENTS)]
        box = (x_axis - length, y + 24, x_axis, y + row - 34) if urdu else (x_axis, y + 24, x_axis + length, y + row - 34)
        if length > 4:
            d.rectangle(box, fill=tuple(col) + (50,), outline=rgba(col), width=2)
            vx = box[0] - 16 if urdu else box[2] + 16
            d.text((vx, (box[1] + box[3]) / 2), f"{value:g}", font=font(30, False, "black"), fill=rgba(col, k), anchor="rm" if urdu else "lm")
        if urdu: draw_block(d, name, 1780, y + 20, 46, TXT, 420, 1, align="right")
        else: draw_block(d, name, 140, y + 20, 46, TXT, 420, 1, align="left")


def draw_quiz(img, d, args, t, dur, seed):
    k = appear(t, 0.1, 0.7)
    text = args[0] if args else ""
    h = block_height(d, text, 70, 1500, 3)
    top = 450 - h / 2
    d.rounded_rectangle((W / 2 - 150, top - 120, W / 2 + 150, top - 64), radius=28, outline=rgba(YELLOW, k), width=2)
    kicker(d, "YOUR TURN", W / 2, top - 92, YELLOW, k, "mm")
    draw_block(d, text, W / 2, top, 70, mix(BG, TXT, appear(t, 0.5, 0.8)), 1500, 3)
    a = appear(t, 1.2, 0.6)
    bx, by = W / 2, top + h + 110
    d.rounded_rectangle((bx - 70, by - 40, bx + 70, by + 30), radius=18, outline=rgba(ACC, a), width=3)
    line(d, [(bx - 30, by + 30), (bx - 46, by + 58), (bx - 6, by + 30)], ACC, 3, a)
    for i in range(3): dot(d, bx - 34 + i * 34, by - 5, 6, ACC, a)


def draw_end(img, d, args, t, dur, seed):
    k = appear(t, 0.1, 0.8)
    draw_block(d, "دیکھنے کا شکریہ!", W / 2, 250, 92, mix(BG, TXT, k), 1500, 1)
    a = appear(t, 0.6, 0.6)
    pulse = 1 + 0.03 * math.sin(t * 4)
    bw, bh = 250 * pulse, 56 * pulse
    d.rounded_rectangle((W / 2 - bw, 520 - bh, W / 2 + bw, 520 + bh), radius=int(bh), fill=(220, 40, 40, int(230 * a)))
    d.text((W / 2, 520), "SUBSCRIBE", font=font(52, False, "black"), fill=rgba(WHITE, a), anchor="mm")
    draw_block(d, args[0] if args else "ہر روز ایک نیا سوال، ایک نیا جواب", W / 2, 640, 50, mix(BG, ACC, appear(t, 1.0, 0.6)), 1500, 1)


DRAWERS = {
    "title": draw_title, "sky": draw_sky, "question": draw_question, "spectrum": draw_spectrum, "wave": draw_wave,
    "layers": draw_layers, "scatter": draw_scatter, "compare": draw_compare, "fact": draw_fact, "flow": draw_flow,
    "steps": draw_steps, "icon": draw_icon, "cycle": draw_cycle, "bars": draw_bars, "quiz": draw_quiz, "end": draw_end,
}
# Scenes that paint the whole picture themselves.
FULL_BLEED = {"sky", "photo"}

from .places import DRAWERS as _PLACE_DRAWERS  # noqa: E402  (places draws with the helpers above)
DRAWERS.update(_PLACE_DRAWERS)
from .board import draw_board  # noqa: E402
DRAWERS["board"] = draw_board
FULL_BLEED.add("board")
from .cine import draw_cine  # noqa: E402
DRAWERS["cine"] = draw_cine
FULL_BLEED.add("cine")
