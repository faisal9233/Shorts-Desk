"""The cinematic look: each line fills the screen with one picture that moves like footage.

A depth map (near = 1) turns a still into a 2.5D shot: near things slide more than far things as
the camera pushes, drifts or rises, so a photo reads as a moving camera. Letterbox bars, floating
dust and a slow grade finish it. Nothing is written on the picture but the label and the stamp
(AI shots are disclosed in the description); real photos carry their credit, which their licence asks for. Stamps (a year, a number) land on the spoken word.

args[0] is a JSON list with one shot: {path, depth?, credit, label?, stamp?, at?, ai?}."""
import json, math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageOps

from . import visuals as V
from .board import NAME_BAR, STAMP_BG, STAMP_INK, word_time
from .text import font

W, H = V.W, V.H
CW, CH = 2208, 1242            # the picture, 15% larger than the frame so the camera can travel
BAR = 104                      # letterbox bar height
MOVES = ("push", "drift_l", "drift_r", "rise", "pull")


def _cv2():
    import cv2
    cv2.setNumThreads(1)  # frames already render in parallel processes
    return cv2


@lru_cache(maxsize=4)
def _plate(path, depth_path):
    cv2 = _cv2()
    src = ImageOps.fit(Image.open(path).convert("RGB"), (CW, CH), Image.LANCZOS)
    img = np.asarray(src, np.float32)
    if depth_path:
        d = np.load(depth_path).astype(np.float32)
        d = cv2.resize(d, (CW, CH), interpolation=cv2.INTER_LINEAR)
        d = (d - d.min()) / (np.ptp(d) or 1)
        d = cv2.GaussianBlur(d, (0, 0), 6)
    else:
        d = np.tile(np.linspace(0.2, 0.8, CH, dtype=np.float32)[:, None], (1, CW))  # lower = nearer
    return img, d


@lru_cache(maxsize=1)
def _grid():
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    return xs - W / 2, ys - H / 2


def move_for(seed):
    return MOVES[(seed * 7 + 3) % len(MOVES)]


def camera(move, u):
    """Zoom, shift (in picture px) and parallax strength at progress u (0..1, eased)."""
    if move == "push":   return 1.0 + 0.10 * u, (0.0, 0.0), (0.0, 0.0, 0.10 * u)
    if move == "pull":   return 1.10 - 0.09 * u, (0.0, 0.0), (0.0, 0.0, -0.08 * u)
    if move == "drift_l": return 1.04, (70 - 140 * u, 0.0), (36 * (0.5 - u), 0.0, 0.03)
    if move == "drift_r": return 1.04, (-70 + 140 * u, 0.0), (-36 * (0.5 - u), 0.0, 0.03)
    return 1.05, (0.0, 50 - 100 * u), (0.0, 26 * (0.5 - u), 0.04)  # rise


def shot_frame(path, depth_path, t, dur, seed):
    """One frame of the moving still, as a W x H RGB array."""
    cv2 = _cv2()
    img, depth = _plate(path, depth_path)
    gx, gy = _grid()
    u = V.ease(min(1.0, max(0.0, t / max(1.0, dur + 0.8))))
    zoom, (sx, sy), (px, py, pz) = camera(move_for(seed), u)
    cx, cy = CW / 2 + sx, CH / 2 + sy
    bx, by = cx + gx / zoom, cy + gy / zoom
    dn = cv2.remap(depth, bx, by, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) - 0.5
    # Near things (dn > 0) move with the camera more, and grow more on a push.
    k = 1.0 / (1.0 + pz * dn)
    mx = cx + gx / zoom * k - px * dn
    my = cy + gy / zoom * k - py * dn
    out = cv2.remap(img, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out


CLIP_FPS = 8.0  # the clips are made at 8 frames a second; never played faster than that


@lru_cache(maxsize=3)
def _clip(folder):
    """The clip's frames as uint8 arrays (an upscaled copy in a sibling <parent>_hd folder is used when it exists)."""
    import os
    hd = os.path.join(os.path.dirname(folder.rstrip("/")) + "_hd", os.path.basename(folder.rstrip("/")))  # clips/L001 -> clips_hd/L001
    if hd != folder and os.path.isdir(hd) and len(os.listdir(hd)) >= len(os.listdir(folder)): folder = hd
    names = sorted(n for n in os.listdir(folder) if n.endswith((".png", ".jpg")))
    return [np.asarray(Image.open(os.path.join(folder, n)).convert("RGB")) for n in names]


FLOW_W = 480  # optical flow is measured on a small copy, then scaled up


@lru_cache(maxsize=3)
def _flows(folder):
    """Forward motion between neighbouring frames, so in-between frames are moved, not cross-faded (no ghosting blur)."""
    cv2 = _cv2()
    frames = _clip(folder)
    h, w = frames[0].shape[:2]
    sh = round(FLOW_W * h / w)
    grey = [cv2.cvtColor(cv2.resize(f, (FLOW_W, sh), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY) for f in frames]
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    return [dis.calc(grey[i], grey[i + 1], None) for i in range(len(frames) - 1)], w / FLOW_W


def _between(folder, i, k):
    """Frame i moved k of the way towards frame i + 1."""
    cv2 = _cv2()
    frames = _clip(folder)
    if k < 0.02 or i + 1 >= len(frames): return frames[i].astype(np.float32)
    if k > 0.98: return frames[i + 1].astype(np.float32)
    flows, scale = _flows(folder)
    h, w = frames[i].shape[:2]
    flow = cv2.resize(flows[i], (w, h), interpolation=cv2.INTER_LINEAR) * scale
    gy, gx = np.mgrid[0:h, 0:w].astype(np.float32)
    k = float(k)
    f32 = np.float32
    a = cv2.remap(frames[i], (gx - k * flow[..., 0]).astype(f32), (gy - k * flow[..., 1]).astype(f32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    b = cv2.remap(frames[i + 1], (gx + (1 - k) * flow[..., 0]).astype(f32), (gy + (1 - k) * flow[..., 1]).astype(f32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    wb = k * k / (k * k + (1 - k) * (1 - k))  # lean on the nearer frame: a half-and-half mix is what looks soft
    return a.astype(np.float32) * (1 - wb) + b.astype(np.float32) * wb


def clip_frame(folder, t, dur, seed):
    """One frame of an animated clip: smooth back-and-forth playback with a slow push-in, scaled to the frame."""
    cv2 = _cv2()
    n = len(_clip(folder))
    # Forward only, stretched over the whole shot like slow motion: a clip that runs backwards looks fake.
    rate = (n - 1) / max(dur, (n - 1) / CLIP_FPS)
    pos = min(n - 1.0, max(0.0, t) * rate)
    i = min(int(pos), n - 1); k = pos - i
    a = _between(folder, i, k)
    h, w = a.shape[:2]
    u = V.ease(min(1.0, max(0.0, t / max(1.0, dur + 0.8))))
    z = 1.0 + 0.06 * u if seed % 2 else 1.06 - 0.05 * u
    cw, ch = w / z, h / z
    m = np.float32([[cw / W, 0, (w - cw) / 2], [0, ch / H, (h - ch) / 2]])
    out = cv2.warpAffine(a, m, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    if w >= W: return out  # already full size and sharp
    blur = cv2.GaussianBlur(out, (0, 0), 2.0)
    return cv2.addWeighted(out, 1.5, blur, -0.5, 0)  # undo some of the softness of scaling up


def _dust(d, t, seed, a=1.0):
    rng = np.random.default_rng(seed)
    n = 26
    xs, ys = rng.uniform(0, W, n), rng.uniform(BAR, H - BAR, n)
    vx, vy = rng.uniform(-14, 14, n), rng.uniform(-22, -6, n)
    r = rng.uniform(1.2, 3.2, n)
    for i in range(n):
        x = (xs[i] + vx[i] * t) % W
        y = BAR + (ys[i] - BAR + vy[i] * t) % (H - 2 * BAR)
        k = 0.5 + 0.5 * math.sin(t * 1.3 + i)
        d.ellipse((x - r[i], y - r[i], x + r[i], y + r[i]), fill=(255, 240, 215, int(70 * k * a)))


CUT = 3.5          # a new shot about every 3.5 seconds
MIN_CUT = 2.2      # but never shorter than this
DISSOLVE = 0.15    # a very short mix between two different clips; framings of one clip cut hard
# Framings of one clip, so a long line cuts to a new shot even with one clip: (zoom, x, y) with x, y in -1..1 of the spare room.
FRAMINGS = ((1.0, 0.0, 0.0), (1.28, -0.8, 0.2), (1.22, 0.8, -0.3), (1.34, 0.0, 0.5))


def cut_plan(dur, sources):
    """Splits a line into shots of about CUT seconds: [(start, end, source, framing)].

    Each source (clip) gets an even share of the line; when a share is still long, it cuts between framings of that clip."""
    n = max(1, round(dur / CUT))
    n = max(min(n, int(dur / MIN_CUT)), 1, min(sources, int(dur / MIN_CUT) or 1))
    plan, used = [], {}
    for i in range(n):
        src = min(sources - 1, i * sources // n)
        plan.append((dur * i / n, dur * (i + 1) / n, src, used.get(src, 0)))
        used[src] = used.get(src, 0) + 1
    return plan


def frame_crop(arr, framing):
    """The picture re-framed: zoomed in on one part of it, the way a second camera would see it."""
    zoom, fx, fy = FRAMINGS[framing % len(FRAMINGS)]
    if zoom == 1.0: return arr
    cv2 = _cv2()
    h, w = arr.shape[:2]
    cw, ch = w / zoom, h / zoom
    x0, y0 = (w - cw) / 2 * (1 + fx), (h - ch) / 2 * (1 + fy)
    m = np.float32([[cw / W, 0, x0], [0, ch / H, y0]])
    out = cv2.warpAffine(np.ascontiguousarray(arr, np.float32), m, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    blur = cv2.GaussianBlur(out, (0, 0), 1.6)
    return cv2.addWeighted(out, 1.45, blur, -0.45, 0)  # a closer framing is scaled up: sharpen it back so nothing looks soft


def _source_frame(shot, src, t, span, seed):
    clips = shot.get("clips") or ([shot["clip"]] if shot.get("clip") else [])
    if clips: return clip_frame(clips[src], t, span, seed + src)
    return shot_frame(shot["path"], shot.get("depth"), t, span, seed + src)


def cut_frame(shot, t, dur, seed):
    """The frame at t of a line that cuts to a new shot every few seconds."""
    clips = shot.get("clips") or ([shot["clip"]] if shot.get("clip") else [])
    plan = cut_plan(dur, max(1, len(clips)))
    k = next((i for i, p in enumerate(plan) if t < p[1]), len(plan) - 1)
    a, b, src, framing = plan[k]
    # One clip plays on through all its framings, so its motion carries across the cut.
    s0 = min(p[0] for p in plan if p[2] == src); s1 = max(p[1] for p in plan if p[2] == src)
    if clips: arr = frame_crop(_source_frame(shot, src, t - s0, s1 - s0, seed), framing)
    else: arr = frame_crop(_source_frame(shot, framing, t - a, b - a, seed), 0)  # a still: each cut gets its own camera move
    if k and t - a < DISSOLVE and plan[k - 1][2] != src:
        pa, pb, psrc, pframing = plan[k - 1]
        q0 = min(p[0] for p in plan if p[2] == psrc); q1 = max(p[1] for p in plan if p[2] == psrc)
        before = frame_crop(_source_frame(shot, psrc, t - q0, q1 - q0, seed), pframing)
        w = (t - a) / DISSOLVE
        arr = before * (1 - w) + arr * w
    return arr


def draw_cine(img, d, args, t, dur, seed, spans=None):
    shots = json.loads(args[0]) if args and args[0].startswith("[") else []
    if not shots: return
    shot = shots[0]
    arr = cut_frame(shot, t, dur, seed)
    img.paste(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA"), (0, 0))
    dust = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _dust(ImageDraw.Draw(dust), t, seed)
    img.alpha_composite(dust)  # drawn straight on the layer, the specks would punch see-through holes
    d.rectangle((0, 0, W, BAR), fill=(0, 0, 0, 255))
    d.rectangle((0, H - BAR, W, H), fill=(0, 0, 0, 255))
    # No marks on the picture: that AI made a shot is said in the description and in YouTube's altered-content setting.
    label = shot.get("label")
    if label:
        a = min(V.appear(t, 0.6, 0.4), 1 - V.appear(t, dur - 0.6, 0.4))
        if a > 0:
            f = font(44, True)
            tw = d.textbbox((0, 0), label, font=f, direction="rtl", language="ur")
            w = tw[2] - tw[0] + 60
            bx, by = 80, H - BAR - 210
            d.rectangle((bx, by, bx + int(w * a), by + 74), fill=NAME_BAR + (int(230 * a),))
            if a > 0.6:
                d.text((bx + w - 30, by + 34), label, font=f, fill=(255, 255, 255, int(255 * (a - 0.6) / 0.4)), anchor="rm", direction="rtl", language="ur")
    stamp = shot.get("stamp")
    if stamp and spans:
        o, length, text = spans[0]
        st = word_time(text, shot.get("at"), o, length)
        if t >= st:
            p = min(1.0, (t - st) / 0.14)
            sc = 1.6 - 0.6 * V.ease(p)
            f = font(int(104 * sc), False, "black")
            box = d.textbbox((0, 0), stamp, font=f)
            layer = Image.new("RGBA", (box[2] - box[0] + 64, box[3] - box[1] + 54), (0, 0, 0, 0))
            ld = ImageDraw.Draw(layer)
            ld.rectangle((0, 0, layer.width, layer.height), fill=STAMP_BG + (int(235 * p),))
            ld.text((32 - box[0], 27 - box[1]), stamp, font=f, fill=STAMP_INK + (int(255 * p),))
            layer = layer.rotate(-2.0, resample=Image.BICUBIC, expand=True)
            img.alpha_composite(layer, (int(W - 100 - layer.width), int(BAR + 70)))
    credit = shot.get("credit")
    if credit and not shot.get("ai"):
        d.text((W - 40, H - BAR - 18), credit, font=font(15, False, "bold"), fill=(255, 255, 255, 120), anchor="rm")
