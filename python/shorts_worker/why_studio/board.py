"""The evidence-board look: each line puts one real photo on a dark board, the camera leans in,
and a year or number slams on at the word the narrator says. One hero per line, little text.

A board scene's args[0] is a JSON list with one shot: {path, credit, label?, stamp?}. The episode
adds the line's timing (`spans`) so the stamp can land on its word."""
import json, math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

from . import visuals as V
from .text import draw_block, font

W, H = V.W, V.H
BW, BH = 2112, 1188            # a little larger than the frame, so the camera can move
PAPER = (238, 232, 216)
STAMP_BG = (246, 196, 60)
STAMP_INK = (24, 20, 16)
NAME_BAR = (176, 34, 34)
ENTER = 0.55                   # seconds for a print to land


@lru_cache(maxsize=1)
def board_texture():
    """Dark warm charcoal with soft blotches and fine fibres; made once per worker."""
    rng = np.random.default_rng(7)
    low = rng.normal(0, 1, (BH // 48 + 2, BW // 48 + 2)).astype(np.float32)
    low = np.array(Image.fromarray(((low - low.min()) / (np.ptp(low) or 1) * 255).astype(np.uint8)).resize((BW, BH), Image.BICUBIC), np.float32) / 255
    fine = rng.normal(0, 1, (BH, BW)).astype(np.float32)
    fine = np.array(Image.fromarray(np.clip(fine * 40 + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255 - 0.5
    base = np.array([26, 23, 21], np.float32)
    v = (0.75 + 0.5 * low)[..., None] * base + fine[..., None] * 14
    yy, xx = np.mgrid[0:BH, 0:BW].astype(np.float32)
    vig = 1 - 0.55 * (((xx - BW / 2) / (BW / 2)) ** 2 + ((yy - BH / 2) / (BH / 2)) ** 2) ** 1.2
    return Image.fromarray(np.clip(v * vig[..., None], 0, 255).astype(np.uint8))


def _rot(seed):
    r = (((seed * 7919) % 100) / 100 - 0.5) * 3.2
    return r if abs(r) > 0.5 else (0.7 if r >= 0 else -0.7)


@lru_cache(maxsize=6)
def plate(path, seed):
    """The board with this photo pinned to it as a print (shadow, border, pin), plus where it sits."""
    src = Image.open(path).convert("RGB")
    maxw, maxh = 1360, 630
    k = min(maxw / src.width, maxh / src.height)
    photo = src.resize((max(1, int(src.width * k)), max(1, int(src.height * k))), Image.LANCZOS)
    if k > 1.2: photo = photo.filter(ImageFilter.UnsharpMask(2, 60, 3))
    photo = ImageOps.autocontrast(photo, cutoff=0.5)
    b = 16
    card = Image.new("RGBA", (photo.width + 2 * b, photo.height + 2 * b), PAPER + (255,))
    card.paste(photo, (b, b))
    card = card.rotate(_rot(seed), resample=Image.BICUBIC, expand=True)
    # Mood: a blurred, darkened copy of the photo bleeds into the board.
    mood = ImageOps.fit(src, (BW // 8, BH // 8)).filter(ImageFilter.GaussianBlur(6)).resize((BW, BH), Image.BICUBIC)
    bg = Image.blend(board_texture(), Image.blend(mood, Image.new("RGB", (BW, BH)), 0.72), 0.45).convert("RGBA")
    cx, cy = BW // 2 + ((seed * 37) % 120 - 60), int(BH * 0.40)
    x, y = cx - card.width // 2, cy - card.height // 2
    shadow = Image.new("RGBA", (BW, BH), (0, 0, 0, 0))
    alpha = card.split()[3].point(lambda a: int(a * 0.75))
    shadow.paste(Image.new("RGBA", card.size, (0, 0, 0, 255)), (x + 22, y + 30), alpha)
    bg.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(22)))
    return bg.convert("RGB"), card, (x, y)


def _pin(d, x, y):
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(150, 26, 26))
    d.ellipse((x - 6, y - 9, x + 2, y - 2), fill=(240, 150, 140))


def word_time(text, word, start, length):
    """When `word` is spoken in a line: its place in the text, as a share of the clip."""
    i = text.find(word) if word else -1
    if i < 0: return start + length * 0.6
    return start + length * min(0.95, (i + len(word) * 0.6) / max(1, len(text)))


def draw_board(img, d, args, t, dur, seed, spans=None):
    shots = json.loads(args[0]) if args and args[0].startswith("[") else []
    if not shots: return
    shot = shots[0]
    bg, card, (x, y) = plate(shot["path"], seed)
    world = bg.copy()
    # The print lands: slides in from the right, a little large, then settles.
    e = V.ease(min(1.0, t / ENTER))
    dx, s = int((1 - e) * 340), 1 + 0.06 * (1 - e)
    c = card if s == 1 else card.resize((int(card.width * s), int(card.height * s)), Image.BICUBIC)
    world.paste(c, (x + dx - (c.width - card.width) // 2, y - (c.height - card.height) // 2), c)
    wd = ImageDraw.Draw(world)
    _pin(wd, x + dx + card.width // 2, y + 22)
    # Camera: a slow push towards the print's centre, a touch of roll comes from the print itself.
    z = 1.0 + 0.085 * V.ease(min(1.0, t / max(1.0, dur)))
    shake = 0.0
    stamp = shot.get("stamp")
    st = None
    if stamp and spans:
        o, length, text = spans[0]
        st = word_time(text, shot.get("at"), o, length)
        if 0 <= t - st < 0.35: shake = 9 * (1 - (t - st) / 0.35)
    fx, fy = x + card.width / 2, y + card.height / 2
    cw, ch = W / z, H / z
    left = min(max(0, fx - cw / 2 + math.sin(t * 13) * shake), BW - cw)
    top = min(max(0, fy - ch / 2 + 85 / z + math.cos(t * 17) * shake), BH - ch)
    frame = world.resize((W, H), Image.BILINEAR, box=(left, top, left + cw, top + ch))
    img.paste(frame.convert("RGBA"), (0, 0))
    # Name bar under the print.
    label = shot.get("label")
    if label:
        a = min(V.appear(t, 0.7, 0.4), 1 - V.appear(t, dur - 0.6, 0.4))
        if a > 0:
            bx, by = 90, 700
            tw = d.textbbox((0, 0), label, font=font(46, True), direction="rtl", language="ur")
            w = tw[2] - tw[0] + 60
            d.rectangle((bx, by, bx + int(w * a), by + 78), fill=NAME_BAR + (int(235 * a),))
            if a > 0.6:
                d.text((bx + w - 30, by + 36), label, font=font(46, True), fill=(255, 255, 255, int(255 * (a - 0.6) / 0.4)), anchor="rm", direction="rtl", language="ur")
    # The stamp: a yellow block with a year or number, slammed on at its word.
    if stamp and st is not None and t >= st:
        p = min(1.0, (t - st) / 0.14)
        sc = 1.7 - 0.7 * V.ease(p)
        f = font(int(118 * sc), False, "black")
        box = d.textbbox((0, 0), stamp, font=f)
        tw_, th_ = box[2] - box[0], box[3] - box[1]
        layer = Image.new("RGBA", (tw_ + 70, th_ + 60), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.rectangle((0, 0, layer.width, layer.height), fill=STAMP_BG + (int(240 * p),))
        ld.text((35 - box[0], 30 - box[1]), stamp, font=f, fill=STAMP_INK + (int(255 * p),))
        layer = layer.rotate(-2.5, resample=Image.BICUBIC, expand=True)
        cx, cy = W - 120 - layer.width // 2, 180 + layer.height // 2
        img.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))
    credit = shot.get("credit")
    if credit:
        d.text((W - 40, H - 26), credit, font=font(16, False, "bold"), fill=V.rgba(V.TXT, 0.55), anchor="rm")


def whoosh(sr, length=0.5, seed=0):
    """A soft air whoosh for a print sliding in: band-passed noise that swells and fades."""
    rng = np.random.default_rng(seed)
    n = int(sr * length)
    noise = rng.normal(0, 1, n).astype(np.float32)
    spec = np.fft.rfft(noise)
    f = np.fft.rfftfreq(n, 1 / sr)
    spec *= np.exp(-((np.log(f + 1) - np.log(1400)) ** 2) / 0.9)
    out = np.fft.irfft(spec, n).astype(np.float32)
    env = np.sin(np.linspace(0, np.pi, n)) ** 2.2
    out *= env
    return out / (np.max(np.abs(out)) or 1) * 0.5


def thud(sr, seed=0):
    """A short low knock for a stamp."""
    n = int(sr * 0.35)
    tt = np.arange(n) / sr
    body = np.sin(2 * np.pi * (70 + 60 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 14)
    click = np.random.default_rng(seed).normal(0, 1, n) * np.exp(-tt * 120) * 0.3
    return ((body + click) * 0.7).astype(np.float32)
