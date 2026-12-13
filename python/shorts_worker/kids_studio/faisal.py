# Faisal built from the owner's reference picture (front view): cut out, split into a puppet rig
# (head / torso / arms / legs), lip sync + blinks painted on the face, outfit recoloured per location.
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from . import rig as B
from . import rig as C3

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
OX, OY = 40, 60                     # padding added around the 520x887 front view
U = 1.04                            # native px -> scale-1 units
FAISAL_H = 870

def _load():
    src = np.array(Image.open(os.path.join(HERE, "faisal_ref.png")).convert("RGB"))[:, :520]
    m = np.array(Image.open(os.path.join(HERE, "faisal_mask.png"))) > 0
    a = cv2.erode(m.astype(np.uint8) * 255, np.ones((3, 3), np.uint8))
    a = cv2.GaussianBlur(a, (0, 0), 0.9)
    gar = np.load(os.path.join(HERE, "faisal_garment.npz"))["gar"]; gar[:316] = False
    _h = cv2.cvtColor(src, cv2.COLOR_RGB2HSV).astype(int)
    gar[316:360] |= (m[316:360] & (_h[316:360, :, 0] >= 35) & (_h[316:360, :, 0] <= 105) & (_h[316:360, :, 1] > 8))
    H, W = src.shape[:2]
    rgb = np.zeros((H + OY + 20, W + 2 * OX, 3), np.uint8); al = np.zeros(rgb.shape[:2], np.uint8); g = np.zeros(rgb.shape[:2], bool)
    rgb[OY:OY + H, OX:OX + W] = src; al[OY:OY + H, OX:OX + W] = a; g[OY:OY + H, OX:OX + W] = gar
    return rgb, al, g
RGB0, ALPHA0, GAR = _load()
def P(x, y): return (x + OX, y + OY)          # reference-image coords -> padded canvas

# ---------------------------------------------------------------- outfits
OUTFITS = {
    "pj":     dict(),                                                                   # bedroom: the green star pyjamas
    "orange": dict(top=(255, 132, 30), star=(255, 228, 90), pants=(44, 66, 132), feet="sneaker", shoe=(235, 60, 70)),
    "garden": dict(top=(250, 196, 40), star=(255, 255, 255), pants=(70, 112, 180), feet="boot", shoe=(60, 165, 85)),
    "sun":    dict(top=(235, 66, 74), star=(255, 236, 140), pants=(245, 236, 218), feet="sneaker", shoe=(60, 120, 220)),
    "meadow": dict(top=(140, 96, 215), star=(255, 220, 90), pants=(42, 50, 78), feet="sneaker", shoe=(255, 150, 40)),
    "pond":   dict(top=(255, 212, 36), star=None, pants=(48, 108, 200), feet="boot", shoe=(225, 45, 60)),
    "desert": dict(top=(250, 246, 236), star=None, pants=(214, 182, 136), feet="sandal", shoe=(150, 96, 55), hat="straw"),
}
SCENE_OUTFIT = {"bed": "pj", "orchard": "orange", "carrot": "garden", "sun": "sun", "meadow": "meadow", "pond": "pond", "desert": "desert", "hill": "orange"}

def _recolor(o):
    rgb = RGB0.astype(np.float32).copy()
    if not o: return rgb
    hsv = cv2.cvtColor(RGB0, cv2.COLOR_RGB2HSV).astype(int)
    lum = rgb @ np.array([0.3, 0.59, 0.11])
    star = GAR & (hsv[..., 0] >= 18) & (hsv[..., 0] < 52) & (hsv[..., 1] > 50)
    star_s = cv2.GaussianBlur(star.astype(np.float32), (0, 0), 0.8)
    base = GAR & ~star
    lum_ns = cv2.inpaint(np.clip(lum, 0, 255).astype(np.uint8), cv2.dilate(star.astype(np.uint8) * 255, np.ones((5, 5), np.uint8)), 6, cv2.INPAINT_TELEA).astype(np.float32)
    lum_ns = np.where(GAR, cv2.GaussianBlur(lum_ns, (0, 0), 1.2), lum)
    ref = np.median(lum[base]); sref = np.median(lum[star]) if star.any() else ref
    pants_y = P(0, 556)[1]
    yy = np.arange(rgb.shape[0])[:, None] * np.ones(rgb.shape[1])[None]
    gsoft = cv2.GaussianBlur(GAR.astype(np.float32), (0, 0), 0.7)
    for part, sel in (("top", yy < pants_y), ("pants", yy >= pants_y)):
        col = np.array(o[part], np.float32)
        sc = o.get("star") if part == "top" else None
        k = (lum if sc is not None else lum_ns) / ref
        # keep the soft fabric shading; lift light colours a little less so white does not clip flat
        shade_ = np.where(k > 1, 1 + (k - 1) * (0.6 if col.mean() > 200 else 1.0), k ** 1.1)
        new = col[None, None] * shade_[..., None]
        if sc is not None:
            snew = np.array(sc, np.float32)[None, None] * np.clip(lum / sref, 0, 1.3)[..., None]
            new = new * (1 - star_s[..., None]) + snew * star_s[..., None]
        w = (gsoft * sel)[..., None]
        rgb = rgb * (1 - w) + np.clip(new, 0, 255) * w
    return rgb

def _shape_layer(size, fn, puff, **kw):
    l = Image.new("RGBA", size, (0, 0, 0, 0)); fn(ImageDraw.Draw(l)); return C3.shade_layer(l, puff / C3.SS, **kw)

def _feet(im, o):
    kind = o.get("feet"); col = o.get("shoe")
    if not kind: return
    arr = np.array(im).astype(np.float32); a = arr[..., 3]
    Hh, Ww = a.shape; yy = np.arange(Hh)[:, None] * np.ones(Ww)[None]
    top = P(0, 782)[1]
    foot = ((a > 60) & ~GAR & (yy >= P(0, 776)[1])).astype(np.uint8)
    foot = cv2.morphologyEx(foot, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    shoe = cv2.dilate(foot, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    shoe = (shoe > 0) & (yy >= top)
    sm = cv2.GaussianBlur(shoe.astype(np.float32), (0, 0), 1.6)
    sm = np.clip((sm - 0.25) * 2.2, 0, 1) * (~GAR)
    if kind == "sandal":
        d = ImageDraw.Draw(im)
        for x0, x1 in ((124, 226), (310, 412)):
            d.rounded_rectangle((*P(x0 - 4, 848), *P(x1 + 4, 862)), 7, fill=col)
            im.alpha_composite(_shape_layer(im.size, lambda d, x0=x0, x1=x1: d.rounded_rectangle((*P(x0 + 6, 812), *P(x1 - 6, 832)), 10, fill=col), 8, gloss=0.25))
        return
    # soft 3D form from a dome over the shoe silhouette, plus the foot's own broad shading
    lay = Image.fromarray(np.dstack([np.zeros(a.shape + (3,), np.uint8) + np.array(col, np.uint8), (sm * 255).astype(np.uint8)]), "RGBA")
    lit = np.array(C3.shade_layer(lay, 9, gloss=0.45 if kind == "boot" else 0.3, spow=16, rim=0.3, edge=0.25)).astype(np.float32)
    # sole: bottom band of each column
    maxy = np.where(shoe.any(0), Hh - 1 - np.argmax(shoe[::-1], axis=0), -1)
    sole = (yy > maxy[None] - (13 if kind == "sneaker" else 9)) & shoe
    sole_s = cv2.GaussianBlur(sole.astype(np.float32), (0, 0), 0.8)
    solec = np.array((248, 248, 245) if kind == "sneaker" else C3.shade(col, 0.5), np.float32)
    rgb = lit[..., :3] * (1 - sole_s[..., None]) + solec * (0.88 + 0.12 * (lit[..., :3].mean(2, keepdims=True) / 255)) * sole_s[..., None]
    w = sm[..., None]
    arr[..., :3] = arr[..., :3] * (1 - w) + rgb * w
    arr[..., 3] = np.maximum(a, sm * 255)
    im.paste(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA"))
    d = ImageDraw.Draw(im)
    if kind == "sneaker":
        for cx in (176, 360):     # laces + toe cap line
            d.rounded_rectangle((*P(cx - 17, 788), *P(cx + 17, 824)), 9, fill=C3.shade(col, 0.82))
            for k in range(3):
                yk = 794 + k * 10
                d.line((*P(cx - 13, yk), *P(cx + 13, yk + 6)), fill=(255, 255, 255), width=4); d.line((*P(cx + 13, yk), *P(cx - 13, yk + 6)), fill=(255, 255, 255), width=4)
            d.arc((*P(cx - 46, 826), *P(cx + 46, 870)), 200, 340, fill=C3.tint(col, 0.35), width=3)

def _hat(im, o):
    h = o.get("hat")
    if h == "straw":
        straw = (236, 200, 118)
        im.alpha_composite(_shape_layer(im.size, lambda d: d.ellipse((*P(78, 84), *P(456, 150)), fill=straw), 24, gloss=0.2))
        im.alpha_composite(_shape_layer(im.size, lambda d: d.chord((*P(150, -20), *P(386, 250)), 180, 360, fill=straw), 55, gloss=0.25))
        im.alpha_composite(_shape_layer(im.size, lambda d: d.rounded_rectangle((*P(152, 90), *P(384, 116)), 12, fill=(220, 70, 80)), 8, gloss=0.3))
        d = ImageDraw.Draw(im)
        for k in range(5): d.arc((*P(96 + k * 10, 90 + k * 4), *P(438 - k * 10, 146 - k * 3)), 20, 160, fill=C3.shade(straw, 0.85), width=2)
    elif h == "cap":
        col = (60, 120, 220)
        im.alpha_composite(_shape_layer(im.size, lambda d: d.chord((*P(112, 6), *P(418, 262)), 180, 360, fill=col), 55, gloss=0.3))
        im.alpha_composite(_shape_layer(im.size, lambda d: d.chord((*P(150, 92), *P(390, 160)), 0, 180, fill=C3.shade(col, 0.82)), 12, gloss=0.35))
        im.alpha_composite(_shape_layer(im.size, lambda d: d.ellipse((*P(252, -2), *P(278, 22)), fill=col), 8, gloss=0.3))
        d = ImageDraw.Draw(im); d.arc((*P(140, 20), *P(390, 240)), 250, 290, fill=C3.shade(col, 0.7), width=3)

# ---------------------------------------------------------------- face edits
def _inpaint(rgb, mask, r=7):
    out = cv2.inpaint(rgb, mask, r, cv2.INPAINT_TELEA)
    sm = cv2.GaussianBlur(out, (0, 0), 3)
    w = cv2.GaussianBlur(mask.astype(np.float32) / 255, (0, 0), 2)[..., None]
    return (out * (1 - w * 0.6) + sm * w * 0.6).astype(np.uint8)

MOUTH_BOX = (230, 266, 314, 312)
EYES = [(216, 217, 33, 27), (326, 216, 30, 26)]
def _face_assets():
    rgb = RGB0.copy()
    mm = np.zeros(rgb.shape[:2], np.uint8); cv2.ellipse(mm, P(272, 289), (46, 24), 0, 0, 360, 255, -1)
    nomouth = _inpaint(rgb, mm, 9)
    em = np.zeros(rgb.shape[:2], np.uint8)
    for cx, cy, rx, ry in EYES: cv2.ellipse(em, P(cx, cy), (rx + 4, ry + 4), 0, 0, 360, 255, -1)
    noeyes = _inpaint(rgb, em, 9)
    x0, y0, x1, y1 = MOUTH_BOX
    crop = RGB0[P(0, y0)[1]:P(0, y1)[1], P(x0, 0)[0]:P(x1, 0)[0]]
    ca = np.zeros(crop.shape[:2], np.uint8); cv2.ellipse(ca, (crop.shape[1] // 2, crop.shape[0] // 2 - 2), (crop.shape[1] // 2 - 1, crop.shape[0] // 2), 0, 0, 360, 255, -1)
    ca = cv2.GaussianBlur(ca, (0, 0), 1.6)
    mouth = Image.fromarray(np.dstack([crop, ca]), "RGBA")
    return nomouth, noeyes, em, mm, mouth
NOMOUTH, NOEYES, EYEMASK, MOUTHMASK, MOUTH = _face_assets()

_cache = {}
def _full(outfit):
    """recoloured full-body RGBA at native res, with shoes and hat"""
    if ("full", outfit) in _cache: return _cache[("full", outfit)]
    o = OUTFITS[outfit]; rgb = _recolor(o)
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), ALPHA0]), "RGBA")
    _feet(im, o)
    _cache[("full", outfit)] = im; return im

# split lines (reference coords)
NECK_Y = 343; HEM_Y = 548; CROTCH_X = 267
ARM_L = [(40, 330), (190, 330), (196, 372), (192, 420), (176, 500), (168, 530), (154, 552), (153, 640), (40, 640)]
ARM_R = [(500, 330), (345, 330), (340, 372), (342, 420), (350, 500), (358, 530), (383, 552), (384, 640), (500, 640)]
PIV = dict(head=(268, 338), torso=(267, 556), legL=(222, 570), legR=(312, 570), armL=(183, 378), armR=(350, 378))

def _poly_mask(size, pts, feather=1.2):
    m = Image.new("L", size, 0); ImageDraw.Draw(m).polygon([P(*p) for p in pts], fill=255)
    return m.filter(ImageFilter.GaussianBlur(feather))
def _rect_mask(size, y0, y1, x0=-100, x1=900, feather=1.5):
    m = Image.new("L", size, 0); ImageDraw.Draw(m).rectangle((P(x0, y0)[0], P(0, y0)[1], P(x1, 0)[0], P(0, y1)[1]), fill=255)
    return m.filter(ImageFilter.GaussianBlur(feather))
def _cut(im, mask):
    out = im.copy(); a = np.array(im.getchannel("A")).astype(np.float32) * (np.array(mask).astype(np.float32) / 255)
    out.putalpha(Image.fromarray(a.astype(np.uint8))); return out
def _up(im):
    return im.resize((int(im.width * 2 * U), int(im.height * 2 * U)), Image.LANCZOS)

def parts(outfit):
    if ("parts", outfit) in _cache: return _cache[("parts", outfit)]
    full = _full(outfit); sz = full.size; Pt = {}
    arml, armr = _poly_mask(sz, ARM_L), _poly_mask(sz, ARM_R)
    armh_poly = (np.maximum(np.array(arml), np.array(armr)) > 127).astype(np.uint8)
    # shoulder ball: a disk round each pivot goes with the arm, so the sleeve keeps its full width when raised
    def _disk(m, piv):
        d_ = ImageDraw.Draw(m); cx_, cy_ = P(*piv); r_ = 40; d_.ellipse((cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_), fill=255)
        return m.filter(ImageFilter.GaussianBlur(1.5))
    arml = Image.fromarray(np.maximum(np.array(arml), np.array(_disk(Image.new("L", sz, 0), PIV["armL"]))))
    armr = Image.fromarray(np.maximum(np.array(armr), np.array(_disk(Image.new("L", sz, 0), PIV["armR"]))))
    # torso: fill the strip under each arm cut so a raised arm leaves a body side, not a hole
    tor = _cut(full, _rect_mask(sz, NECK_Y - 12, HEM_Y + 14))
    t_np = np.array(tor); a = t_np[..., 3].astype(np.float32)
    armh = (np.maximum(np.array(arml), np.array(armr)) > 127).astype(np.uint8)
    core = ((a > 128) & (armh_poly == 0)).astype(np.uint8)
    ext = cv2.dilate(core, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) & (a > 128) & (armh > 0)
    # paint the strip under each arm with shirt made from the torso itself, so a moving arm reveals body, not sleeve bits
    known = core.astype(bool); rgb = t_np[..., :3].copy()
    filled = cv2.inpaint(rgb, ((~known) & (ext > 0) | (~known & (a <= 128))).astype(np.uint8) * 255, 7, cv2.INPAINT_TELEA)
    keep = np.clip(core.astype(np.float32) + cv2.GaussianBlur(ext.astype(np.float32), (0, 0), 1.0), 0, 1)
    keep = np.maximum(keep, (armh == 0).astype(np.float32))
    side = np.zeros(a.shape, np.uint8)
    for pts, sgn in ((ARM_L, 1), (ARM_R, -1)):
        poly = [P(*p) for p in pts[1:6]]
        for dx in range(0, 16):
            cv2.polylines(side, [np.array([(x + sgn * (-dx), y) for x, y in poly], np.int32)], False, 255, 2)
    side = cv2.bitwise_and(side, (a > 200).astype(np.uint8) * 255)
    side = cv2.GaussianBlur(side, (0, 0), 1.0)
    t_np[..., 3] = np.clip(a * keep, 0, 255).astype(np.uint8)
    Pt["torso"] = Image.fromarray(t_np, "RGBA")
    for nm, mk in (("armL", arml), ("armR", armr)):
        im_ = _cut(full, Image.fromarray(np.array(mk))); ar = np.array(im_)
        solid = cv2.morphologyEx((ar[..., 3] > 100).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
        solid = cv2.dilate(solid, np.ones((3, 3), np.uint8)).astype(np.float32)
        ar[..., 3] = (ar[..., 3] * cv2.GaussianBlur(solid, (0, 0), 0.8)).astype(np.uint8); Pt[nm] = Image.fromarray(ar)
    legs = _cut(full, _rect_mask(sz, HEM_Y - 30, 900))
    la = np.array(legs); la[..., 3] = (la[..., 3] * (1 - np.maximum(np.array(arml), np.array(armr)).astype(np.float32) / 255)).astype(np.uint8)
    legs = Image.fromarray(la)
    Pt["legL"] = _cut(legs, _rect_mask(sz, -100, 1000, -100, CROTCH_X + 4, 0.8))
    Pt["legR"] = _cut(legs, _rect_mask(sz, -100, 1000, CROTCH_X, 900, 0.8))
    out = {}
    for k, im in Pt.items():
        bb = im.getbbox(); im = im.crop(bb); px, py = P(*PIV[k]) if k in PIV else (0, 0)
        out[k] = (_up(im), ((px - bb[0]) * U, (py - bb[1]) * U))
    _cache[("parts", outfit)] = out; return out

def head(outfit, mshape, mo, blink, expr):
    mo = round(mo * 4) / 4
    k = ("head", outfit, mshape if mo >= 0.12 else "-", mo, blink, expr)
    if k in _cache: return _cache[k]
    o = OUTFITS[outfit]
    rgb = RGB0.copy()
    open_ = mo >= 0.12 or expr == "happy" and mo > 0
    rgb = NOMOUTH.copy()
    if blink: rgb = np.where(EYEMASK[..., None] > 0, NOEYES, rgb)
    im = Image.fromarray(np.dstack([rgb, ALPHA0]), "RGBA")
    im = _cut(im, _rect_mask(im.size, -100, NECK_Y + 10))
    d = ImageDraw.Draw(im)
    S = 4; hi = Image.new("RGBA", (im.width * S, im.height * S), (0, 0, 0, 0)); hd = ImageDraw.Draw(hi)
    def bx(x0, y0, x1, y1): return [P(x0, y0)[0] * S, P(x0, y0)[1] * S, P(x1, y1)[0] * S, P(x1, y1)[1] * S]
    lip = (120, 50, 52)
    if blink:
        for cx, cy, rx, ry in EYES:
            hd.arc(bx(cx - rx, cy - ry * 0.9, cx + rx, cy + ry * 0.55), 18, 162, fill=(58, 34, 30), width=5 * S)
    if mo < 0.12:
        if expr == "sad": hd.arc(bx(248, 290, 298, 318), 205, 335, fill=lip, width=5 * S)
    if expr == "sad":
        for cx, sgn in ((216, -1), (326, 1)):     # worried brow tilt drawn as a soft shadow line above the brow
            pass
    hi = hi.resize(im.size, Image.LANCZOS); im.alpha_composite(hi)
    if mo >= 0.12 or expr != "sad":
        sx, sy = 1.0, 0.5 + 0.6 * mo                 # silent = the picture's own soft smile, talking = it opens wider
        if mshape == "o" and mo >= 0.12: sx, sy = 0.72, 0.55 + 0.6 * mo
        elif mshape == "e" and mo >= 0.12: sx, sy = 1.06, 0.45 + 0.45 * mo
        mw, mh = MOUTH.size; m2 = MOUTH.resize((max(4, int(mw * sx)), max(4, int(mh * sy))), Image.LANCZOS)
        im.alpha_composite(m2, (int(P(272, 0)[0] - m2.width / 2), int(P(0, 270)[1] - 2)))
    _hat(im, o)
    bb = im.getbbox(); im = im.crop(bb); px, py = P(*PIV["head"])
    res = (_up(im), ((px - bb[0]) * U, (py - bb[1]) * U))
    if len(_cache) > 400: [_cache.pop(kk) for kk in [kk for kk in _cache if kk[0] == "head"]]
    _cache[k] = res; return res

def _local(name, outfit):
    return name

CUR = {"outfit": "orange"}
def draw_faisal(cv, x, feet, scale, st):
    outfit = st.get("outfit") or CUR["outfit"]
    Pp = parts(outfit); t = st["t"]; s = scale
    breathe = 1 + 0.01 * math.sin(t * 2.2)
    sway = st.get("lean", 0) + 1.2 * math.sin(t * 1.3)
    hop = st.get("hop", 0); walk = st.get("walk", 0); ph = t * 9
    bob = abs(math.sin(ph)) * 10 * walk
    def sp(name, ang):
        im, piv = Pp[name]; return B.rotated(("fp", outfit, name), B._Pre(B.scaled(("fp", outfit, name), im, s)), piv, s, ang)
    # hip point in screen coords (reference: hips at y=556, feet at 853)
    hy = feet - (853 - PIV["torso"][1]) * U * s - hop - bob
    def at(px, py): return x + (px - PIV["torso"][0]) * U * s, hy + (py - PIV["torso"][1]) * U * s
    legA = 14 * math.sin(ph) * walk
    B.place(cv, sp("legL", legA), *at(*PIV["legL"]))
    B.place(cv, sp("legR", -legA), *at(*PIV["legR"]))
    pose = st.get("pose", "idle"); talk = st.get("talk", 0)
    aL = -(6 + 8 * math.sin(ph)) * walk; aR = (6 - 8 * math.sin(ph)) * walk
    if pose == "wave": aR = 72 + 16 * math.sin(t * 10)
    elif pose == "cheer": aL, aR = -68 + 8 * math.sin(t * 9), 68 - 8 * math.sin(t * 9)
    elif pose == "sad": aL, aR = 4, -4
    elif pose == "paint": aR = 50 + 16 * math.sin(t * 7)
    elif pose == "point": aR = 62
    elif talk: aR = 22 * (0.5 + 0.5 * math.sin(t * 3.1)) * talk; aL = -12 * (0.5 + 0.5 * math.sin(t * 2.3 + 1)) * talk
    tor = sp("torso", 0)
    tx, ty = at(*PIV["torso"]); ty = hy - (1 - 1 / breathe) * 80 * s
    B.place(cv, tor, tx, ty)
    for nm, ang in (("armL", aL), ("armR", aR)):      # arms always in front, full width, turning on the shoulder ball
        B.place(cv, sp(nm, ang), *at(*PIV[nm]))
    tilt = st.get("tilt", 0) + sway * 0.8 + 3 * math.sin(t * 2.7) * talk
    if st.get("expr") == "sad": tilt += 6
    look = st.get("look", (0, 0)); tilt += -2.5 * look[0]
    him, hpiv = head(outfit, st.get("mshape", "a"), st.get("mouth", 0), st.get("blink", False), st.get("expr", ""))
    hk = ("fph", outfit, st.get("mshape", "a") if st.get("mouth", 0) >= 0.12 else "-", round(st.get("mouth", 0) * 4), st.get("blink", False), st.get("expr", ""), s)
    B.place(cv, B.rotated(hk, B._Pre(B.scaled(hk, him, s)), hpiv, s, tilt), *at(*PIV["head"]))
