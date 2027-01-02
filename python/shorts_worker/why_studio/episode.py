"""Dunya Ki Sair: one long video (8 to 12 minutes, 1920x1080) from a written Urdu script.

Steps: narrate every sentence with Kokoro (voice hf_alpha, reading Devanagari), lay out the timeline,
mix the original background music under the voice, draw every frame, encode, then check the result.
"""
import json, math, multiprocessing as mp, os, pickle, re, shutil, subprocess, wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .. import kokoro_voice
from . import look as L
from . import visuals as V
from .suspense import suspense_score
from .text import block_height, draw_block, fit, font, is_urdu, line_height, measure, wrap

W, H, FPS = 1920, 1080, 30
SR = kokoro_voice.SR
VOICE = "hf_alpha"
SPEED = 0.95
GAP, SCENE_GAP, CHAPTER_GAP, LEAD, END = 0.34, 0.55, 0.45, 2.6, 7.0
CAPTION_SIZE, CAPTION_WIDTH = 50, 1640
MIN_SECONDS = 480
CITY_MIN_SECONDS = 60  # a small town's film is as long as its true facts allow (often 2-3 minutes)
SHORT_MAX = 58.0
CROSSFADE = 0.5
# Documentary episodes ("style": "documentary"): slower, with room to breathe and a card on each chapter.
DOC_SPEED, DOC_CHAPTER_GAP, DOC_CARD, DOC_QUESTION_PAUSE = 0.9, 1.3, 2.8, 0.45


STAMPED = ("board", "cine")  # one shot per scene, a stamp on the spoken word


class WhyEpisode:
    def __init__(self, job, workdir, voice_dir, progress=lambda stage, pct, msg: None):
        self.job = job
        self.ep = job["episode"]
        self.dir = workdir
        self.voice_dir = voice_dir
        self.progress = progress
        self.doc = self.ep.get("style") == "documentary"
        # City films: warm cinematic colour and the Urdu title fixed in a banner along the bottom.
        self.city = bool(self.ep.get("place"))
        os.makedirs(workdir, exist_ok=True)

    # ------------------------------------------------------------ voice and timeline
    def lines(self):
        out = []
        for ci, chapter in enumerate(self.ep["chapters"]):
            for si, scene in enumerate(chapter["scenes"]):
                for li, line in enumerate(scene["lines"]):
                    out.append((ci, si, li, line))
        return out

    def narrate(self):
        """Speaks every sentence once; each clip is kept on disk, so a restart does not speak it again."""
        folder = os.path.join(self.dir, "voice"); os.makedirs(folder, exist_ok=True)
        todo = self.lines()
        self.clips = {}
        for n, (ci, si, li, line) in enumerate(todo):
            path = os.path.join(folder, f"{ci:02d}_{si:02d}_{li:02d}.npy")
            if os.path.exists(path):
                clip = np.load(path)
            else:
                speed = line.get("speed", DOC_SPEED if self.doc else SPEED)
                clip = kokoro_voice.speak(self.voice_dir, line["hi"], voice=self.ep.get("voice", VOICE), speed=speed, log=lambda m: self.progress("voice", 0, m))
                if len(clip) < SR * 0.2: raise RuntimeError(f"The voice came out empty for: {line['ur'][:40]}")
                np.save(path, clip)
            self.clips[(ci, si, li)] = clip
            if n % 5 == 0 or n == len(todo) - 1:
                self.progress("voice", int((n + 1) * 100 / len(todo)), f"Spoke {n + 1} of {len(todo)} sentences.")
        self.layout()

    def layout(self):
        """Places every voice clip, caption and scene on one timeline."""
        t = 0.0
        self.scenes, self.captions, self.voice_at, self.chapter_marks, self.hits = [], [], [], [], []
        self.whooshes, self.thuds = [], []
        for ci, chapter in enumerate(self.ep["chapters"]):
            if ci: t += DOC_CHAPTER_GAP if self.doc else CHAPTER_GAP
            self.chapter_marks.append((t, chapter["name"]))
            for si, scene in enumerate(chapter["scenes"]):
                start = t
                kind = scene["visual"]["kind"]
                if kind == "title": t += LEAD
                if self.doc and ci and si == 0: t += DOC_CARD
                spans = []
                if kind in STAMPED: self.whooshes.append(max(0.0, t - 0.25))
                for li, line in enumerate(scene["lines"]):
                    clip = self.clips[(ci, si, li)]
                    length = len(clip) / SR
                    self.voice_at.append((t, (ci, si, li)))
                    spans.append((t - start, length, line["ur"]))
                    if line.get("hit"): self.hits.append(max(0.0, t - 0.15))
                    if kind in STAMPED:
                        shot = (json.loads(scene["visual"]["args"][0]) or [{}])[0] if scene["visual"]["args"][0].startswith("[") else {}
                        if shot.get("stamp"):
                            from .board import word_time
                            self.thuds.append(word_time(line["ur"], shot.get("at"), t, length))
                    self.captions.extend(caption_chunks(line["ur"], t, t + length))
                    pause = line.get("pause", DOC_QUESTION_PAUSE if self.doc and line["ur"].rstrip().endswith(("؟", "?", "…", "...")) else 0.0)
                    t += length + GAP + pause
                if kind == "end": t += END
                else: t += SCENE_GAP
                self.scenes.append({"t0": start, "t1": t, "kind": kind, "args": scene["visual"]["args"], "chapter": ci, "seed": ci * 31 + si * 7 + 5, "i": len(self.scenes),
                                    "card": self.doc and ci > 0 and si == 0, "spans": spans})
        self.total = t + 0.4
        self.scenes[-1]["t1"] = self.total

    def prepare_photos(self):
        """Downloads the real photos the script asks for (kept on disk) and notes their credits."""
        from . import photos
        folder = os.path.join(self.dir, "photos")
        self.credits = []
        todo = [s for s in self.scenes if s["kind"] == "photo" and not s["args"][0].startswith("[")]
        for n, scene in enumerate(todo):
            shots = []
            for j, query in enumerate(q.strip() for q in scene["args"][0].split("||")):
                pick = 0
                if "#" in query: query, pick = query.split("#", 1)[0].strip(), int(query.split("#", 1)[1])
                path, credit = photos.fetch(query, folder, pick, log=lambda m: self.progress("photos", 0, m))
                if path:
                    shots.append({"path": path, "credit": photos.credit_line(credit)})
                    self.credits.append({"title": credit["title"], "artist": credit["artist"], "licence": credit["licence"], "page": credit["page"]})
            scene["args"] = [json.dumps(shots, ensure_ascii=False)] + list(scene["args"][1:]) if shots else ["-"] + list(scene["args"][1:])
            self.progress("photos", int((n + 1) * 100 / max(1, len(todo))), f"Found photos for {n + 1} of {len(todo)} scenes.")
        return self.credits

    # ------------------------------------------------------------ sound
    def mix_audio(self):
        n = int(self.total * SR) + SR
        voice = np.zeros(n, np.float32)
        for at, key in self.voice_at:
            clip = self.clips[key]
            i = int(at * SR)
            voice[i:i + len(clip)] += clip[: max(0, n - i)]
        peak = np.max(np.abs(voice)) or 1.0
        voice = voice / peak * 0.85
        if self.doc: voice = documentary_voice(voice, self.dir)
        if self.doc:
            bed, fx = suspense_score(n / SR, [m[0] for m in self.chapter_marks], getattr(self, "hits", []), seed=int(self.ep.get("no", 1)), sr=SR)
        else:
            bed, fx = background_music(n / SR, seed=int(self.ep["no"])), np.zeros(n, np.float32)
        if self.ep.get("music"):  # real tracks, one per chapter, chosen for its mood
            from .music import chapter_music
            bed = chapter_music(n / SR, [m[0] for m in self.chapter_marks], self.ep["music"], SR) * 2.2
        music = np.pad(bed, (0, max(0, n - len(bed))))[:n]
        fx = np.pad(fx, (0, max(0, n - len(fx))))[:n]
        if getattr(self, "whooshes", None) or getattr(self, "thuds", None):
            from .board import thud, whoosh
            for j, at in enumerate(self.whooshes):
                w = whoosh(SR, seed=j); i = int(at * SR); fx[i:i + len(w)] += w[: max(0, n - i)] * 0.55
            for j, at in enumerate(self.thuds):
                w = thud(SR, seed=j); i = int(at * SR); fx[i:i + len(w)] += w[: max(0, n - i)] * 0.9
        # Duck the music under speech: quiet while talking, a little louder in the pauses.
        env = np.abs(voice)
        win = int(SR * 0.25)
        env = np.convolve(env, np.ones(win) / win, mode="same")
        env = np.clip(env / (np.percentile(env[env > 0], 90) if np.any(env > 0) else 1), 0, 1)
        gain = (0.30 - 0.19 * env) if self.doc else (0.16 - 0.10 * env)
        mixed = voice + music * gain + fx * (0.75 - 0.4 * env)
        mixed = np.clip(mixed / max(1.0, np.max(np.abs(mixed)) / 0.95), -1, 1)
        raw = os.path.join(self.dir, "mix_raw.wav")
        write_wav(raw, mixed, SR)
        self.audio = os.path.join(self.dir, "mix.m4a")
        res = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2",
                              "-c:a", "aac", "-b:a", "192k", self.audio], capture_output=True, text=True)
        if res.returncode != 0: raise RuntimeError("FFmpeg could not finish the sound: " + res.stderr[-300:])
        os.remove(raw)
        return self.audio

    # ------------------------------------------------------------ pictures
    def scene_at(self, t):
        for scene in self.scenes:
            if scene["t0"] <= t < scene["t1"]: return scene
        return self.scenes[-1]

    def chapter_at(self, t):
        current = self.chapter_marks[0]
        for mark in self.chapter_marks:
            if mark[0] <= t: current = mark
        return current

    def caption_at(self, t):
        for c in self.captions:
            if c[0] <= t < c[1]: return c[2]
        return None

    def scene_frame(self, scene, local):
        """One scene at `local` seconds: backdrop, the drawing with its shadow, then the slow camera move."""
        dur = scene["t1"] - scene["t0"]
        frame = V.base_frame(scene["kind"], scene["chapter"], scene["t0"] + local)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        drawer = V.DRAWERS.get(scene["kind"])
        if scene["kind"] == "title": V.draw_title(layer, d, scene["args"], local, dur, scene["seed"], self.ep["title_ur"])
        elif scene["kind"] in STAMPED: drawer(layer, d, scene["args"], local, dur, scene["seed"], spans=scene.get("spans"))
        elif drawer: drawer(layer, d, scene["args"], local, dur, scene["seed"])
        frame.alpha_composite(layer)
        if scene["kind"] == "cine": return frame.convert("RGB")  # it moves its own camera
        return L.camera(frame.convert("RGB"), local, dur, scene["seed"])

    def picture(self, t, captions=True, chrome=True):
        scene = self.scene_at(t)
        local = t - scene["t0"]
        img = self.scene_frame(scene, local)
        if local < CROSSFADE and scene.get("i", 0) > 0:
            prev = self.scenes[scene["i"] - 1]
            before = self.scene_frame(prev, prev["t1"] - prev["t0"] + local)
            img = Image.blend(before, img, V.ease(local / CROSSFADE))
        if scene.get("card") and local < DOC_CARD + 0.6:
            img = self.chapter_card(img, scene["chapter"], local)
        look = L.warm_grade if self.city else L.grade
        img = L.vignette(look(img if scene["kind"] in ("photo", "board", "cine") else L.bloom(img)))
        d = ImageDraw.Draw(img)
        if chrome: self.chrome(d, t)
        if chrome and self.city: draw_banner(d, self.ep["title_ur"])
        if captions:
            text = self.caption_at(t)
            if text: draw_caption(d, text, bottom=BANNER_TOP - 14 if self.city and chrome else 1020)
        return L.grain(img, int(t * FPS))

    def chapter_card(self, img, chapter, local):
        """The opening card of a chapter: its number and name over a darkened frame, then it gives way."""
        fade_in, fade_out = V.ease(local / 0.35), 1 - V.ease((local - DOC_CARD + 0.2) / 0.8)
        k = min(fade_in, fade_out)
        if k <= 0: return img
        dark = Image.new("RGB", img.size, V.BG)
        out = Image.blend(img, dark, 0.92 * k)
        d = ImageDraw.Draw(out)
        name = self.ep["chapters"][chapter]["name"]
        grow = V.ease((local - 0.2) / 1.2)
        d.text((W / 2, 380), f"{chapter + 1:02d}", font=font(120, False, "black"), fill=V.mix(V.BG, V.ACC, k), anchor="mm")
        d.line([(W / 2 - 220 * grow, 470), (W / 2 + 220 * grow, 470)], fill=V.mix(V.BG, V.DIM, k), width=2)
        draw_block(d, name, W / 2, 500, 88, V.mix(V.BG, V.TXT, k * V.ease((local - 0.3) / 0.6)), 1500, 1)
        return out

    def chrome(self, d, t):
        """Documentary furniture: a hairline progress bar, the chapter number and name, the channel mark."""
        start, name = self.chapter_at(t)
        index = max(i for i, mark in enumerate(self.chapter_marks) if mark[0] <= t) if self.chapter_marks[0][0] <= t else 0
        d.rectangle((0, 0, W, 3), fill=(30, 40, 55))
        d.rectangle((0, 0, W * min(1, t / self.total), 3), fill=V.ACC)
        for at, _ in self.chapter_marks[1:]:
            x = W * at / self.total
            d.rectangle((x - 1, 0, x + 1, 8), fill=V.DIM)
        if self.scene_at(t)["kind"] in ("title", "end"): return
        since = t - start
        k = V.ease(since / 0.6)
        d.text((80, 64), f"{index + 1:02d}", font=font(30, False, "black"), fill=V.mix(V.BG, V.ACC, k), anchor="lm")
        d.line([(124, 64), (124 + 56 * k, 64)], fill=V.mix(V.BG, V.DIM, k), width=2)
        draw_block(d, name, W - 80, 40, 38, V.mix(V.BG, V.TXT, k), 900, 1, align="right")

    def frame(self, n):
        return self.picture(n / FPS)

    def render(self, out_path, ffmpeg="ffmpeg", workers=None):
        frames = int(self.total * FPS)
        workers = workers or max(1, (os.cpu_count() or 2) - 1)
        parts_dir = os.path.join(self.dir, "parts"); os.makedirs(parts_dir, exist_ok=True)
        state = os.path.join(parts_dir, "episode.pickle")
        # The drawing processes need the timeline, not the voice samples.
        keep, clips = self.progress, getattr(self, "clips", None)
        self.progress, self.clips = None, None
        try:
            with open(state, "wb") as fh: pickle.dump(self, fh)
        finally:
            self.progress, self.clips = keep, clips
        n_parts = max(1, min(frames // (FPS * 6), workers * 6))
        edges = [round(i * frames / n_parts) for i in range(n_parts + 1)]
        jobs = [(state, edges[i], edges[i + 1], os.path.join(parts_dir, f"part{i:03d}.mp4"), os.path.join(parts_dir, f"part{i:03d}.ok"), ffmpeg) for i in range(n_parts)]
        todo = [j for j in jobs if not os.path.exists(j[4])]
        finished = len(jobs) - len(todo)
        if todo:
            ctx = mp.get_context("spawn")
            with ctx.Pool(workers) as pool:
                for _ in pool.imap_unordered(_render_part, todo):
                    finished += 1
                    self.progress("animation", int(finished * 100 / len(jobs)), f"Drew {finished} of {len(jobs)} parts of the video.")
        listing = os.path.join(parts_dir, "parts.txt")
        with open(listing, "w") as fh:
            for j in jobs: fh.write("file '" + os.path.basename(j[3]) + "'\n")
        res = subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", listing, "-i", self.audio, "-map", "0:v", "-map", "1:a",
                              "-c:v", "copy", "-c:a", "copy", "-movflags", "+faststart", "-shortest", out_path], capture_output=True, text=True)
        if res.returncode != 0: raise RuntimeError("FFmpeg could not join the video: " + res.stderr[-400:])
        shutil.rmtree(parts_dir, ignore_errors=True)
        return out_path

    # ------------------------------------------------------------ extras
    def chapters(self):
        kept = []
        for at, name in self.chapter_marks:
            at = 0 if not kept else int(at)
            if kept and at - kept[-1][0] < 10: continue
            kept.append((at, name))
        if kept and self.total - kept[-1][0] < 10: kept.pop()
        return [{"at": at, "name": name} for at, name in kept] if len(kept) >= 3 else []

    def thumbnail(self, out_path):
        pick = next((s for s in self.scenes if s["kind"] in ("cine", "board", "photo", "monument", "sky", "spectrum", "compare", "scatter", "wave")), self.scenes[0])
        shot = (json.loads(pick["args"][0]) or [{}])[0] if pick["kind"] in STAMPED and pick["args"][0].startswith("[") else None
        if shot and shot.get("path"):
            from PIL import ImageOps
            img = L.vignette((L.warm_grade if self.city else L.grade)(ImageOps.fit(Image.open(shot["path"]).convert("RGB"), (W, H), Image.LANCZOS)))
        else:
            img = self.picture(pick["t0"] + min(4.0, (pick["t1"] - pick["t0"]) * 0.6), captions=False, chrome=False)
        img = img.crop((420, 0, W, H)).resize((W - 420, H))
        canvas = Image.new("RGB", (W, H), V.NAVY); canvas.paste(img, (-60, 0)); img = canvas
        shade = Image.new("RGB", img.size, V.NAVY)
        ramp = np.clip((np.arange(W) - W * 0.40) / (W * 0.16), 0, 1) * 250
        mask = Image.fromarray(np.tile(ramp[None, :], (H, 1)).astype(np.uint8))
        img = Image.composite(shade, img, mask)
        d = ImageDraw.Draw(img)
        text = self.ep.get("thumb_ur") or self.ep["title_ur"]
        top = 560 - block_height(d, text, 116, 980, 3) / 2
        draw_block(d, text, 1840, top, 116, V.YELLOW, 980, 3, align="right", stroke=6, stroke_fill=V.NAVY)
        d.rounded_rectangle((60, 60, 520, 150), radius=30, outline=V.ACC, width=4)
        d.text((290, 105), "DUNYA KI SAIR", font=font(46, False, "black"), fill=V.ACC, anchor="mm")
        img.resize((1280, 720), Image.LANCZOS).save(out_path, optimize=True)
        return out_path

    def short_window(self):
        """The Short: from the title to the end of the first chapter (the big question), at most 58 seconds."""
        start = 0.0
        end = self.chapter_marks[1][0] if len(self.chapter_marks) > 1 else 45.0
        end = min(end, start + SHORT_MAX)
        if end - start < 20: end = min(self.total, start + 45.0)
        return start, end

    def make_short(self, video, out_path, ffmpeg="ffmpeg"):
        start, end = self.short_window()
        overlay = os.path.join(self.dir, "short_overlay.png")
        layer = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        d.rounded_rectangle((60, 170, 1020, 560), radius=48, fill=(11, 21, 48, 235))
        draw_block(d, self.ep["title_ur"], 540, 230, 96, V.YELLOW, 880, 2)
        d.rounded_rectangle((90, 1450, 990, 1620), radius=44, fill=(230, 33, 23, 245))
        draw_block(d, "پوری ویڈیو چینل پر دیکھیں", 540, 1478, 62, V.WHITE, 840, 1)
        layer.save(overlay)
        graph = ("[0:v]split=2[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2[bg];"
                 "[b]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2+60[v];[v][1:v]overlay=0:0[out]")
        cmd = [ffmpeg, "-y", "-loglevel", "error", "-ss", f"{start:.2f}", "-to", f"{end:.2f}", "-i", video, "-i", overlay, "-filter_complex", graph,
               "-map", "[out]", "-map", "0:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
               "-af", f"afade=t=out:st={max(0, end - start - 1.2):.2f}:d=1.2", "-movflags", "+faststart", out_path]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode != 0: raise RuntimeError("FFmpeg could not make the Short: " + res.stderr[-300:])
        finally:
            if os.path.exists(overlay): os.remove(overlay)
        return out_path


# ---------------------------------------------------------------- the closing
CLOSING_DROP = ("پھر ملیں گے", "تب تک", "اگلی بار", "خدا حافظ")


def with_closing(ep, nxt=None):
    """Ends a city film the same way every time: where we go next, take care, and subscribe, like and share.

    nxt is the next city's name, {"ur": ..., "hi": ...}; without it the film says "a new city". The script's own
    goodbye lines (see you, until then, goodbye) are replaced, so nothing is said twice."""
    if not ep.get("place") or not ep.get("chapters"): return ep
    scenes = ep["chapters"][-1]["scenes"]
    scene = scenes[-1]
    while scene["lines"] and scene["lines"][-1]["ur"].startswith(CLOSING_DROP): scene["lines"].pop()
    if not scene["lines"] and len(scenes) > 1: scenes.pop(); scene = scenes[-1]
    ur, hi = (nxt.get("ur"), nxt.get("hi")) if nxt and nxt.get("ur") and nxt.get("hi") else ("ایک نئے شہر", "एक नए शहर")
    scene["lines"] += [
        {"ur": f"اگلی بار ہم چلیں گے {ur} کی سیر پر۔", "hi": f"अगली बार हम चलेंगे {hi} की सैर पर।", "pause": 0.4},
        {"ur": "تب تک کے لیے، اپنا خیال رکھیں۔", "hi": "तब तक के लिए, अपना ख़याल रखें।", "pause": 0.3},
        {"ur": "اور ہمارے ساتھ دنیا کی سیر کے لیے جڑے رہیں۔ چینل کو سبسکرائب کریں، اور ویڈیو کو لائک اور شیئر کریں۔",
         "hi": "और हमारे साथ दुनिया की सैर के लिए जुड़े रहें। चैनल को सब्सक्राइब करें, और वीडियो को लाइक और शेयर करें।", "pause": 0.4},
        {"ur": "خدا حافظ۔", "hi": "ख़ुदा हाफ़िज़।", "pause": 0.8},
    ]
    return ep


# ---------------------------------------------------------------- helpers
def caption_chunks(text, t0, t1, measure_draw=None):
    """Splits a long sentence into caption pieces of at most two lines, timed by their length."""
    d = measure_draw or ImageDraw.Draw(Image.new("RGB", (10, 10)))
    if len(fit(d, text, CAPTION_SIZE, CAPTION_WIDTH, 2)[1]) <= 2 and fit(d, text, CAPTION_SIZE, CAPTION_WIDTH, 2)[0] >= CAPTION_SIZE - 4:
        return [(t0, t1, text)]
    parts = [p.strip() for p in re.split(r"(?<=[،,])\s+", text) if p.strip()]
    pieces, current = [], ""
    for part in parts:
        trial = (current + " " + part).strip()
        if current and len(fit(d, trial, CAPTION_SIZE, CAPTION_WIDTH, 2)[1]) > 2:
            pieces.append(current); current = part
        else:
            current = trial
    if current: pieces.append(current)
    if len(pieces) == 1:
        words = text.split(); half = len(words) // 2
        pieces = [" ".join(words[:half]), " ".join(words[half:])]
    total = sum(len(p) for p in pieces) or 1
    out, t = [], t0
    for p in pieces:
        span = (t1 - t0) * len(p) / total
        out.append((t, t + span, p)); t += span
    return out


def balanced_width(d, text, size, width):
    """The narrowest width that keeps the same number of lines, so two caption lines come out about even."""
    count = len(wrap(d, text, size, width))
    if count < 2: return width
    while width > 400 and len(wrap(d, text, size, width - 40)) == count: width -= 40
    return width


_caption_layout = {}


BANNER_H = 64
BANNER_TOP = H - BANNER_H
BANNER_GOLD = (214, 164, 82)


def draw_banner(d, title):
    """The episode's Urdu title, fixed in a thin dark banner along the bottom of every frame."""
    d.rectangle((0, BANNER_TOP, W, H), fill=(12, 9, 7))
    d.rectangle((0, BANNER_TOP, W, BANNER_TOP + 2), fill=BANNER_GOLD)
    d.rectangle((W - 22, BANNER_TOP + 12, W - 16, H - 12), fill=BANNER_GOLD)
    size = 28
    draw_block(d, title, W - 44, BANNER_TOP + (BANNER_H - line_height(size, True)) / 2 - 4, size, (240, 232, 218), W - 520, 1, align="right")
    d.text((44, BANNER_TOP + BANNER_H / 2 + 1), "DUNYA KI SAIR", font=font(24, False, "black"), fill=BANNER_GOLD, anchor="lm")


def draw_caption(d, text, bottom=1020):
    """Subtitles the documentary way: no box, white Nastaliq with a soft dark shadow underneath."""
    if text not in _caption_layout:
        size, lines = fit(d, text, CAPTION_SIZE, CAPTION_WIDTH, 2)
        width = balanced_width(d, text, size, CAPTION_WIDTH)
        lines = wrap(d, text, size, width)
        widest = max(measure(d, line, size)[0] for line in lines)
        _caption_layout[text] = (size, len(lines), width, widest)
    size, count, width, widest = _caption_layout[text]
    lh = line_height(size, is_urdu(text))
    h = lh * count
    top = bottom - h
    img = d._image
    shadow = L._shapes.get_or(("subshadow", text), lambda: _caption_shadow(text, size, width, widest, h))
    img.paste((0, 0, 0), (int(W / 2 - shadow.width / 2), int(top - 40)), shadow)
    draw_block(d, text, W / 2, top, size, V.TXT, width + 2, 2)


def _caption_shadow(text, size, width, widest, h):
    pad = 40
    m = Image.new("L", (int(widest + 2 * pad + 40), int(h + 2 * pad)), 0)
    md = ImageDraw.Draw(m)
    draw_block(md, text, m.width / 2, pad, size, 255, width + 2, 2)
    m = m.filter(ImageFilter.GaussianBlur(9))
    return m.point(lambda v: min(255, int(v * 2.2)))


def background_music(seconds, seed=1, sr=SR):
    """A calm original pad (Am, F, C, G) with soft plucks. Made here with numpy; nothing is sampled."""
    rnd = np.random.default_rng(seed)
    n = int(seconds * sr)
    out = np.zeros(n, np.float32)
    chords = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]
    bar = 4.0
    t = np.arange(int(bar * sr)) / sr
    env = np.minimum(1, t / 0.8) * np.minimum(1, (bar - t) / 0.8)
    f = lambda m: 440 * 2 ** ((m - 69) / 12)
    blocks = []
    for chord in chords:
        x = np.zeros(len(t))
        for m in chord:
            for det in (-0.08, 0, 0.08):
                x += np.sin(2 * np.pi * f(m + det) * t) + 0.2 * np.sin(4 * np.pi * f(m + det) * t)
        x += 0.8 * np.sin(2 * np.pi * f(chord[0] - 12) * t)
        blocks.append((x * env / 12).astype(np.float32))
    pos, k = 0, 0
    while pos < n:
        b = blocks[k % 4]
        end = min(n, pos + len(b))
        out[pos:end] += b[: end - pos]
        # Soft plucks on a few eighth notes.
        for step in range(8):
            if rnd.random() < 0.45:
                m = chords[k % 4][rnd.integers(0, 3)] + 12
                start = pos + int(step * bar / 8 * sr)
                ln = int(0.9 * sr)
                tt = np.arange(ln) / sr
                note = (np.sin(2 * np.pi * f(m) * tt) * np.exp(-tt * 4) * 0.18).astype(np.float32)
                e = min(n, start + ln)
                if start < n: out[start:e] += note[: e - start]
        pos += len(b); k += 1
    return out / (np.max(np.abs(out)) or 1)


def documentary_voice(voice, workdir):
    """A broadcast voice chain: clean the lows, a little warmth and presence, gentle compression and a small room."""
    raw, done = os.path.join(workdir, "voice_raw.wav"), os.path.join(workdir, "voice_doc.wav")
    write_wav(raw, voice, SR)
    chain = ("highpass=f=75,equalizer=f=170:t=q:w=1.2:g=2.5,equalizer=f=3200:t=q:w=1.5:g=2,"
             "acompressor=threshold=-20dB:ratio=3:attack=8:release=150:makeup=2,aecho=0.85:0.45:32|57:0.10|0.06")
    res = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", chain, "-ar", str(SR), "-ac", "1", done], capture_output=True, text=True)
    if res.returncode != 0: raise RuntimeError("FFmpeg could not finish the voice: " + res.stderr[-300:])
    with wave.open(done) as w:
        out = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    os.remove(raw); os.remove(done)
    out = np.pad(out, (0, max(0, len(voice) - len(out))))[: len(voice)]
    return out / (np.max(np.abs(out)) or 1) * 0.85


def write_wav(path, samples, sr):
    data = (np.clip(samples, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(data.tobytes())


_LOADED = {}


def _render_part(job):
    state, a, b, seg, done, ffmpeg = job
    ep = _LOADED.get(state)
    if ep is None:
        with open(state, "rb") as fh: ep = pickle.load(fh)
        ep.progress = lambda *args: None
        _LOADED.clear(); _LOADED[state] = ep
    cmd = [ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-g", str(FPS * 4), "-an", seg]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for fr in range(a, b): proc.stdin.write(ep.frame(fr).tobytes())
    finally:
        proc.stdin.close(); proc.wait()
    if proc.returncode != 0: raise RuntimeError("FFmpeg could not encode a part of the video.")
    open(done, "w").close()
    return b - a


def quality_check(path, ffmpeg="ffmpeg", ffprobe="ffprobe", min_seconds=MIN_SECONDS):
    info = json.loads(subprocess.run([ffprobe, "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate:format=duration", "-of", "json", path],
                                     capture_output=True, text=True, check=True).stdout)
    seconds = float(info["format"]["duration"])
    video = [s for s in info["streams"] if s.get("codec_type") == "video"]
    audio = [s for s in info["streams"] if s.get("codec_type") == "audio"]
    res = subprocess.run([ffmpeg, "-hide_banner", "-nostats", "-i", path, "-map", "0:a", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
    found = re.findall(r"I:\s*(-?\d+(?:\.\d+)?) LUFS", res.stderr)
    lufs = float(found[-1]) if found else None
    black = subprocess.run([ffmpeg, "-hide_banner", "-nostats", "-i", path, "-vf", "blackdetect=d=2:pix_th=0.05", "-an", "-f", "null", "-"], capture_output=True, text=True)
    problems = []
    if seconds < min_seconds: problems.append(f"The video is {seconds / 60:.1f} minutes; it must be at least {min_seconds / 60:g}.")
    if not video or video[0].get("width") != W or video[0].get("height") != H: problems.append("The picture is not 1920x1080.")
    if video and video[0].get("codec_name") != "h264": problems.append("The video is not H.264.")
    if not audio or audio[0].get("codec_name") != "aac": problems.append("The video has no AAC sound.")
    if lufs is None or not (-19 <= lufs <= -13): problems.append(f"The sound level is {lufs} LUFS; it should be about -16.")
    if "black_start" in black.stderr: problems.append("The video has a black stretch of 2 seconds or more.")
    return {"ok": not problems, "seconds": round(seconds, 1), "lufs": lufs, "problems": problems}
