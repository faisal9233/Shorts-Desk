# The fixed animal cast, drawn from the owner's own pictures (transparent cut-outs in cast/).
# Each picture is a puppet: the jaw / beak is warped open and shut for lip sync, eyes blink
# and the head nods, all inside the photo itself (no cut seams).
import math, os
import numpy as np, cv2
from PIL import Image
from . import rig as B

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
# kind: (file, height in scale-1 units, faces_right_in_picture)
CAST = {
    "cow": ("cow", 520, True), "goat": ("goat", 560, True), "sheep": ("sheep", 470, True), "camel": ("camel", 760, True),
    "horse": ("horse", 640, True), "cat": ("cat", 400, True), "rabbit": ("rabbit", 440, True), "duck": ("duck", 380, True),
    "chicken": ("chicken", 430, True), "goose": ("goose", 470, False), "parrot": ("parrot", 420, True), "bird": ("bird", 300, True),
}
NAMES = {"cow": "MooMoo", "goat": "Gigi", "sheep": "Fluffy", "camel": "Sandy", "horse": "Star", "cat": "Kitty", "rabbit": "Bunny",
         "duck": "Dolly", "chicken": "Cherry", "goose": "Gassy", "parrot": "Polly", "bird": "Chirpy"}
# picture coordinates: mouth (centre x, upper-lip y, half width, how far the jaw closes), eyes (cx, cy, rx, ry), head (cx, cy, r)
RIG = {
    "cow":     dict(mouth=(958, 312, 85, 70), eyes=[(810, 205, 48, 46), (981, 160, 36, 37)], head=(900, 200, 260)),
    "goat":    dict(mouth=(690, 305, 55, 45), eyes=[(598, 212, 43, 52), (754, 212, 23, 48)], head=(660, 230, 220)),
    "sheep":   dict(mouth=(700, 338, 65, 45), eyes=[(581, 257, 45, 42), (753, 214, 30, 41)], head=(680, 260, 230)),
    "camel":   dict(mouth=(990, 188, 50, 38), eyes=[(815, 122, 34, 34)], head=(900, 150, 200)),
    "horse":   dict(mouth=(840, 340, 45, 38), eyes=[(725, 207, 34, 34), (857, 193, 17, 32)], head=(760, 250, 220)),
    "cat":     dict(mouth=(678, 354, 60, 45), eyes=[(555, 285, 65, 51), (760, 243, 44, 47)], head=(640, 280, 280)),
    "rabbit":  dict(mouth=(630, 612, 75, 55), eyes=[(504, 528, 60, 50), (695, 473, 37, 52)], head=(580, 520, 230)),
    "duck":    dict(mouth=(516, 248, 100, 60), eyes=[(375, 208, 53, 50), (555, 143, 31, 42)], head=(450, 220, 230)),
    "chicken": dict(mouth=(638, 256, 60, 30), eyes=[(522, 222, 46, 43), (678, 199, 23, 37)], head=(600, 220, 200)),
    "goose":   dict(mouth=(356, 200, 90, 45), eyes=[(443, 103, 38, 35)], head=(380, 130, 170)),
    "parrot":  dict(mouth=(776, 226, 75, 42), eyes=[(705, 150, 45, 44)], head=(730, 200, 220)),
    "bird":    dict(mouth=(667, 306, 55, 35), eyes=[(532, 249, 48, 48), (730, 228, 32, 48)], head=(620, 250, 230)),
}
_raw, _blk, _var, _src = {}, {}, {}, {}
def _load(kind):
    if kind not in _raw:
        _raw[kind] = np.array(Image.open(os.path.join(HERE, "cast", CAST[kind][0] + ".webp")).convert("RGBA"))
    return _raw[kind]

def _blinked(kind):
    """the picture with both eyes shut: a closed lid in the colour of the fur/feathers just above each eye"""
    if kind in _blk: return _blk[kind]
    a = _load(kind).copy(); rgb = a[..., :3].astype(np.float32); al = a[..., 3]
    H, W = al.shape; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    out = rgb.copy()
    lum = rgb.mean(2)
    dark = (lum < 90).astype(np.uint8)
    thin = (dark > 0) & (cv2.morphologyEx(dark, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))) == 0)
    rng = np.random.default_rng(7)
    for cx, cy, rx, ry in RIG[kind]["eyes"]:
        # the lid: smooth colour carried in from the skin all round the eye (thin lashes / brows / background ignored)
        ex, ey = rx * 1.25 + 4, ry * 1.25 + 4
        d = np.sqrt(((xx - cx) / ex) ** 2 + ((yy - cy) / ey) ** 2)
        w = ((d > 1.06) & (d < 1.9) & (al > 220) & ~thin).astype(np.float32)
        sig = max(4.0, min(ex, ey) * 0.45)
        num = cv2.GaussianBlur(rgb * w[..., None], (0, 0), sig); den = cv2.GaussianBlur(w, (0, 0), sig)[..., None]
        for _ in range(3):        # spread inward until the whole eye is covered
            fill = num / np.maximum(den, 1e-4)
            sig *= 1.6; num = cv2.GaussianBlur(rgb * w[..., None], (0, 0), sig); den = cv2.GaussianBlur(w, (0, 0), sig)[..., None]
            fill2 = num / np.maximum(den, 1e-4)
            fill = np.where(den > 0.02, fill2, fill)
        fill = cv2.GaussianBlur(fill, (0, 0), max(2.0, ey * 0.12))
        grain = cv2.GaussianBlur(rng.normal(0, 4, al.shape).astype(np.float32), (0, 0), 0.8)[..., None]
        v = np.clip((yy - (cy - ey)) / (2 * ey), 0, 1)[..., None]
        lid = fill * (1.03 - 0.12 * v ** 2) + grain
        m = np.clip((1.02 - d) / 0.12, 0, 1)[..., None]
        out = out * (1 - m) + lid * m
    out = np.clip(out, 0, 255).astype(np.uint8)
    for cx, cy, rx, ry in RIG[kind]["eyes"]:
        th = max(3, int(min(rx, ry) * 0.16)); ly = int(cy + ry * 0.05)
        cv2.ellipse(out, (cx, ly - int(ry * 0.45)), (int(rx * 0.95), int(ry * 0.45)), 0, 20, 160, (52, 34, 34), th, cv2.LINE_AA)
        for k in (-0.55, 0.0, 0.55):     # three little lashes
            x0 = int(cx + k * rx * 0.85); y0 = int(ly - ry * 0.45 + ry * 0.45 * math.sqrt(max(0, 1 - (k * 0.85) ** 2)))
            cv2.line(out, (x0, y0), (int(x0 + k * rx * 0.25), int(y0 + ry * 0.2)), (52, 34, 34), max(2, th - 1), cv2.LINE_AA)
    b = a.copy(); b[..., :3] = out; _blk[kind] = b; return b

def variant(kind, open_q, blink, nod_q):
    """picture with jaw opened by open_q (0 = shut .. 4 = as drawn), eyes shut if blink, head nodded by nod_q (-2..2)"""
    k = (kind, open_q, blink, nod_q)
    if k in _var: return _var[k]
    src = _blinked(kind) if blink else _load(kind)
    H, W = src.shape[:2]; r = RIG[kind]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # head nod: the head region shifts a little, fading smoothly into the neck
    hx, hy, hr = r["head"]; nod = nod_q * 0.022 * hr
    dh = np.sqrt((xx - hx) ** 2 + (yy - hy) ** 2) / hr
    wh = np.clip(1.25 - dh, 0, 1); wh = wh * wh * (3 - 2 * wh)
    sy = yy - nod * wh; sx = xx - nod * 0.35 * wh
    # jaw: rows under the upper lip sample from lower down, so the mouth closes; fades out below and to the sides
    cx, lip, rx, A = r["mouth"]; close = A * (1 - open_q / 4.0)
    # smooth squash (no seam): rows just under the lip sample from lower down, so the lower lip rises
    def sstep(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
    if close > 0.5:
        y0, y1, y2 = lip - 0.7 * close, lip + 1.2 * close, lip + 3.2 * A
        bump = np.where(sy < y1, sstep((sy - y0) / (y1 - y0)), 1 - sstep((sy - y1) / (y2 - y1)))
        u = np.abs(sx - cx) / (rx * 1.45)
        gx = 1 - sstep((u - 0.55) / 0.45)
        sy = sy + close * bump * gx
    out = cv2.remap(src, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    if len(_var) > 900: _var.clear()
    _var[k] = out; return out

ASIZE = {}
for _k, (_f, _h, _r) in CAST.items():
    _im = Image.open(os.path.join(HERE, "cast", _f + ".webp")); ASIZE[_k] = (int(_im.width * _h / _im.height), _h)

def _img(kind, flip, open_q, blink, nod_q):
    k = (kind, flip, open_q, blink, nod_q)
    if k not in _src:
        f, h, _ = CAST[kind]
        im = Image.fromarray(variant(kind, open_q, blink, nod_q), "RGBA")
        s = h * B.SS / im.height
        im = im.resize((max(2, int(im.width * s)), int(h * B.SS)), Image.LANCZOS)
        if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        if len(_src) > 1500: _src.clear()
        _src[k] = im
    return _src[k]

def draw_cut(cv, kind, x, feet, scale, st, face="left"):
    """x = centre, feet = bottom. face = which way the character should look on screen."""
    t = st["t"]; s = scale; talk = st.get("talk", 0); hop = st.get("hop", 0)
    flip = CAST[kind][2] == (face == "left")
    mo = st.get("mouth", 0) if talk else 0
    open_q = int(round(min(1.0, 0.18 + mo * 1.1) * 4)) if talk else 1      # silent: lips nearly together
    blink = bool(st.get("blink", False))
    nod_q = int(round(2 * math.sin(t * 6.5))) if talk else int(round(1.0 * math.sin(t * 1.3 + x * 0.01)))
    im = _img(kind, flip, open_q, blink, nod_q); w, h = ASIZE[kind]
    ang = 1.0 * math.sin(t * 1.7 + x * 0.01) + talk * 1.5 * math.sin(t * 5.1)
    bob = 3 * math.sin(t * 2.3 + x * 0.013)
    key = ("cut", kind, flip, open_q, blink, nod_q)
    B.place(cv, B.rotated(key, im, (w / 2, h), s, ang), x, feet - hop + bob * s)
