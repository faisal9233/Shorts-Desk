"""The cinematic finish of Everyday Why: depth, light and texture laid over the drawn diagrams.

Everything here is made on the laptop with numpy and Pillow; nothing is downloaded. The slow parts
(the backdrop, the bokeh, the vignette, the grain, shapes and shading) are built once and reused, so
a frame costs only a few image operations.
"""
import math, random
from collections import OrderedDict

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

W, H = 1920, 1080


class _Lru(OrderedDict):
    def __init__(self, limit):
        super().__init__(); self.limit = limit

    def get_or(self, key, make):
        if key in self:
            self.move_to_end(key); return self[key]
        value = make(); self[key] = value
        if len(self) > self.limit: self.popitem(last=False)
        return value


_once = {}
_shapes = _Lru(240)


def over(img, sprite, x, y):
    """Lays an RGBA sprite over img the proper way ("over"), clipped to the frame."""
    x, y = int(round(x)), int(round(y))
    if img.mode != "RGBA":
        img.paste(sprite, (x, y), sprite); return
    sx0, sy0 = max(0, -x), max(0, -y)
    sx1, sy1 = min(sprite.width, img.width - x), min(sprite.height, img.height - y)
    if sx1 <= sx0 or sy1 <= sy0: return
    part = sprite if (sx0, sy0, sx1, sy1) == (0, 0, sprite.width, sprite.height) else sprite.crop((sx0, sy0, sx1, sy1))
    img.alpha_composite(part, dest=(x + sx0, y + sy0))


def _cached(key, make):
    if key not in _once: _once[key] = make()
    return _once[key]


# ------------------------------------------------------------------ backdrop
def _backdrop_base():
    """Deep blue studio: a vertical ramp with a soft pool of light up and to the right."""
    y = np.linspace(0, 1, H)[:, None, None]
    x = np.linspace(0, 1, W)[None, :, None]
    top, bottom = np.array([7, 12, 30.0]), np.array([14, 26, 58.0])
    img = top * (1 - y) + bottom * y
    d = np.sqrt(((x - 0.64) * 1.7) ** 2 + (y - 0.30) ** 2)
    img = img + np.array([34, 56, 112.0]) * np.clip(1 - d / 0.95, 0, 1) ** 2.2
    d2 = np.sqrt(((x - 0.12) * 1.7) ** 2 + (y - 0.95) ** 2)
    img = img + np.array([40, 20, 70.0]) * np.clip(1 - d2 / 0.7, 0, 1) ** 2.4
    rgb = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")
    return rgb.convert("RGBA")


def _bokeh(seed):
    """Out-of-focus lights, bigger than the frame so the camera can drift over them."""
    bw, bh = int(W * 1.12), int(H * 1.12)
    small = Image.new("RGBA", (bw // 2, bh // 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(small)
    rnd = random.Random(seed * 97 + 11)
    colors = [(79, 209, 255), (120, 150, 255), (176, 132, 255), (255, 200, 120)]
    for _ in range(34):
        r = rnd.uniform(6, 48)
        x, y = rnd.uniform(0, bw / 2), rnd.uniform(0, bh / 2)
        c = rnd.choice(colors)
        a = int(rnd.uniform(10, 34))
        d.ellipse((x - r, y - r, x + r, y + r), fill=c + (a,))
        d.ellipse((x - r * 0.8, y - r * 0.8, x + r * 0.8, y + r * 0.8), fill=c + (int(a * 0.6),))
    small = small.filter(ImageFilter.GaussianBlur(3))
    return small.resize((bw, bh), Image.BICUBIC)


def backdrop(seed, t):
    base = _cached("base", _backdrop_base).copy()
    lights = _cached(("bokeh", seed % 5), lambda: _bokeh(seed % 5))
    ox = int((lights.width - W) / 2 + math.sin(t * 0.07 + seed) * (lights.width - W) * 0.45)
    oy = int((lights.height - H) / 2 + math.cos(t * 0.05 + seed * 0.7) * (lights.height - H) * 0.45)
    base.alpha_composite(lights.crop((ox, oy, ox + W, oy + H)))
    return base


# ------------------------------------------------------------------ depth
def drop_shadow(frame, layer, strength=0.55, offset=(0, 16)):
    """A soft shadow under everything on the drawn layer, computed at a quarter of the size."""
    alpha = layer.getchannel("A").resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5))
    alpha = alpha.resize((W, H), Image.BILINEAR).point(lambda v: int(v * strength))
    shade = Image.new("RGBA", (W, H), (2, 4, 14, 0))
    shade.putalpha(ImageChops.offset(alpha, *offset))
    frame.alpha_composite(shade)


def camera(img, t, dur, seed):
    """A slow push-in across the scene, drifting a little to one side."""
    k = min(1.0, max(0.0, t / max(1.0, dur)))
    k = k * k * (3 - 2 * k)
    z = 1.0 + 0.028 * k
    side = 1 if seed % 2 else -1
    cw, ch = W / z, H / z
    cx = W / 2 + side * (W - cw) * 0.35 * k
    cy = H / 2 - (H - ch) * 0.2 * k
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return img.resize((W, H), Image.BICUBIC, box=box)


# ------------------------------------------------------------------ light and colour
def bloom(img, threshold=150, amount=0.55):
    small = img.resize((W // 4, H // 4), Image.BILINEAR)
    lut = [0] * threshold + [min(255, int((v - threshold) * 255 / (255 - threshold) * amount * 1.6)) for v in range(threshold, 256)]
    glow = small.point(lut * 3).filter(ImageFilter.GaussianBlur(6))
    glow = glow.resize((W, H), Image.BILINEAR)
    return ImageChops.screen(img, glow)


def _grade_lut():
    out = []
    for ch, (lift, gain) in enumerate(((2, 1.02), (5, 1.0), (14, 0.98))):
        for v in range(256):
            x = v / 255
            x = x + 0.08 * math.sin(math.pi * (x - 0.5)) * x * (1 - x) * 4   # gentle S curve
            out.append(int(max(0, min(255, lift * (1 - x) + x * 255 * gain))))
    return out


def grade(img):
    return img.point(_cached("grade", _grade_lut))


def _vignette():
    y = np.linspace(-1, 1, H)[:, None]
    x = np.linspace(-1, 1, W)[None, :]
    d = np.sqrt((x * 0.92) ** 2 + (y * 1.05) ** 2)
    keep = 255 - np.clip((d - 0.62) / 0.75, 0, 1) ** 1.6 * 150
    g = Image.fromarray(keep.astype(np.uint8), "L")
    return Image.merge("RGB", (g, g, g))


def vignette(img):
    return ImageChops.multiply(img, _cached("vignette", _vignette))


def _grains():
    rnd = np.random.default_rng(7)
    out = []
    for _ in range(6):
        g = rnd.normal(0, 3.2, (H // 2, W // 2)) + 8
        g = Image.fromarray(np.clip(g, 0, 16).astype(np.uint8), "L").resize((W, H), Image.BILINEAR)
        out.append(Image.merge("RGB", (g, g, g)))
    return out


def grain(img, frame_no):
    g = _cached("grain", _grains)
    return ImageChops.add(img, g[frame_no % len(g)], scale=1.0, offset=-8)


# ------------------------------------------------------------------ shapes
def _aa_round_mask(w, h, radius):
    big = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(big).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), radius=radius * 2, fill=255)
    return big.resize((w, h), Image.LANCZOS)


def _card_parts(w, h, radius, width):
    outer = _aa_round_mask(w, h, radius)
    shade = np.linspace(255, 185, h)[:, None].repeat(w, 1).astype(np.uint8)
    shade = Image.merge("RGB", [Image.fromarray(shade)] * 3)
    hi = Image.new("L", (w, h), 0)
    hd = ImageDraw.Draw(hi)
    hd.rounded_rectangle((3, 2, w - 4, min(h - 1, radius * 2 + 4)), radius=radius, outline=60, width=2)
    hi = ImageChops.multiply(hi, Image.fromarray(np.linspace(255, 0, h)[:, None].repeat(w, 1).astype(np.uint8)))
    ring = None
    if width:
        inner = Image.new("L", (w, h), 0)
        inner.paste(_aa_round_mask(max(1, w - 2 * width), max(1, h - 2 * width), max(1, radius - width)), (width, width))
        ring = ImageChops.subtract(outer, inner)
    return outer, shade, hi, ring


def lighten(c, k):
    return tuple(int(v + (255 - v) * k) for v in c[:3])


def card(d, box, fill, radius=28, outline=None, width=0):
    """A rounded panel with a soft vertical light, a glint along the top and a smooth edge."""
    img = getattr(d, "_image", None)
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    w, h = x1 - x0, y1 - y0
    if img is None or w < 24 or h < 24:
        d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width); return
    radius = int(min(radius, w / 2, h / 2))
    outer, shade, hi, ring = _shapes.get_or(("card", w, h, radius, width if outline else 0), lambda: _card_parts(w, h, radius, width if outline else 0))
    body = ImageChops.multiply(Image.new("RGB", (w, h), lighten(fill, 0.10)), shade)
    img.paste(body, (x0, y0), outer)
    if outline and ring is not None: img.paste(tuple(outline[:3]), (x0, y0), ring)


def _sphere(r, color):
    size = 2 * r + 4
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) - (size - 1) / 2
    dist = np.sqrt(xx ** 2 + yy ** 2)
    alpha = np.clip(r - dist + 0.5, 0, 1)
    nz = np.sqrt(np.clip(1 - (dist / r) ** 2, 0, 1))
    nx, ny = xx / r, yy / r
    light = np.clip(-0.45 * nx - 0.55 * ny + 0.70 * nz, 0, 1)
    base = np.array(color, np.float32)[None, None, :]
    rgb = base * (0.50 + 0.62 * light[..., None])
    rim = np.clip((dist / r - 0.82) / 0.18, 0, 1)[..., None]
    rgb = rgb * (1 - 0.25 * rim)
    spec = np.clip(light, 0, 1) ** 24 * 0.55
    rgb = rgb + (255 - rgb) * spec[..., None]
    out = np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def sphere(d, cx, cy, r, color):
    """A lit ball: shaded from the upper left with a small highlight."""
    img = getattr(d, "_image", None)
    r = max(2, int(round(r / 2) * 2))
    if img is None or r < 6:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color); return
    sprite = _shapes.get_or(("sphere", r, tuple(color[:3])), lambda: _sphere(r, tuple(color[:3])))
    over(img, sprite, cx - sprite.width / 2, cy - sprite.height / 2)


def _glow(r, color):
    size = int(r * 2)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) - (size - 1) / 2
    a = np.clip(1 - np.sqrt(xx ** 2 + yy ** 2) / r, 0, 1) ** 2.6 * 150
    out = np.zeros((size, size, 4), np.uint8)
    out[..., :3] = color; out[..., 3] = a.astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def glow(d, cx, cy, r, color):
    """A soft halo of light, for the sun, a bulb or a bright point."""
    img = getattr(d, "_image", None)
    if img is None: return
    r = max(8, int(round(r / 8) * 8))
    sprite = _shapes.get_or(("glow", r, tuple(color[:3])), lambda: _glow(r, tuple(color[:3])))
    over(img, sprite, cx - r, cy - r)


def _cloud(w, seed):
    """A soft cumulus: overlapping puffs on a flat base, with room to spare on every side."""
    h = int(w * 0.62)
    sw, sh = w // 2, h // 2
    m = Image.new("L", (sw, sh), 0)
    d = ImageDraw.Draw(m)
    rnd = random.Random(seed)
    base = sh * 0.68
    for _ in range(8):
        rr = rnd.uniform(0.09, 0.15) * sw
        x = rnd.uniform(0.28, 0.72) * sw
        y = base - rnd.uniform(0.15, 0.95) * rr
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=255)
    d.rounded_rectangle((0.22 * sw, base - 0.1 * sw, 0.78 * sw, base + 0.02 * sw), radius=int(0.05 * sw), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(4)).resize((w, h), Image.BICUBIC)
    shade = np.linspace(255, 200, h)[:, None].repeat(w, 1)
    rgb = np.dstack([shade, shade, shade * 1.02]).clip(0, 255).astype(np.uint8)
    out = Image.fromarray(rgb, "RGB").convert("RGBA")
    out.putalpha(m.point(lambda v: int(v * 0.95)))
    return out


def cloud(d, cx, cy, w, seed, tint=None):
    img = getattr(d, "_image", None)
    w = int(round(w / 20) * 20)
    sprite = _shapes.get_or(("cloud", w, seed % 6), lambda: _cloud(w, seed % 6))
    over(img, sprite, cx - w / 2, cy - sprite.height / 2)
