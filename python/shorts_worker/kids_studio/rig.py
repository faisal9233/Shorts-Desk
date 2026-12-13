"""Shared drawing helpers for the puppet rigs: scaling, rotating and placing RGBA parts, and soft 3D lighting."""
import math
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter

SS = 2
OUTL = (58, 44, 66)
LIGHT = np.array([-0.45, -0.7, 0.62]); LIGHT = LIGHT / np.linalg.norm(LIGHT)
HALF = LIGHT + np.array([0, 0, 1.0]); HALF = HALF / np.linalg.norm(HALF)


def shade(c, k): return tuple(max(0, min(255, int(v * k))) for v in c[:3])
def tint(c, k): return tuple(int(v + (255 - v) * k) for v in c[:3])


def _fin(im, scale):
    w, h = im.size
    return im.resize((max(2, int(w / SS * scale)), max(2, int(h / SS * scale))), Image.LANCZOS)


_rot_cache = {}
def scaled(key, im, scale):
    k = (key, scale)
    if k not in _rot_cache: _rot_cache[k] = _fin(im, scale)
    return _rot_cache[k]

def rotated(key, im, piv, scale, ang):
    """returns (image, pivot_in_image) rotated by ang degrees (CCW) about piv."""
    ang = round(ang / 1.5) * 1.5
    k = (key, scale, ang)
    if k in _rot_cache: return _rot_cache[k]
    base = scaled(key, im, scale); px, py = piv[0] * scale, piv[1] * scale
    if ang == 0: _rot_cache[k] = (base, (px, py)); return _rot_cache[k]
    w, h = base.size; R = int(math.hypot(max(px, w - px), max(py, h - py))) + 2
    pad = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0)); pad.paste(base, (int(R - px), int(R - py)))
    out = pad.rotate(ang, resample=Image.BICUBIC)
    bb = out.getbbox() or (0, 0, 1, 1)
    out = out.crop(bb); res = (out, (R - bb[0], R - bb[1]))
    if len(_rot_cache) > 6000: _rot_cache.clear()
    _rot_cache[k] = res; return res

def place(cv, img_piv, x, y):
    im, (px, py) = img_piv
    paste(cv, im, x - px, y - py)

def paste(dst, src, x, y):
    x, y = int(round(x)), int(round(y))
    sx0, sy0 = max(0, -x), max(0, -y); dx0, dy0 = max(0, x), max(0, y)
    w = min(src.width - sx0, dst.width - dx0); h = min(src.height - sy0, dst.height - dy0)
    if w <= 0 or h <= 0: return
    dst.alpha_composite(src.crop((sx0, sy0, sx0 + w, sy0 + h)), (dx0, dy0))

class _Pre:
    def __init__(self, im): self.im = im

# patch rotated/scaled to accept pre-scaled heads
_orig_scaled = scaled
def scaled(key, im, scale):
    if isinstance(im, _Pre): return im.im
    return _orig_scaled(key, im, scale)

def shade_layer(layer, puff=40, gloss=0.25, spow=28, rim=0.35, amb=0.58, cool=(95, 80, 150), warm=None, edge=0.35):
    """Light a flat-coloured RGBA layer as if it were a soft 3D object."""
    bb = layer.getbbox()
    if not bb: return layer
    x0, y0, x1, y1 = bb; pad = 4
    x0, y0 = max(0, x0 - pad), max(0, y0 - pad); x1, y1 = min(layer.width, x1 + pad), min(layer.height, y1 + pad)
    sub = np.array(layer.crop((x0, y0, x1, y1))).astype(np.float32)
    a = sub[..., 3] / 255.0
    d = distance_transform_edt(a > 0.5)
    R = puff * SS; dd = np.minimum(d, R); h = np.sqrt(np.maximum(0, dd * (2 * R - dd)))
    h = gaussian_filter(h, max(1.2, puff * 0.07) * SS)
    gy, gx = np.gradient(h)
    n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    diff = np.clip(n @ LIGHT, 0, 1)
    spec = np.clip(n @ HALF, 0, 1) ** spow * gloss
    rimv = (1 - n[..., 2]) ** 2.2 * rim
    col = sub[..., :3]
    lum = amb + (1 - amb) * diff * 1.18
    sh = (1 - diff)[..., None]
    lit = col * lum[..., None]
    lit = lit * (1 - 0.22 * sh) + np.array(cool) * 0.22 * sh * lum[..., None]
    if warm is not None: lit += np.array(warm) * (0.18 * sh * (lum[..., None]))
    lit += 255 * spec[..., None] + np.array([255, 248, 240]) * rimv[..., None] * 0.5
    # soft contact darkening near the silhouette edge (reads like ambient occlusion)
    e = np.clip(d / (2.5 * SS), 0, 1); lit *= (1 - edge * (1 - e))[..., None] ** 0.8 if edge else 1
    sub[..., :3] = np.clip(lit, 0, 255)
    out = layer.copy(); out.paste(Image.fromarray(sub.astype(np.uint8), "RGBA"), (x0, y0))
    return out
