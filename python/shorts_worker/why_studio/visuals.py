"""The moving pictures of Everyday Why: diagrams and scenes drawn with Pillow, nothing taken from anywhere.

Every drawer is draw(img, d, args, t, dur, rng_seed): it paints the area above the captions at time t
(seconds since the scene started) of a scene lasting dur seconds.
"""
import math, random

import numpy as np
from PIL import Image, ImageDraw

from . import look as L
from .text import draw_block, is_urdu, measure, font, block_height

W, H = 1920, 1080
TOP, BOTTOM = 120, 850          # the picture area; captions sit below BOTTOM
NAVY, NAVY2 = (11, 21, 48), (22, 42, 88)
WHITE, MUTED = (245, 247, 252), (160, 176, 210)
YELLOW, CYAN, CORAL, GREEN, PURPLE, ORANGE = (255, 200, 61), (79, 209, 255), (255, 107, 107), (95, 220, 140), (176, 132, 255), (255, 150, 70)
RAINBOW = [(235, 64, 52), (255, 140, 40), (255, 214, 50), (80, 200, 90), (60, 120, 255), (140, 80, 220)]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def appear(t, start, length=0.6):
    return ease((t - start) / length)


def mix(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


_bg = {}


def gradient(top, bottom, size=(W, H)):
    key = (top, bottom, size)
    if key not in _bg:
        h = size[1]
        k = np.linspace(0, 1, h)[:, None]
        rows = (np.array(top)[None, :] * (1 - k) + np.array(bottom)[None, :] * k).astype(np.uint8)
        _bg[key] = np.repeat(rows[:, None, :], size[0], axis=1)
    return _bg[key]


def base_frame(kind, seed=0, t=0.0):
    """The studio backdrop (deep blue light with soft out-of-focus lights), as RGBA."""
    return L.backdrop(seed, t)


def dust(d, t, seed=3, n=22):
    """Fine specks floating in the light."""
    rnd = random.Random(seed)
    for _ in range(n):
        x = (rnd.uniform(0, W) + t * rnd.uniform(4, 14)) % W
        y = (rnd.uniform(TOP, H) - t * rnd.uniform(2, 8)) % H
        r = rnd.uniform(1.2, 2.6)
        a = int(60 + 70 * (0.5 + 0.5 * math.sin(t * rnd.uniform(0.5, 1.5) + x)))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(150, 185, 255, a))


def arrow(d, a, b, color, width=8, head=26):
    d.line([a, b], fill=color, width=width)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    p1 = (b[0] - head * math.cos(ang - 0.45), b[1] - head * math.sin(ang - 0.45))
    p2 = (b[0] - head * math.cos(ang + 0.45), b[1] - head * math.sin(ang + 0.45))
    d.polygon([b, p1, p2], fill=color)


def rounded(d, box, fill, radius=28, outline=None, width=0):
    L.card(d, box, fill, radius, outline, width)


def label(d, text, cx, top, size=60, fill=WHITE, maxw=1500, lines=2):
    return draw_block(d, text, cx, top, size, fill, maxw, lines)


def split_label(text):
    """'Heading: detail' becomes (heading, detail); works with the Urdu colon too."""
    for sep in (":", "؛"):
        if sep in text:
            a, b = text.split(sep, 1)
            return a.strip(), b.strip()
    return text.strip(), ""


# ---------------------------------------------------------------- icons
def icon(d, name, cx, cy, r, t=0.0):
    """Simple drawn icons. Unknown names get a badge with a question mark."""
    name = (name or "").lower()
    if name in ("sun",):
        for i in range(12):
            a = i * math.pi / 6 + t * 0.4
            d.line([(cx + math.cos(a) * r * 1.15, cy + math.sin(a) * r * 1.15), (cx + math.cos(a) * r * 1.45, cy + math.sin(a) * r * 1.45)], fill=YELLOW, width=int(r * 0.12))
        L.glow(d, cx, cy, r * 2.2, (255, 190, 80))
        L.sphere(d, cx, cy, r, (255, 205, 70))
    elif name in ("moon",):
        L.glow(d, cx, cy, r * 1.9, (150, 170, 230))
        L.sphere(d, cx, cy, r, (232, 232, 222))
        for dx, dy, s in ((-0.3, -0.2, 0.18), (0.25, 0.3, 0.13), (0.35, -0.35, 0.1)):
            d.ellipse((cx + dx * r - s * r, cy + dy * r - s * r, cx + dx * r + s * r, cy + dy * r + s * r), fill=(205, 205, 196))
    elif name in ("earth", "planet"):
        L.glow(d, cx, cy, r * 1.5, (80, 150, 255))
        L.sphere(d, cx, cy, r, (52, 120, 220))
        for dx, dy, s in ((-0.35, -0.3, 0.45), (0.3, 0.25, 0.4), (0.2, -0.45, 0.25)):
            x, y = cx + dx * r + math.sin(t * 0.5) * r * 0.05, cy + dy * r
            d.ellipse((x - s * r, y - s * r * 0.7, x + s * r, y + s * r * 0.7), fill=(80, 190, 110))
        if name == "planet":
            d.arc((cx - r * 1.7, cy - r * 0.45, cx + r * 1.7, cy + r * 0.45), 200, 340, fill=(255, 214, 140), width=int(r * 0.12))
    elif name in ("eye",):
        blink = 1.0 if (t % 4) > 0.2 else 0.15
        d.ellipse((cx - r * 1.5, cy - r * 0.8 * blink, cx + r * 1.5, cy + r * 0.8 * blink), fill=WHITE)
        if blink > 0.5:
            d.ellipse((cx - r * 0.6, cy - r * 0.6, cx + r * 0.6, cy + r * 0.6), fill=(60, 120, 255))
            d.ellipse((cx - r * 0.28, cy - r * 0.28, cx + r * 0.28, cy + r * 0.28), fill=(10, 10, 20))
            d.ellipse((cx + r * 0.12, cy - r * 0.35, cx + r * 0.3, cy - r * 0.17), fill=WHITE)
    elif name in ("mountain", "mountains"):
        for k, (col, dx, s) in enumerate((((120, 150, 200), -0.5, 1.0), ((150, 175, 220), 0.45, 0.8), ((90, 115, 170), 0.0, 1.2))):
            x = cx + dx * r
            d.polygon([(x - r * s, cy + r * 0.8), (x, cy - r * s * 0.9), (x + r * s, cy + r * 0.8)], fill=col)
            d.polygon([(x - r * s * 0.22, cy - r * s * 0.7), (x, cy - r * s * 0.9), (x + r * s * 0.22, cy - r * s * 0.7)], fill=WHITE)
    elif name in ("drop", "water"):
        d.polygon([(cx, cy - r * 1.2), (cx - r * 0.75, cy + r * 0.1), (cx + r * 0.75, cy + r * 0.1)], fill=CYAN)
        d.ellipse((cx - r * 0.78, cy - r * 0.45, cx + r * 0.78, cy + r * 0.9), fill=CYAN)
    elif name in ("ice", "cube"):
        d.polygon([(cx - r, cy - r * 0.4), (cx, cy - r), (cx + r, cy - r * 0.4), (cx, cy + r * 0.2)], fill=(200, 235, 255))
        d.polygon([(cx - r, cy - r * 0.4), (cx, cy + r * 0.2), (cx, cy + r), (cx - r, cy + r * 0.4)], fill=(150, 210, 245))
        d.polygon([(cx + r, cy - r * 0.4), (cx, cy + r * 0.2), (cx, cy + r), (cx + r, cy + r * 0.4)], fill=(120, 190, 235))
    elif name in ("brain",):
        for dx, dy in ((-0.45, -0.2), (0.0, -0.45), (0.45, -0.2), (-0.35, 0.3), (0.35, 0.3)):
            d.ellipse((cx + dx * r - r * 0.55, cy + dy * r - r * 0.45, cx + dx * r + r * 0.55, cy + dy * r + r * 0.45), fill=(255, 160, 190), outline=(200, 90, 130), width=6)
    elif name in ("heart",):
        beat = 1 + 0.06 * math.sin(t * 6)
        rr = r * beat
        d.ellipse((cx - rr, cy - rr * 0.7, cx, cy + rr * 0.3), fill=CORAL)
        d.ellipse((cx, cy - rr * 0.7, cx + rr, cy + rr * 0.3), fill=CORAL)
        d.polygon([(cx - rr * 0.97, cy - rr * 0.05), (cx + rr * 0.97, cy - rr * 0.05), (cx, cy + rr * 1.05)], fill=CORAL)
    elif name in ("atom", "molecule"):
        for k in range(3):
            a = k * math.pi / 3 + t * 0.6
            pts = [(cx + math.cos(s) * r * 1.3 * math.cos(a) - math.sin(s) * r * 0.45 * math.sin(a), cy + math.cos(s) * r * 1.3 * math.sin(a) + math.sin(s) * r * 0.45 * math.cos(a)) for s in np.linspace(0, 2 * math.pi, 60)]
            d.line(pts + [pts[0]], fill=CYAN, width=5)
        L.sphere(d, cx, cy, r * 0.3, CORAL)
    elif name in ("bulb", "idea"):
        glow = 0.6 + 0.4 * math.sin(t * 3)
        L.glow(d, cx, cy - r * 0.25, r * (1.8 + 0.4 * glow), (255, 200, 80))
        d.ellipse((cx - r * 0.9, cy - r * 1.1, cx + r * 0.9, cy + r * 0.6), fill=mix((180, 150, 40), YELLOW, glow))
        rounded(d, (cx - r * 0.4, cy + r * 0.5, cx + r * 0.4, cy + r * 1.1), (170, 180, 200), radius=10)
    elif name in ("cloud",):
        for dx, dy, s in ((-0.5, 0.1, 0.55), (0.0, -0.2, 0.7), (0.5, 0.1, 0.55)):
            d.ellipse((cx + dx * r - s * r, cy + dy * r - s * r, cx + dx * r + s * r, cy + dy * r + s * r), fill=WHITE)
    elif name in ("fire", "flame"):
        f = 1 + 0.08 * math.sin(t * 9)
        d.polygon([(cx, cy - r * 1.3 * f), (cx - r * 0.8, cy + r * 0.2), (cx, cy + r), (cx + r * 0.8, cy + r * 0.2)], fill=ORANGE)
        d.polygon([(cx, cy - r * 0.5 * f), (cx - r * 0.4, cy + r * 0.4), (cx, cy + r * 0.9), (cx + r * 0.4, cy + r * 0.4)], fill=YELLOW)
    elif name in ("clock", "time"):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WHITE, outline=CYAN, width=10)
        a = t * 1.2
        d.line([(cx, cy), (cx + math.cos(a) * r * 0.75, cy + math.sin(a) * r * 0.75)], fill=NAVY, width=10)
        d.line([(cx, cy), (cx + math.cos(a / 12) * r * 0.45, cy + math.sin(a / 12) * r * 0.45)], fill=CORAL, width=14)
    elif name in ("thermometer", "heat", "cold"):
        rounded(d, (cx - r * 0.25, cy - r * 1.2, cx + r * 0.25, cy + r * 0.6), WHITE, radius=int(r * 0.25))
        level = 0.5 + 0.4 * math.sin(t)
        d.rectangle((cx - r * 0.12, cy + r * 0.5 - level * r * 1.5, cx + r * 0.12, cy + r * 0.6), fill=CORAL)
        d.ellipse((cx - r * 0.45, cy + r * 0.4, cx + r * 0.45, cy + r * 1.3), fill=CORAL)
    elif name in ("plant", "leaf", "tree"):
        d.line([(cx, cy + r), (cx, cy - r * 0.2)], fill=(60, 160, 80), width=int(r * 0.15))
        sway = math.sin(t) * 0.1
        d.ellipse((cx - r * (1.0 + sway), cy - r * 0.9, cx, cy), fill=GREEN)
        d.ellipse((cx, cy - r * 1.1, cx + r * (1.0 - sway), cy - r * 0.2), fill=GREEN)
    elif name in ("magnet",):
        d.arc((cx - r, cy - r, cx + r, cy + r), 180, 360, fill=CORAL, width=int(r * 0.45))
        d.rectangle((cx - r, cy, cx - r * 0.55, cy + r * 0.8), fill=CORAL)
        d.rectangle((cx + r * 0.55, cy, cx + r, cy + r * 0.8), fill=CORAL)
        d.rectangle((cx - r, cy + r * 0.55, cx - r * 0.55, cy + r * 0.8), fill=WHITE)
        d.rectangle((cx + r * 0.55, cy + r * 0.55, cx + r, cy + r * 0.8), fill=WHITE)
    else:
        L.sphere(d, cx, cy, r, PURPLE)
        f = font(int(r * 1.2), False, "black")
        d.text((cx, cy), "?", font=f, fill=WHITE, anchor="mm")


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


# ---------------------------------------------------------------- skies
SKIES = {
    "day": ((40, 110, 210), (150, 205, 255), (60, 130, 80)),
    "sunset": ((40, 40, 110), (255, 140, 70), (70, 40, 70)),
    "night": ((5, 8, 25), (25, 35, 80), (20, 30, 40)),
    "hazy": ((170, 185, 200), (225, 228, 230), (120, 130, 120)),
}


def draw_sky(img, d, args, t, dur, seed):
    mode = (args[0] if args else "day").lower()
    top, horizon, ground = SKIES.get(mode, SKIES["day"])
    img.paste(Image.fromarray(gradient(top, horizon, (W, 760))), (0, 0))
    d.rectangle((0, 760, W, H), fill=mix(horizon, (20, 20, 30), 0.65))
    if mode == "night":
        rnd = random.Random(seed)
        for _ in range(140):
            x, y = rnd.uniform(0, W), rnd.uniform(0, 600)
            tw = 0.5 + 0.5 * math.sin(t * rnd.uniform(1, 3) + x)
            r = 1.5 + tw * 1.5
            d.ellipse((x - r, y - r, x + r, y + r), fill=mix((120, 120, 160), WHITE, tw))
        icon(d, "moon", 1450, 230, 80, t)
    elif mode == "sunset":
        sy = 650 + t * 4
        L.glow(d, 1250, sy, 420, (255, 150, 70))
        L.sphere(d, 1250, sy, 120, (255, 180, 90))
    else:
        sun = (255, 245, 200) if mode == "hazy" else YELLOW
        L.glow(d, 1500, 220, 380, sun)
        L.glow(d, 1500, 220, 200, (255, 255, 235))
        d.ellipse((1410, 130, 1590, 310), fill=(255, 250, 225))
    if mode in ("day", "hazy"):
        rnd = random.Random(seed + 1)
        for i in range(5):
            x = (rnd.uniform(0, W) + t * rnd.uniform(8, 20)) % (W + 600) - 300
            y = rnd.uniform(200, 470)
            L.cloud(d, x, y, rnd.uniform(300, 520), seed + i)
    far = mix(mix(ground, horizon, 0.55), (0, 0, 0), 0.1)
    pts = [(x, 690 + 40 * math.sin(x / 340 + seed * 2) + 18 * math.sin(x / 90 + seed)) for x in range(0, W + 40, 20)]
    d.polygon([(0, H)] + pts + [(W, H)], fill=far)
    hill = mix(ground, (0, 0, 0), 0.25)
    pts = [(x, 740 + 50 * math.sin(x / 260 + seed) + 10 * math.sin(x / 70)) for x in range(0, W + 40, 20)]
    d.polygon([(0, H)] + pts + [(W, H)], fill=hill)


# ---------------------------------------------------------------- diagrams
def draw_title(img, d, args, t, dur, seed, title=""):
    dust(d, t, seed)
    k = appear(t, 0.2, 0.8)
    q = font(int(260 * (0.6 + 0.4 * k)), False, "black")
    d.text((W / 2, 330), "?", font=q, fill=mix(NAVY, YELLOW, k), anchor="mm")
    draw_block(d, title, W / 2, 470, 96, mix(NAVY, WHITE, appear(t, 0.6, 0.8)), 1600, 2)
    f = font(44, False, "bold")
    d.text((W / 2, 760), "EVERYDAY WHY", font=f, fill=mix(NAVY, CYAN, appear(t, 1.2, 0.8)), anchor="mm")


def draw_question(img, d, args, t, dur, seed):
    dust(d, t, seed)
    k = appear(t, 0, 0.7)
    r = 150 * (0.7 + 0.3 * k)
    cx = 1600 if is_urdu(args[0] if args else "") else 320
    L.glow(d, cx, 470, r * 2.0, (255, 180, 60))
    L.sphere(d, cx, 470, r, YELLOW)
    d.text((cx, 470), "?", font=font(int(r * 1.5), False, "black"), fill=NAVY, anchor="mm")
    text = args[0] if args else ""
    left = 160 if cx > W / 2 else 560
    right = 1360 if cx > W / 2 else 1780
    draw_block(d, text, (left + right) / 2, 330, 76, mix(NAVY, WHITE, appear(t, 0.3, 0.8)), right - left, 3)


def draw_spectrum(img, d, args, t, dur, seed):
    dust(d, t, seed)
    k = appear(t, 0.2, 1.2)
    beam_end = 300 + 560 * k
    d.polygon([(80, 470), (beam_end, 455), (beam_end, 485)], fill=WHITE)
    d.line([(80, 470), (beam_end, 470)], fill=WHITE, width=18)
    px, py = 900, 470
    d.polygon([(px - 150, py + 150), (px + 150, py + 150), (px, py - 170)], fill=(170, 215, 255, 150), outline=(235, 245, 255), width=5)
    d.polygon([(px - 120, py + 132), (px - 20, py + 132), (px - 10, py - 110)], fill=(220, 240, 255, 70))
    fan = appear(t, 1.4, 1.6)
    for i, col in enumerate(RAINBOW):
        ang = -0.22 + i * 0.09
        length = 760 * fan
        x2, y2 = px + 60 + math.cos(ang) * length, py + math.sin(ang) * length
        d.line([(px + 60, py), (x2, y2)], fill=col, width=20)
    if fan > 0: L.glow(d, px + 60, py, 160 * fan, (255, 255, 255))
    names = ["سرخ", "نارنجی", "پیلا", "ہرا", "نیلا", "جامنی"]
    for i, (col, name) in enumerate(zip(RAINBOW, names)):
        a = appear(t, 3.0 + i * 0.35, 0.5)
        if a <= 0: continue
        ang = -0.22 + i * 0.09
        x2, y2 = px + 60 + math.cos(ang) * 800, py + math.sin(ang) * 800
        draw_block(d, name, min(x2 + 70, W - 90), y2 - 40, 44, mix(NAVY, col, a), 220, 1)


def draw_wave(img, d, args, t, dur, seed):
    dust(d, t, seed)
    rows = args or ["Long", "Short"]
    for i, text in enumerate(rows[:3]):
        head, detail = split_label(text)
        y = 330 + i * 300
        low = (head + detail).lower()
        short = any(w in low for w in ("short", "چھوٹ", "نیل", "blue", "جامنی"))
        color = (60, 120, 255) if short else (235, 64, 52)
        if "جامنی" in low or "violet" in low: color = PURPLE
        wl = 120 if short else 380
        k = appear(t, 0.3 + i * 0.6, 1.0)
        x_end = 160 + 1180 * k
        pts = [(x, y + 80 * math.sin(2 * math.pi * (x - t * 160) / wl)) for x in range(160, int(x_end), 6)]
        if len(pts) > 1: d.line(pts, fill=color, width=10)
        if k > 0.9:
            x0 = 400
            d.line([(x0, y - 120), (x0 + wl, y - 120)], fill=WHITE, width=4)
            for x in (x0, x0 + wl): d.line([(x, y - 135), (x, y - 105)], fill=WHITE, width=4)
        a = appear(t, 0.8 + i * 0.6, 0.6)
        draw_block(d, head, 1620, y - 70, 60, mix(NAVY, color, a), 520, 1)
        if detail: draw_block(d, detail, 1620, y + 40, 46, mix(NAVY, WHITE, a), 520, 1)


def draw_layers(img, d, args, t, dur, seed):
    dust(d, t, seed)
    items = args or ["", "", ""]
    n = len(items)
    colors = [mix((15, 20, 60), (40, 110, 210), i / max(1, n - 1)) for i in range(n)]
    colors[-1] = (70, 120, 80) if n > 1 else colors[-1]
    h = (BOTTOM - TOP - 40) / n
    for i, text in enumerate(items):
        k = appear(t, 0.3 + i * 0.7, 0.7)
        if k <= 0: continue
        y0 = TOP + 20 + i * h
        rounded(d, (220, y0 + 8, 220 + 1480 * k, y0 + h - 8), colors[i], radius=26)
        if k > 0.6: draw_block(d, text, W / 2, y0 + h / 2 - 50, 64, WHITE, 1300, 1)
    if n >= 2:
        k = appear(t, 0.3 + n * 0.7, 1.2)
        x = 1500 - 300 * k
        arrow(d, (1600, TOP + 30), (x, TOP + 30 + (BOTTOM - TOP - 120) * k), YELLOW, 10, 34)


def draw_scatter(img, d, args, t, dur, seed):
    dust(d, t, seed)
    rnd = random.Random(seed)
    mols = [(rnd.uniform(700, 1500), rnd.uniform(220, 780)) for _ in range(26)]
    for (x, y) in mols:
        L.sphere(d, x, y, 15, (150, 168, 210))
    k = appear(t, 0.2, 1.0)
    d.line([(60, 500), (60 + 600 * k, 500)], fill=WHITE, width=22)
    for i in range(4):
        x = (t * 520 + i * 470) % 1900
        if x > 650:
            d.line([(x, 500), (x + 60, 500)], fill=(255, 120, 80), width=12)
    rnd2 = random.Random(seed + 7)
    for i in range(70):
        start = rnd2.uniform(0.8, max(1.0, dur))
        ox, oy = mols[rnd2.randrange(len(mols))]
        ang = rnd2.uniform(0, 2 * math.pi)
        age = t - start
        if age < 0 or age > 2.2: continue
        dist = age * 260
        x, y = ox + math.cos(ang) * dist, oy + math.sin(ang) * dist
        if TOP < y < BOTTOM:
            r = 9
            L.glow(d, x, y, 40, (70, 140, 255))
            d.ellipse((x - r, y - r, x + r, y + r), fill=(120, 180, 255))
            tail = (ox + math.cos(ang) * max(0, dist - 70), oy + math.sin(ang) * max(0, dist - 70))
            d.line([tail, (x, y)], fill=(70, 140, 255), width=5)


def draw_compare(img, d, args, t, dur, seed):
    dust(d, t, seed)
    items = (args + ["", ""])[:2]
    urdu = is_urdu("".join(items))
    order = [1, 0] if urdu else [0, 1]
    for slot, idx in enumerate(order):
        text = items[idx]
        head, detail = split_label(text)
        k = appear(t, 0.2 + idx * 0.9, 0.7)
        if k <= 0: continue
        x0 = 140 + slot * 840
        low = text.lower()
        tint = CYAN
        for keys, col in (((
            "سرخ", "red", "غروب", "sunset", "مریخ", "mars", "گرم", "hot"), CORAL), (("نیل", "blue", "دوپہر", "midday", "زمین", "earth", "ٹھنڈ", "cold"), CYAN)):
            if any(w in low for w in keys): tint = col; break
        rounded(d, (x0, TOP + 40 + (1 - k) * 60, x0 + 800, BOTTOM - 20), mix(NAVY, mix(NAVY2, tint, 0.28), k), radius=40, outline=mix(NAVY, tint, k), width=6)
        name = guess_icon(text)
        cy = TOP + 230
        if name: icon(d, name, x0 + 400, cy, 95, t)
        else:
            L.sphere(d, x0 + 400, cy, 95, mix(NAVY, tint, k))
        draw_block(d, head, x0 + 400, TOP + 360, 66, mix(NAVY, WHITE, k), 700, 2)
        if detail: draw_block(d, detail, x0 + 400, TOP + 500, 52, mix(NAVY, tint, k), 700, 2)
    if appear(t, 1.2, 0.5) > 0:
        d.text((W / 2, 480), "VS", font=font(64, False, "black"), fill=YELLOW, anchor="mm")


def draw_fact(img, d, args, t, dur, seed):
    dust(d, t, seed)
    text = args[0] if args else ""
    k = appear(t, 0.1, 0.8)
    icon(d, "bulb", W / 2, 260, 90 * (0.7 + 0.3 * k), t)
    rounded(d, (200, 400, W - 200, 800), mix(NAVY, NAVY2, k), radius=44, outline=mix(NAVY, YELLOW, k), width=6)
    h = block_height(d, text, 80, 1360, 3)
    draw_block(d, text, W / 2, 600 - h / 2, 80, mix(NAVY, WHITE, appear(t, 0.5, 0.8)), 1360, 3)


def _boxes(d, items, t, dur, connect=True, ring=False):
    n = len(items)
    urdu = is_urdu("".join(items))
    gap = (dur * 0.7) / max(1, n)
    if ring:
        cx, cy, R = W / 2, 490, 300
        spots = [(cx + R * math.cos(-math.pi / 2 + i * 2 * math.pi / n), cy + R * math.sin(-math.pi / 2 + i * 2 * math.pi / n)) for i in range(n)]
    else:
        per = min(n, 4)
        rows = math.ceil(n / per)
        spots = []
        for i in range(n):
            r_, c_ = divmod(i, per)
            if urdu: c_ = per - 1 - c_
            spots.append((W / 2 + (c_ - (per - 1) / 2) * 440, 300 + r_ * 300 + (0 if rows > 1 else 170)))
    for i, (text, (x, y)) in enumerate(zip(items, spots)):
        k = appear(t, 0.3 + i * gap, 0.6)
        if k <= 0: continue
        if connect and i > 0:
            px, py = spots[i - 1]
            dx, dy = x - px, y - py
            dist = math.hypot(dx, dy) or 1
            a = (px + dx / dist * 190, py + dy / dist * 110)
            b = (px + dx / dist * (190 + (dist - 380) * k), py + dy / dist * (110 + (dist - 220) * k))
            arrow(d, a, b, YELLOW, 8, 26)
        col = mix(NAVY, [CYAN, YELLOW, CORAL, GREEN, PURPLE, ORANGE][i % 6], k)
        rounded(d, (x - 190, y - 105, x + 190, y + 105), mix(NAVY, NAVY2, k), radius=30, outline=col, width=6)
        draw_block(d, text, x, y - block_height(d, text, 46, 340, 3) / 2, 46, mix(NAVY, WHITE, k), 340, 3)
    if ring and n > 1:
        a = t * 0.8
        L.glow(d, W / 2 + 300 * math.cos(a), 490 + 300 * math.sin(a), 60, (255, 200, 60))
        L.sphere(d, W / 2 + 300 * math.cos(a), 490 + 300 * math.sin(a), 15, YELLOW)


def draw_flow(img, d, args, t, dur, seed):
    dust(d, t, seed)
    _boxes(d, args, t, dur)


def draw_cycle(img, d, args, t, dur, seed):
    dust(d, t, seed)
    d.ellipse((W / 2 - 300, 190, W / 2 + 300, 790), outline=(70, 95, 160, 160), width=6)
    _boxes(d, args, t, dur, connect=False, ring=True)


def draw_steps(img, d, args, t, dur, seed):
    dust(d, t, seed)
    n = max(1, len(args))
    urdu = is_urdu("".join(args))
    gap = (dur * 0.75) / n
    row = min(160, (BOTTOM - TOP - 40) / n)
    current = min(n - 1, int(max(0, t - 0.3) / gap)) if gap > 0 else 0
    for i, text in enumerate(args):
        k = appear(t, 0.3 + i * gap, 0.5)
        if k <= 0: continue
        y = TOP + 40 + i * row
        on = i == current
        fill = mix(NAVY, (40, 58, 110) if on else NAVY2, k)
        rounded(d, (160, y, W - 160, y + row - 20), fill, radius=28, outline=mix(NAVY, YELLOW if on else (60, 80, 130), k), width=4)
        bx = W - 240 if urdu else 240
        L.sphere(d, bx, y + (row - 20) / 2, 48, mix(NAVY, YELLOW, k))
        d.text((bx, y + (row - 20) / 2), str(i + 1), font=font(56, False, "black"), fill=NAVY, anchor="mm")
        tx = W - 330 if urdu else 330
        draw_block(d, text, tx, y + (row - 20) / 2 - block_height(d, text, 52, 1300, 1) / 2, 52, mix(NAVY, WHITE, k), 1300, 1, align="right" if urdu else "left")


def draw_icon(img, d, args, t, dur, seed):
    dust(d, t, seed)
    name = args[0] if args else ""
    k = appear(t, 0.1, 0.8)
    bob = math.sin(t * 1.5) * 12
    L.glow(d, W / 2, 480 + bob, 420, mix(NAVY, (60, 100, 200), k))
    icon(d, name, W / 2, 480 + bob, 190 * (0.6 + 0.4 * k), t)


def draw_bars(img, d, args, t, dur, seed):
    dust(d, t, seed)
    items = []
    for part in args:
        if "=" in part:
            name, value = part.rsplit("=", 1)
            try: items.append((name.strip(), float(value)))
            except ValueError: pass
    if not items: return
    top = max(v for _, v in items) or 1
    urdu = is_urdu("".join(n for n, _ in items))
    row = min(150, (BOTTOM - TOP - 40) / len(items))
    for i, (name, value) in enumerate(items):
        k = appear(t, 0.4 + i * 0.5, 1.0)
        y = TOP + 40 + i * row
        length = 1000 * (value / top) * k
        col = [CYAN, YELLOW, CORAL, GREEN, PURPLE, ORANGE][i % 6]
        if urdu:
            d.rounded_rectangle((1340 - length, y + 20, 1340, y + row - 30), radius=18, fill=col)
            draw_block(d, name, 1780, y + 10, 48, WHITE, 400, 1, align="right")
        else:
            d.rounded_rectangle((580, y + 20, 580 + length, y + row - 30), radius=18, fill=col)
            draw_block(d, name, 140, y + 10, 48, WHITE, 400, 1, align="left")


def draw_quiz(img, d, args, t, dur, seed):
    dust(d, t, seed)
    k = appear(t, 0.1, 0.7)
    rounded(d, (W / 2 - 260, 170, W / 2 + 260, 270), mix(NAVY, YELLOW, k), radius=50)
    d.text((W / 2, 220), "YOUR TURN", font=font(54, False, "black"), fill=NAVY, anchor="mm")
    text = args[0] if args else ""
    draw_block(d, text, W / 2, 340, 70, mix(NAVY, WHITE, appear(t, 0.5, 0.8)), 1500, 3)
    bx, by = W / 2, 720
    a = appear(t, 1.2, 0.6)
    rounded(d, (bx - 120, by - 70, bx + 120, by + 50), mix(NAVY, CYAN, a), radius=30)
    d.polygon([(bx - 40, by + 48), (bx - 80, by + 100), (bx + 10, by + 48)], fill=mix(NAVY, CYAN, a))
    for i in range(3):
        d.ellipse((bx - 60 + i * 60 - 12, by - 22, bx - 60 + i * 60 + 12, by + 2), fill=NAVY)


def draw_end(img, d, args, t, dur, seed):
    dust(d, t, seed)
    k = appear(t, 0.1, 0.8)
    draw_block(d, "دیکھنے کا شکریہ!", W / 2, 240, 96, mix(NAVY, WHITE, k), 1500, 1)
    pulse = 1 + 0.04 * math.sin(t * 5)
    bw, bh = 300 * pulse, 70 * pulse
    rounded(d, (W / 2 - bw, 520 - bh, W / 2 + bw, 520 + bh), mix(NAVY, (230, 33, 23), appear(t, 0.6, 0.6)), radius=int(bh))
    d.text((W / 2, 520), "SUBSCRIBE", font=font(64, False, "black"), fill=WHITE, anchor="mm")
    draw_block(d, "ہر روز ایک نیا سوال، ایک نیا جواب", W / 2, 640, 54, mix(NAVY, CYAN, appear(t, 1.0, 0.6)), 1500, 1)


DRAWERS = {
    "title": draw_title, "sky": draw_sky, "question": draw_question, "spectrum": draw_spectrum, "wave": draw_wave,
    "layers": draw_layers, "scatter": draw_scatter, "compare": draw_compare, "fact": draw_fact, "flow": draw_flow,
    "steps": draw_steps, "icon": draw_icon, "cycle": draw_cycle, "bars": draw_bars, "quiz": draw_quiz, "end": draw_end,
}
