"""Documentary pictures for places: a real map (Natural Earth outlines), line drawings of landmarks,
a timeline, and a counter for big numbers. Same rules as visuals.py: thin bright lines on the dark
backdrop, drawn on over time, with labels on leader lines.
"""
import json, math, os
from functools import lru_cache

from PIL import Image

from . import visuals as V
from .text import block_height, draw_block, font

W, H = V.W, V.H
DATA = os.path.join(os.path.dirname(__file__), "data", "world.json")


# ---------------------------------------------------------------- map
@lru_cache(maxsize=1)
def world():
    with open(DATA, encoding="utf-8") as fh:
        data = json.load(fh)
    for c in data["countries"].values():
        c["boxes"] = [(min(p[0] for p in r), min(p[1] for p in r), max(p[0] for p in r), max(p[1] for p in r)) for r in c["rings"]]
    for r in data["rivers"]:
        pts = r["pts"]
        r["box"] = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
    return data


def parse_point(text):
    lat, lon = (float(v) for v in text.split(","))
    return lat, lon


def parse_marker(text):
    """'Label@lat,lon'; a leading ~ marks a river or area name (no dot)."""
    label, _, where = text.rpartition("@")
    lat, lon = parse_point(where)
    river = label.startswith("~")
    return label.lstrip("~"), lat, lon, river


def draw_map(img, d, args, t, dur, seed):
    """args: 'lat,lon' of the place, its name, the ISO3 code of its country, then markers 'Name@lat,lon'."""
    lat0, lon0 = parse_point(args[0]) if args else (31.55, 74.34)
    name = args[1] if len(args) > 1 else ""
    iso = args[2] if len(args) > 2 else ""
    markers = [parse_marker(a) for a in args[3:] if "@" in a]
    zoom = V.ease((t - 0.4) / 4.0)
    span = 40 * (1 - zoom) + 12 * zoom                       # degrees of longitude across the screen
    cx, cy = 960, 470
    ppd = W / span
    cosl = math.cos(math.radians(lat0))
    proj = lambda lon, lat: (cx + (lon - lon0) * ppd * cosl, cy - (lat - lat0) * ppd)
    half_lon, half_lat = span / 2 / cosl + 1, span * H / W / 2 + 1
    view = (lon0 - half_lon, lat0 - half_lat, lon0 + half_lon, lat0 + half_lat)
    inside = lambda b: not (b[2] < view[0] or b[0] > view[2] or b[3] < view[1] or b[1] > view[3])

    # Graticule.
    step = 5 if span > 20 else 2
    k = V.appear(t, 0.0, 0.8)
    for lon in range(int(view[0] // step * step), int(view[2]) + step, step):
        x = proj(lon, lat0)[0]
        if 40 < x < W - 40:
            V.dashed(d, (x, V.TOP - 20), (x, V.BOTTOM + 20), V.LINE, 6, 10, 1, 0.5 * k)
            d.text((x + 6, V.BOTTOM + 8), f"{lon}°E", font=font(18, False, "bold"), fill=V.rgba(V.DIM, 0.8 * k), anchor="lm")
    for lat in range(int(view[1] // step * step), int(view[3]) + step, step):
        y = proj(lon0, lat)[1]
        if V.TOP < y < V.BOTTOM:
            V.dashed(d, (40, y), (W - 40, y), V.LINE, 6, 10, 1, 0.5 * k)
            d.text((48, y - 12), f"{lat}°N", font=font(18, False, "bold"), fill=V.rgba(V.DIM, 0.8 * k), anchor="lm")

    data = world()
    land = (20, 30, 44, int(220 * k))
    for code, c in data["countries"].items():
        for ring, box in zip(c["rings"], c["boxes"]):
            if not inside(box): continue
            pts = [proj(*p) for p in ring]
            d.polygon(pts, fill=land)
            d.line(pts, fill=V.rgba(V.LINE, k), width=2)
    for r in data["rivers"]:
        if inside(r["box"]):
            d.line([proj(*p) for p in r["pts"]], fill=V.rgba((70, 150, 220), 0.75 * k), width=2, joint="curve")
    home = data["countries"].get(iso)
    if home:
        draw = V.appear(t, 0.6, 2.6)
        for ring, box in zip(home["rings"], home["boxes"]):
            if not inside(box): continue
            pts = [proj(*p) for p in ring]
            d.polygon(pts, fill=V.ACC + (int(26 * draw),))
            V.partial(d, pts, draw, V.ACC, 3)
        label_at = V.appear(t, 2.6, 0.8)
        if label_at > 0:
            V.kicker(d, home["name"].upper(), 80, 200, V.ACC, label_at)

    # Other places.
    for i, (label, lat, lon, river) in enumerate(markers):
        a = V.appear(t, 2.0 + i * 0.5, 0.6)
        x, y = proj(lon, lat)
        if not (0 < x < W and V.TOP - 40 < y < V.BOTTOM + 40) or a <= 0: continue
        if river:
            draw_block(d, label, x, y - 20, 34, V.mix(V.BG, (110, 180, 240), a), 300, 1)
        else:
            V.dot(d, x, y, 6, V.TXT, a)
            draw_block(d, label, x, y + 10, 36, V.mix(V.BG, V.TXT, a), 360, 1)

    # The place itself.
    x, y = proj(lon0, lat0)
    a = V.appear(t, 3.4, 0.8)
    if a > 0:
        d.line([(40, y), (x - 24, y)], fill=V.rgba(V.DIM, 0.6 * a), width=1)
        d.line([(x, V.TOP - 20), (x, y - 24)], fill=V.rgba(V.DIM, 0.6 * a), width=1)
        pulse = (t * 0.6) % 1.0
        V.ring(d, x, y, 14 + 70 * pulse, V.WARM, 2, a * (1 - pulse))
        V.ring(d, x, y, 14, V.WARM, 3, a)
        V.dot(d, x, y, 6, (255, 240, 220), a)
        V.L.glow(d, x, y, 60, V.WARM)
        tx, ty = x + 220, y - 170
        V.line(d, [(x + 12, y - 12), (tx, ty)], V.DIM, 2, a)
        V.line(d, [(tx, ty), (tx + 300, ty)], V.DIM, 2, a)
        draw_block(d, name, tx + 150, ty - 74, 58, V.mix(V.BG, V.TXT, a), 300, 1)
        V.kicker(d, f"{abs(lat0):.2f}°{'N' if lat0 >= 0 else 'S'}   {abs(lon0):.2f}°{'E' if lon0 >= 0 else 'W'}", tx + 4, ty + 26, V.WARM, a)
    # Natural Earth is public domain: the credit lives in the description, not on the picture.


# ---------------------------------------------------------------- landmark line drawings
# Each builder returns strokes in its own units: x across, y up is negative, the ground at y = 0.
# A stroke is (points, colour name, width).

def smooth(points, n=8):
    """Catmull-Rom through the points, so a few control points make a soft curve."""
    if len(points) < 3: return points
    p = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for s in range(n):
            u = s / n
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in (0, 1)))
    out.append(points[-1])
    return out


def bez(a, c, b, n=14):
    return [((1 - u) ** 2 * a[0] + 2 * (1 - u) * u * c[0] + u * u * b[0], (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * c[1] + u * u * b[1]) for u in (i / n for i in range(n + 1))]


def arch(x0, x1, base, spring, top):
    """A pointed Mughal arch: straight sides up to the spring line, then two curves meeting at a point."""
    mid = (x0 + x1) / 2
    left = bez((x0, spring), (x0, top + (spring - top) * 0.3), (mid, top))
    right = bez((mid, top), (x1, top + (spring - top) * 0.3), (x1, spring))
    return [(x0, base)] + left + right[1:] + [(x1, base)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]


def dome(cx, base, w, h, onion=True):
    shape = [(0.5, 0), (0.6, -0.16), (0.62, -0.32), (0.55, -0.52), (0.38, -0.72), (0.18, -0.88), (0.04, -0.98), (0, -1)] if onion else \
            [(0.5, 0), (0.5, -0.1), (0.47, -0.4), (0.38, -0.65), (0.22, -0.86), (0.08, -0.97), (0, -1)]
    half = smooth([(cx - x * w, base + y * h) for x, y in shape], 6)
    other = [(2 * cx - x, y) for x, y in reversed(half)]
    tip = base - h
    return [half + other[1:], [(cx, tip), (cx, tip - h * 0.28)], [(cx - w * 0.06, tip - h * 0.12), (cx + w * 0.06, tip - h * 0.12)]]


def chhatri(cx, base, w, h):
    """A small domed kiosk on four pillars."""
    s = [[(cx - w / 2, base), (cx - w / 2, base - h * 0.45)], [(cx + w / 2, base), (cx + w / 2, base - h * 0.45)],
         [(cx - w * 0.62, base - h * 0.45), (cx + w * 0.62, base - h * 0.45)]]
    return s + dome(cx, base - h * 0.45, w * 0.9, h * 0.5)


def minaret(cx, base, w, h, balconies=3):
    top = base - h
    s = [[(cx - w / 2, base), (cx - w * 0.42, top)], [(cx + w / 2, base), (cx + w * 0.42, top)]]
    for i in range(1, balconies + 1):
        y = base - h * i / (balconies + 0.4)
        ww = w * (0.5 - 0.08 * i / balconies) + w * 0.28
        s.append(rect(cx - ww, y, cx + ww, y + h * 0.018))
    s += chhatri(cx, top, w * 0.85, h * 0.16)
    return s


def merlons(x0, x1, y, size):
    out, x = [], x0
    while x + size <= x1 + 0.01:
        out.append([(x, y), (x, y - size), (x + size * 0.6, y - size), (x + size * 0.6, y)])
        x += size
    return out


def tag_strokes(strokes, colour, width=1):
    return [(s, colour, width) for s in strokes]


def badshahi():
    S = []
    S += tag_strokes([[(-112, 0), (112, 0)]], "dim")
    S += tag_strokes([rect(-100, -16, -62, 0), rect(62, -16, 100, 0)] + merlons(-100, -63, -16, 4) + merlons(63, 100, -16, 4), "main")
    S += tag_strokes([rect(-60, -38, 60, 0), rect(-17, -58, 17, 0)], "main", 2)
    S += tag_strokes([arch(-11, 11, 0, -30, -50)], "accent", 2)
    for i in range(4):
        for side in (-1, 1):
            x0 = side * (21 + i * 9.5)
            S += tag_strokes([arch(min(x0, x0 + side * 7), max(x0, x0 + side * 7), 0, -18, -28)], "main")
    S += tag_strokes([rect(-15, -64, 15, -58), rect(-44, -44, -28, -38), rect(28, -44, 44, -38)], "main")
    S += tag_strokes(dome(0, -64, 30, 34) + dome(-36, -44, 19, 22) + dome(36, -44, 19, 22), "warm", 2)
    S += tag_strokes(chhatri(-17, -58, 5, 10) + chhatri(17, -58, 5, 10), "main")
    S += tag_strokes(minaret(-62, 0, 5, 64, 2) + minaret(62, 0, 5, 64, 2), "main")
    S += tag_strokes(minaret(-102, 0, 7, 108, 3) + minaret(102, 0, 7, 108, 3), "main", 2)
    return S


def wazirkhan():
    S = []
    S += tag_strokes([[(-100, 0), (100, 0)]], "dim")
    for side in (-1, 1):
        S += tag_strokes([rect(min(side * 24, side * 82), -32, max(side * 24, side * 82), 0)], "main")
        for i in range(5):
            x0 = side * (28 + i * 11)
            S += tag_strokes([arch(min(x0, x0 + side * 8), max(x0, x0 + side * 8), 0, -14, -24)], "main")
    S += tag_strokes([rect(-24, -74, 24, 0)], "main", 2)
    S += tag_strokes([arch(-14, 14, 0, -36, -60)], "accent", 2)
    for x0, x1 in ((-22, -16), (16, 22)):
        for j in range(9):
            y = -6 - j * 7.4
            S += tag_strokes([[((x0 + x1) / 2, y), (x1, y - 3.7), ((x0 + x1) / 2, y - 7.4), (x0, y - 3.7), ((x0 + x1) / 2, y)]], "accent")
    for j in range(5):
        x = -12 + j * 6
        S += tag_strokes([[(x, -66), (x + 3, -70), (x + 6, -66), (x + 3, -62), (x, -66)]], "accent")
    S += tag_strokes(chhatri(-24, -74, 8, 14) + chhatri(24, -74, 8, 14), "warm")
    S += tag_strokes(minaret(-88, 0, 7, 96, 2) + minaret(88, 0, 7, 96, 2), "main", 2)
    return S


def fort():
    S = []
    S += tag_strokes([[(-118, 0), (118, 0)]], "dim")
    S += tag_strokes([rect(-115, -44, -42, 0), rect(42, -44, 115, 0)] + merlons(-115, -43, -44, 5) + merlons(43, 115, -44, 5), "main")
    for side in (-1, 1):
        x0, x1 = sorted((side * 11, side * 42))
        body = [(x0, 0), (x0, -58)] + bez((x0, -58), ((x0 + x1) / 2, -64), (x1, -58)) + [(x1, 0)]
        S += tag_strokes([body], "main", 2)
        for y in (-14, -30, -46):
            S += tag_strokes([bez((x0, y), ((x0 + x1) / 2, y + 4), (x1, y))], "dim")
        S += tag_strokes(merlons(x0 + 1, x1 - 1, -61, 5), "main")
        S += tag_strokes(chhatri((x0 + x1) / 2, -64, 15, 22), "warm", 2)
    S += tag_strokes([rect(-11, -50, 11, 0), arch(-8, 8, 0, -24, -40)], "accent", 2)
    S += tag_strokes([[(0, 0), (0, -38)]], "dim")
    return S


def gate():
    S = []
    S += tag_strokes([[(-100, 0), (100, 0)]], "dim")
    S += tag_strokes([rect(-90, -26, -56, 0), rect(56, -26, 90, 0)] + merlons(-90, -57, -26, 4) + merlons(57, 90, -26, 4), "dim")
    S += tag_strokes([rect(-46, -58, 46, 0)] + merlons(-46, 45, -58, 5), "main", 2)
    S += tag_strokes([arch(-15, 15, 0, -30, -48)], "accent", 2)
    for x in (-36, -26, 21, 31):
        S += tag_strokes([arch(x, x + 6, -38, -44, -50)], "main")
    for side in (-1, 1):
        x0, x1 = sorted((side * 46, side * 56))
        S += tag_strokes([rect(x0, -66, x1, 0)], "main")
        S += tag_strokes(dome((x0 + x1) / 2, -66, 11, 12), "warm")
    return S


def tomb():
    S = []
    S += tag_strokes([[(-90, 0), (90, 0)]], "dim")
    S += tag_strokes([rect(-80, -6, 80, 0)], "dim")
    S += tag_strokes([[(-44, -6), (-44, -50), (44, -50), (44, -6)], [(-24, -6), (-24, -50)], [(24, -6), (24, -50)]], "main", 2)
    S += tag_strokes([arch(-15, 15, -6, -30, -44), arch(-38, -29, -6, -26, -36), arch(29, 38, -6, -26, -36)], "accent")
    S += tag_strokes([rect(-20, -58, 20, -50)], "main")
    S += tag_strokes(dome(0, -58, 44, 40, onion=False), "warm", 2)
    for side in (-1, 1):
        x0, x1 = sorted((side * 44, side * 54))
        S += tag_strokes([rect(x0, -66, x1, -6)], "main")
        S += tag_strokes(chhatri((x0 + x1) / 2, -66, 10, 16), "warm")
    return S


def minar():
    S = []
    S += tag_strokes([[(-100, 0), (100, 0)]], "dim")
    S += tag_strokes([rect(-90, -6, 90, 0), rect(-70, -13, 70, -6)], "main")
    for x0, h in ((-52, 34), (-34, 44), (-14, 52), (6, 52), (26, 44), (44, 34)):
        S += tag_strokes([[(x0, -13)] + bez((x0, -13), (x0 - 4, -13 - h * 0.8), (x0 + 4, -13 - h)) + bez((x0 + 4, -13 - h), (x0 + 12, -13 - h * 0.8), (x0 + 8, -13))], "accent")
    S += tag_strokes([[(-11, -40), (-4.5, -152)], [(11, -40), (4.5, -152)]], "main", 2)
    for y in (-60, -84, -108, -132):
        w = 11 - (abs(y) - 40) / 112 * 6.5
        S += tag_strokes([[(-w, y), (w, y)]], "dim")
    S += tag_strokes([rect(-8, -156, 8, -152)], "main")
    S += tag_strokes(dome(0, -156, 9, 10, onion=False), "warm", 2)
    return S


def shalimar():
    S = []
    # Three terraces seen from the low end, each a trapezoid with a front wall; the far one sits highest.
    terraces = [(-60, -50, -96, -84, 8), (-84, -72, -64, -50, 10), (-110, -96, -30, -10, 10)]
    for xl, xt, y_far, y_near, wall in terraces:
        S += tag_strokes([[(xl, y_near), (xt, y_far), (-xt, y_far), (-xl, y_near), (xl, y_near)]], "main", 2)
        S += tag_strokes([[(xl, y_near), (xl, y_near + wall), (-xl, y_near + wall), (-xl, y_near)]], "dim")
        S += tag_strokes([[(-3 * (y_near - y_far) / 40 - 2, y_near), (-2, y_far)], [(3 * (y_near - y_far) / 40 + 2, y_near), (2, y_far)]], "accent")
    S += tag_strokes(chhatri(0, -96, 12, 16) + chhatri(-58, -72, 9, 12) + chhatri(58, -72, 9, 12), "warm")
    S += tag_strokes([[(-112, 0), (112, 0)]], "dim")
    return S


BUILDERS = {"badshahi": badshahi, "wazirkhan": wazirkhan, "fort": fort, "gate": gate, "tomb": tomb, "minar": minar, "shalimar": shalimar}
COLOURS = {"main": V.TXT, "accent": V.ACC, "warm": V.WARM, "dim": V.DIM}


@lru_cache(maxsize=16)
def placed(kind):
    """The strokes of a landmark scaled into the picture, with their lengths for the draw-on."""
    strokes = BUILDERS.get(kind, badshahi)()
    xs = [p[0] for s, _, _ in strokes for p in s]; ys = [p[1] for s, _, _ in strokes for p in s]
    x0, x1, y0 = min(xs), max(xs), min(ys)
    scale = min(1180 / (x1 - x0), 590 / -y0)
    ground, cx = 790, 900
    out = []
    for pts, colour, width in strokes:
        sp = [(cx + x * scale, ground + y * scale) for x, y in pts]
        length = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(sp, sp[1:]))
        out.append((sp, colour, max(2, int(width * 2 * scale / 5)), length))
    box = (cx + x0 * scale, ground + y0 * scale, cx + x1 * scale, ground)
    return out, box


def draw_monument(img, d, args, t, dur, seed):
    """args: which landmark, its name, then a measure or dates shown on the drawing."""
    kind = args[0] if args else "badshahi"
    name = args[1] if len(args) > 1 else ""
    note = args[2] if len(args) > 2 else ""
    strokes, (bx0, by0, bx1, by1) = placed(kind)
    total = sum(s[3] for s in strokes) or 1
    budget = total * V.ease((t - 0.2) / 3.6)
    for pts, colour, width, length in strokes:
        if budget <= 0: break
        V.partial(d, pts, min(1.0, budget / length) if length else 1, COLOURS[colour], width)
        budget -= length
    if kind == "shalimar": _fountains(d, t, strokes)
    # A slow scan line once the drawing is done.
    s = (t - 4.0) / 2.2
    if 0 < s < 1:
        x = bx0 - 40 + (bx1 - bx0 + 80) * s
        V.line(d, [(x, by0 - 30), (x, by1 + 10)], V.ACC, 2, 0.35 * math.sin(math.pi * s))
    a = V.appear(t, 2.2, 0.7)
    if name:
        px, py = (bx0 + bx1) / 2 + (bx1 - bx0) * 0.18, by0 + (by1 - by0) * 0.35
        V.tag(d, px, py, min(W - 420, bx1 + 60), by0 + 30, name, V.ACC, a, 50)
    if note:
        if note.strip().lower().endswith("m"):
            mx = bx1 + 70
            k = V.appear(t, 3.0, 0.8)
            V.line(d, [(mx, by1), (mx, by1 - (by1 - by0) * k)], V.TXT, 2, k)
            for y in (by1, by0):
                V.line(d, [(mx - 12, y), (mx + 12, y)], V.TXT, 2, k)
            d.text((mx + 24, (by0 + by1) / 2), note, font=font(34, False, "black"), fill=V.rgba(V.TXT, k), anchor="lm")
        else:
            V.kicker(d, note, 80, V.BOTTOM - 10, V.WARM, a)
    V.kicker(d, "LINE DRAWING  ·  NOT TO SCALE", W - 80, V.BOTTOM - 10, V.DIM, 0.8 * a, "rm")


def _fountains(d, t, strokes):
    """Little jets along the water channel of each terrace."""
    k = V.appear(t, 3.4, 1.0)
    if k <= 0: return
    channels = [s for s in strokes if s[1] == "accent"]
    for pts, _, _, _ in channels[::2]:
        (x0, y0), (x1, y1) = pts[0], pts[-1]
        for i in range(1, 7):
            f = i / 7
            x, y = x0 + (x1 - x0) * f + 10, y0 + (y1 - y0) * f
            h = (10 + 6 * math.sin(t * 6 + i)) * (1.2 - f * 0.5)
            V.line(d, [(x, y), (x, y - h)], (170, 220, 255), 2, k)
            V.dot(d, x, y - h, 2.5, (220, 240, 255), k)


# ---------------------------------------------------------------- timeline
def draw_timeline(img, d, args, t, dur, seed):
    """args: 'year|label' entries in order."""
    items = []
    for a in args:
        year, _, label = a.partition("|")
        try: items.append((int(year.strip()), label.strip()))
        except ValueError: pass
    if not items: return
    lo, hi = items[0][0], items[-1][0]
    pad = max(4, (hi - lo) * 0.08)
    x0, x1, y = 180, 1740, 500
    pos = lambda yr: x0 + (yr - lo + pad) / (hi - lo + 2 * pad) * (x1 - x0)
    V.partial(d, [(x0, y), (x1, y)], V.appear(t, 0.1, 1.0), V.DIM, 2)
    step = 10 if hi - lo <= 120 else 50
    k = V.appear(t, 0.6, 0.6)
    for yr in range((int(lo - pad) // step + 1) * step, int(hi + pad) + 1, step):
        x = pos(yr)
        V.line(d, [(x, y - 8), (x, y + 8)], V.LINE, 2, k)
    gap = dur * 0.8 / len(items)
    current = min(len(items) - 1, int(max(0, t - 0.6) / gap))
    for i, (yr, label) in enumerate(items):
        a = V.appear(t, 0.6 + i * gap, 0.5)
        if a <= 0: continue
        x = pos(yr)
        up = i % 2 == 0
        on = i == current
        col = V.WARM if on else V.TXT
        V.line(d, [(x, y), (x, y - 90 if up else y + 90)], V.DIM, 2, a)
        V.ring(d, x, y, 9, col, 3, a)
        d.text((x, y - 120 if up else y + 120), str(yr), font=font(46, False, "black"), fill=V.rgba(col, a), anchor="mm")
        if label:
            ly = y - 230 if up else y + 160
            draw_block(d, label, x, ly, 40, V.mix(V.BG, V.TXT if on else V.DIM, a), 380, 2)
    # The marker glides from one date to the next.
    a = min(current, len(items) - 1)
    f = V.ease((t - 0.6 - a * gap) / 0.8)
    xa = pos(items[max(0, a - 1)][0]) if a else pos(items[0][0])
    xm = xa + (pos(items[a][0]) - xa) * f
    V.L.glow(d, xm, y, 50, V.WARM)
    V.dot(d, xm, y, 7, (255, 240, 220))
    V.kicker(d, "TIMELINE", 80, 200, V.DIM, V.appear(t, 0.3, 0.6))


# ---------------------------------------------------------------- counter
def draw_counter(img, d, args, t, dur, seed):
    """args: the number, what it counts, and a small note (where the number comes from)."""
    try: value = int(str(args[0]).replace(",", ""))
    except (ValueError, IndexError): value = 0
    label = args[1] if len(args) > 1 else ""
    note = args[2] if len(args) > 2 else ""
    k = 1 - (1 - min(1.0, max(0.0, (t - 0.4) / 3.2))) ** 3
    shown = f"{int(round(value * k)):,}"
    full = f"{value:,}"
    size = 170
    width = V.text_width(d, full, size, "black")
    x = W / 2 - width / 2
    d.text((x, 430), shown, font=font(size, False, "black"), fill=V.rgba(V.TXT), anchor="lm")
    V.line(d, [(x, 540), (x + width * k, 540)], V.ACC, 4)
    V.L.glow(d, x + width * k, 540, 40, V.ACC)
    a = V.appear(t, 0.8, 0.6)
    if note: V.kicker(d, note, W / 2, 300, V.ACC, a, "mm")
    if label: draw_block(d, label, W / 2, 580, 60, V.mix(V.BG, V.TXT, a), 1400, 1)


DRAWERS = {"map": draw_map, "monument": draw_monument, "timeline": draw_timeline, "counter": draw_counter}


# ---------------------------------------------------------------- real photographs
_photo_cache = {}


def _photo(path):
    """A photo graded for the documentary look, a little larger than the screen so it can drift."""
    if path in _photo_cache: return _photo_cache[path]
    import numpy as np
    from PIL import ImageEnhance, ImageOps
    from PIL import ImageFilter
    src = Image.open(path).convert("RGB")
    if src.width / src.height >= 1.3:
        img = ImageOps.fit(src, (2112, 1188), Image.LANCZOS)
    else:
        # A tall photo: shown whole over a blurred, darkened copy of itself, as documentaries do.
        img = ImageOps.fit(src, (2112, 1188), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
        img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), 0.45)
        fg = ImageOps.contain(src, (2112, 1120), Image.LANCZOS)
        img.paste(fg, ((2112 - fg.width) // 2, (1188 - fg.height) // 2))
    if src.width < 1600:  # small source: soften the upscale and restore a little crispness
        img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=3))
    img = ImageEnhance.Color(img).enhance(0.85)
    img = ImageEnhance.Contrast(img).enhance(1.08)
    a = np.asarray(img).astype(np.float32) / 255
    lum = a.mean(axis=2, keepdims=True)
    a = a * 0.9 + (np.array([0.0, 0.02, 0.05]) * (1 - lum))          # cool shadows
    rows = np.linspace(0, 1, a.shape[0])[:, None, None]
    cols = np.linspace(0, 1, a.shape[1])[None, :, None]
    shade = 1 - 0.6 * np.clip((0.32 - rows) / 0.32, 0, 1) * np.clip((0.6 - cols) / 0.6, 0.35, 1) - 0.75 * np.clip((rows - 0.68) / 0.32, 0, 1) ** 1.3
    img = Image.fromarray((np.clip(a * shade, 0, 1) * 255).astype(np.uint8))
    if len(_photo_cache) > 3: _photo_cache.clear()
    _photo_cache[path] = img
    return img


def _drift(img, t, length, seed):
    k = V.ease(t / max(1.0, length)) if length else 0
    zoom = 1.0 + 0.06 * k
    w, h = 1920 / zoom, 1080 / zoom
    dx = (1 if seed % 2 else -1) * 70 * (k - 0.5)
    x0 = (2112 - w) / 2 + dx
    y0 = (1188 - h) / 2 + (seed % 3 - 1) * 20 * k
    return img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h))


def draw_photo(img, d, args, t, dur, seed):
    """args: the photos (resolved by the episode), a name, a note, and the drawing to use when offline."""
    shots = json.loads(args[0]) if args and args[0].startswith("[") else []
    name = args[1] if len(args) > 1 else ""
    note = args[2] if len(args) > 2 else ""
    if not shots:
        if len(args) > 3 and args[3] in BUILDERS:
            return draw_monument(img, d, [args[3], name, note], t, dur, seed)
        return
    n = len(shots)
    seg = dur / n
    i = min(n - 1, int(t // seg))
    local = t - i * seg
    frame = _drift(_photo(shots[i]["path"]), local, seg + 0.8, seed + i)
    if i > 0 and local < 0.8:
        before = _drift(_photo(shots[i - 1]["path"]), seg + local, seg + 0.8, seed + i - 1)
        frame = Image.blend(before, frame, V.ease(local / 0.8))
    img.paste(frame.convert("RGBA"), (0, 0))
    a = min(V.appear(t, 0.8, 0.7), 1 - V.appear(t, dur - 1.0, 0.6))
    if shots[i].get("label"):
        name = shots[i]["label"]
        a = min(a, V.appear(local, 0.6, 0.6), 1 - V.appear(local, seg - 0.7, 0.5))
    if name and a > 0:
        V.line(d, [(80, 150), (80 + 90 * a, 150)], V.ACC, 3)
        draw_block(d, name, 80, 160, 60, V.mix((0, 0, 0), V.TXT, a), 900, 1, align="left")
        if note: V.kicker(d, note, 84, 290, V.WARM, a)
    credit = shots[i].get("credit")
    if credit:
        d.text((W - 40, H - 26), credit, font=font(16, False, "bold"), fill=V.rgba(V.TXT, 0.55), anchor="rm")


DRAWERS["photo"] = draw_photo
