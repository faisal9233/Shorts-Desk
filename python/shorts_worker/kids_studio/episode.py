"""Builds one Faisal & Bunny learning video (8+ minutes, 1920x1080) from a studio job.

The desk sends the topic and its outline. This module turns it into a full episode:
title, hello, several rounds per learning point (discover, game, remember) until the video
passes the minimum length, a chant on the beat, a quiz with a countdown, a recap, the fixed
sung goodbye poem, and the subscribe card. Voices come from Piper, the music is synthesised,
and the cast is drawn from the owner's own character pictures.
"""
import json, math, os, pickle, random, re, shutil, subprocess, wave
import multiprocessing as mp
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import cast as CP
from . import faisal as FP
from . import scenes as SC
from . import music as MU
from .voices import Voices

W, H, FPS = 1920, 1080, 24
SR = 22050
MIN_SECONDS = 495            # 8 min 15 s: a little above the 8-minute promise
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
FONT = os.path.join(ASSETS, "Fredoka.ttf")
OUTL = (58, 44, 66)
PURPLE = (106, 44, 145)
YELLOW = (255, 217, 59)

PROPHET_WORDS = re.compile(r"\b(prophets?|nabi|nabawi|pbuh|peace be upon him|rasool|rasul|hazrat|nuh|noah|yunus|jonah|musa|moses|ibrahim|abraham|yusuf|isa|jesus|sulaiman|solomon|dawud|ismail|ishmael|ayub|yaqub|salih|idris|zakariya|yahya|harun|ishaq|ilyas|shuaib|muhammad(?!\s+(?:ali|iqbal)))\b", re.I)

KINDS = ["rabbit", "cow", "goat", "sheep", "camel", "horse", "cat", "duck", "chicken", "goose", "parrot", "bird"]
SOUND = {"rabbit": "Hop hop!", "cow": "Moo!", "goat": "Maa!", "sheep": "Baa!", "camel": "Hmm hmm!", "horse": "Neigh!", "cat": "Meow!",
         "duck": "Kwack kwack!", "chicken": "Cluck cluck!", "goose": "Honk honk!", "parrot": "Squawk!", "bird": "Tweet tweet!"}
CARD_COLORS = [(235, 72, 72), (255, 150, 40), (240, 190, 20), (70, 175, 90), (60, 140, 240), (150, 90, 220), (235, 90, 160)]

# category -> (home scene, play scene)
SCENE_BY_WORD = [
    (("food", "plant", "garden", "fruit"), ("orchard", "carrot")),
    (("farm", "bird", "insect", "animal", "environment"), ("meadow", "orchard")),
    (("ocean", "water", "weather", "nature", "season"), ("pond", "meadow")),
    (("space", "sun", "science", "how things"), ("sun", "hill")),
    (("pakistan", "dinosaur", "transport", "community", "sport"), ("desert", "meadow")),
]


def scenes_for(category):
    low = category.lower()
    for words, pair in SCENE_BY_WORD:
        if any(w in low for w in words): return pair
    return ("bed", "meadow")


def kind_of(friend):
    word = friend.strip().split()[-1].lower() if friend.strip() else "rabbit"
    return word if word in KINDS else "rabbit"


def cap(text): return text[:1].upper() + text[1:] if text else text


_fonts = {}
def font(size, weight=b"Bold"):
    key = (size, weight)
    if key not in _fonts:
        f = ImageFont.truetype(FONT, size)
        try: f.set_variation_by_name(weight)
        except Exception: pass
        _fonts[key] = f
    return _fonts[key]


# ------------------------------------------------------------------ the episode plan
class Plan:
    """A list of beats. Each beat: who speaks (or a pause), what is on screen, and how long the silence after it is."""

    def __init__(self, job):
        topic = job["topic"]; script = job.get("script") or {}
        self.title = topic["title"]; self.category = topic.get("category", "")
        self.friend = topic.get("friend") or "Bunny the Rabbit"
        self.fname = self.friend.split()[0]
        self.kind = kind_of(self.friend)
        self.points = [p.strip() for p in re.split(r",\s*", topic.get("learn", "")) if p.strip()] or [self.title]
        self.quiz = script.get("quiz") or []
        song = next((p for p in script.get("parts", []) if p.get("part") == "Topic song"), None)
        self.song = [l["text"] for l in song["lines"]] if song else [f"{self.title}, hip hip hooray!"]
        self.home, self.play = scenes_for(self.category)
        self.rnd = random.Random(int(topic.get("no", 1)))
        self.beats = []

    def say(self, who, text, scene, pause=0.45, **visual):
        self.beats.append(dict(kind="say", who=who, text=text, scene=scene, pause=pause, **visual))

    def mark(self, name, start=0):
        """Names the YouTube chapter that starts at beat number `start` of the current list."""
        if start < len(self.beats): self.beats[start]["chapter"] = name

    def wait(self, seconds, scene, **visual):
        self.beats.append(dict(kind="wait", who=None, text="", scene=scene, pause=seconds, **visual))

    # -- sections
    def opening(self):
        self.beats.append(dict(kind="title", who="Narrator", text=f"{self.title}! With Faisal and Bunny!", scene="title", pause=1.2))
        h = self.home
        self.say("Faisal", f"Hi friends! I'm Faisal! Today we are learning about {self.title}!", h, pose="wave")
        self.say(self.fname, f"{SOUND[self.kind]} Hello! I'm {self.friend}. Let's go on a learning adventure!", h)
        self.say("Narrator", f"Are you ready, friends? Let's learn about {self.title.lower()}!", h, pause=0.8)

    def round_discover(self, i, p, color):
        h = self.home; card = dict(card=cap(p), color=color)
        first = "First" if i == 0 else ("And now" if i % 2 else "Next")
        self.say("Narrator", f"{first}, Faisal and {self.fname} find out about {p}.", h, **card)
        self.say("Faisal", f"Look, {self.fname}! {cap(p)}!", h, pose="point", **card)
        self.say(self.fname, f"Wow! {cap(p)}! Let's say it together!", h, **card)
        self.say("Narrator", f"Can you say {p}? Say it with me!", h, pause=0.2, **card)
        self.wait(2.6, h, prompt="Say it!", **card)
        self.say("Faisal", f"Great job, friends! {cap(p)}!", h, pose="cheer", **card)

    def round_game(self, i, p, color):
        s = self.play; card = dict(card=cap(p), color=color)
        self.say("Narrator", f"Now let's play a game about {p}!", s, **card)
        self.say(self.fname, f"{SOUND[self.kind]} I know, I know! It's {p}!", s, **card)
        self.say("Faisal", f"Yes! Clap your hands for {p}! Clap, clap, clap!", s, pose="cheer", clap=True, **card)
        self.say("Narrator", f"Point to the screen when you see {p}!", s, pause=0.2, **card)
        self.wait(2.2, s, prompt="Point!", **card)
        self.say(self.fname, f"You did it! {cap(p)}!", s, **card)

    def round_remember(self, i, p, color):
        s = self.home if i % 2 else self.play; card = dict(card=cap(p), color=color)
        self.say("Faisal", f"{self.fname}, do you remember {p}?", s, **card)
        self.say(self.fname, f"Of course! {cap(p)}! I will never forget it!", s, **card)
        self.say("Narrator", f"Let's whisper it: {p}. Now let's shout it! {cap(p)}!", s, pause=0.2, **card)
        self.wait(1.8, s, prompt="Shout it!", **card)

    def chant(self):
        s = self.play
        self.say("Narrator", f"Now let's sing the {self.title} song! Clap along!", s, pause=0.6, pose="cheer")
        for rep in range(2):
            for k, line in enumerate(self.song):
                self.say("Faisal" if k % 2 == 0 else self.fname, line, s, pause=0.35, song=True, pose="cheer")
        self.say(self.fname, "That was a great song!", s)

    def quiz_time(self):
        h = self.home
        self.say("Narrator", "Quiz time! Let's see what you remember!", h, pause=0.6, quizcard="Quiz time!")
        for n, q in enumerate(self.quiz[:5]):
            choices = list(q.get("choices") or [])[:3]
            if len(choices) < 2: continue
            vis = dict(question=q["question"], choices=choices, answer=q["answer"])
            self.say("Narrator", q["question"], h, pause=0.3, **vis)
            self.say("Narrator", "Is it " + ", ".join(choices[:-1]) + f", or {choices[-1]}?", h, pause=0.2, **vis)
            self.wait(3.2, h, countdown=True, **vis)
            who = "Faisal" if n % 2 == 0 else self.fname
            self.say(who, f"It's {q['answer']}!", h, reveal=True, ding=True, **vis)
            self.say("Narrator", self.rnd.choice(["Well done!", "Super!", "You got it!", "Amazing!"]), h, pause=0.6, reveal=True, **vis)

    def recap(self):
        h = self.home
        self.say("Faisal", "Today we learned so much! " + "! ".join(cap(p) for p in self.points[:8]) + "!", h, pose="cheer", recap=True)
        self.say(self.fname, f"{SOUND[self.kind]} That was so much fun, Faisal!", h, recap=True)
        self.say("Narrator", f"Today we learned about {self.title.lower()}. Keep learning every day!", h, pause=0.8, recap=True)

    def ending(self, poem):
        self.say("Narrator", poem["intro"], "hill", pause=0.3)
        self.beats.append(dict(kind="poem", who=None, text="", scene="hill", pause=0.6, seconds=poem["duration"]))
        self.say("Faisal", "Bye bye, friends! See you tomorrow!", "hill", pose="wave")
        self.say(self.fname, "Bye bye!", "hill", pose="wave")
        self.beats.append(dict(kind="end", who="Narrator", text="Subscribe for more fun with Faisal and Bunny!", scene="end", pause=4.0))


class LessonPlan(Plan):
    """An episode built from a written lesson: each item (a letter, a number, a word) is taught with its own card,
    then reviewed in quick games until the video is long enough. Story lessons tell the story first."""

    def __init__(self, job):
        super().__init__(job)
        self.lesson = job["lesson"]
        self.items = [i for i in self.lesson.get("items", []) if i.get("card")]
        self.points = [(i.get("sub") or i["card"]) for i in self.items] or self.points
        if self.lesson.get("song"): self.song = list(self.lesson["song"])
        if self.lesson.get("quiz"): self.quiz = list(self.lesson["quiz"])

    def who(self, name):
        return self.fname if name in ("Friend", "friend") else name

    def visual(self, item, color):
        v = dict(card=item["card"], color=color)
        if item.get("sub"): v["sub"] = item["sub"]
        if item.get("pic") in KINDS: v["pic"] = item["pic"]
        return v

    def lines(self, rows, scene, **vis):
        for row in rows:
            extra = dict(vis)
            if row.get("card"): extra.update(card=row["card"], color=extra.get("color", PURPLE))
            if row.get("sub"): extra["sub"] = row["sub"]
            pose = "point" if extra.get("card") and row.get("who") == "Faisal" else row.get("pose", "idle")
            self.say(self.who(row.get("who", "Narrator")), row["text"], scene, pause=row.get("pause", 0.45), pose=pose, **extra)

    def intro(self):
        self.lines(self.lesson.get("intro", []), self.home)

    def story(self):
        rows = self.lesson.get("story", [])
        if not rows: return
        for k, row in enumerate(rows):
            self.lines([row], self.home if k < len(rows) / 2 else self.play)

    def teach(self, colors):
        praise = ["Great job!", "Well done, friends!", "Super!", "You are so smart!", "Wonderful!"]
        for i, item in enumerate(self.items):
            s = self.home if (i // 4) % 2 == 0 else self.play
            vis = self.visual(item, colors[i % len(colors)])
            self.lines(item.get("lines", []), s, **vis)
            say_it = item.get("repeat")
            if say_it:
                self.say("Narrator", f"Say it with me: {say_it}", s, pause=0.2, **vis)
                self.wait(2.2, s, prompt="Say it!", **vis)
            if i % 3 == 2:
                self.say("Faisal" if i % 2 else self.fname, self.rnd.choice(praise), s, pose="cheer", **vis)

    def review(self, n, colors):
        s = self.play if n % 2 == 0 else self.home
        order = list(range(len(self.items)))
        if n: self.rnd.shuffle(order)
        ask = self.lesson.get("review_question") or "What is this?"
        self.say("Narrator", ["Let's play a quick game! Look at the card and shout the answer!",
                              "Let's play again! Faster this time!", "One more game! Are you ready?"][min(n, 2)], s, pause=0.5, pose="cheer")
        for k, i in enumerate(order):
            item = self.items[i]; vis = self.visual(item, colors[i % len(colors)])
            if k % 4 == 0: self.say("Narrator", ask, s, pause=0.2, **vis)
            self.wait(1.8, s, prompt="Shout it!", **vis)
            self.say("Faisal" if k % 2 == 0 else self.fname, item.get("answer") or item.get("repeat") or item["card"], s, pause=0.35, **vis)

    def moral(self):
        text = self.lesson.get("moral")
        if text: self.say("Narrator", text, self.home, pause=0.8, card=self.lesson.get("moral_card", "Remember!"), color=PURPLE)

    def recap(self):
        h = self.home
        line = self.lesson.get("recap") or ("Today we learned so much! " + "! ".join(cap(p) for p in self.points[:8]) + "!")
        self.say("Faisal", line, h, pose="cheer", recap=True)
        self.say(self.fname, f"{SOUND[self.kind]} That was so much fun, Faisal!", h, recap=True)
        self.say("Narrator", f"Today we learned about {self.title.lower()}. Keep learning every day!", h, pause=0.8, recap=True)


def build_lesson_plan(job, poem, measure):
    plan = LessonPlan(job)
    colors = [CARD_COLORS[(i + plan.rnd.randint(0, 6)) % len(CARD_COLORS)] for i in range(max(1, len(plan.items)))]
    plan.opening(); plan.intro(); plan.mark("Hello friends")
    at = len(plan.beats); plan.story(); plan.mark("Story time", at)
    at = len(plan.beats); plan.teach(colors); plan.mark("Let's learn", at)
    head = plan.beats; plan.beats = []
    plan.moral(); plan.mark("Remember")
    at = len(plan.beats); plan.chant(); plan.mark("Sing along", at)
    at = len(plan.beats); plan.quiz_time(); plan.mark("Quiz time", at)
    at = len(plan.beats); plan.recap(); plan.mark("What we learned", at)
    at = len(plan.beats); plan.ending(poem); plan.mark("Goodbye poem", at)
    tail = plan.beats
    fixed = measure(head) + measure(tail)
    extra = []; n = 0
    while plan.items and fixed + measure(extra) < MIN_SECONDS and n < 20:
        plan.beats = []
        if n and n % 3 == 0: plan.teach(colors)
        else: plan.review(n, colors)
        extra += plan.beats; n += 1
    if extra: extra[0]["chapter"] = "Games"
    plan.beats = head + extra + tail
    return plan


def build_plan(job, poem, measure):
    """measure(beats) -> seconds. Rounds are added until the episode is long enough."""
    if job.get("lesson"): return build_lesson_plan(job, poem, measure)
    plan = Plan(job)
    colors = [CARD_COLORS[(i + plan.rnd.randint(0, 6)) % len(CARD_COLORS)] for i in range(len(plan.points))]
    plan.opening(); plan.mark("Hello friends")
    head = plan.beats; plan.beats = []
    plan.chant(); plan.mark("Sing along")
    at = len(plan.beats); plan.quiz_time(); plan.mark("Quiz time", at)
    at = len(plan.beats); plan.recap(); plan.mark("What we learned", at)
    at = len(plan.beats); plan.ending(poem); plan.mark("Goodbye poem", at)
    tail = plan.beats
    fixed = measure(head) + measure(tail)
    rounds = [plan.round_discover, plan.round_game, plan.round_remember]
    teach = []; r = 0
    # every point gets a discover round; then games and remember rounds until the video is long enough
    while True:
        fn = rounds[r % 3] if r < 3 else rounds[1 + (r % 2)]
        for i, p in enumerate(plan.points):
            plan.beats = []; fn(i, p, colors[i]); teach += plan.beats
        r += 1
        if fixed + measure(teach) >= MIN_SECONDS or r >= 12: break
    if teach: teach[0]["chapter"] = "Let's learn"
    plan.beats = head + teach + tail
    return plan


# ------------------------------------------------------------------ audio
def tone(freq, dur, amp, decay=6.0):
    t = np.arange(int(dur * SR)) / SR
    return (amp * np.sin(2 * np.pi * freq * t) * np.exp(-t * decay)).astype(np.float32)

def mix(*parts):
    n = max(len(p) for p in parts); out = np.zeros(n, np.float32)
    for p in parts: out[:len(p)] += p
    return out

def sfx_ding(): return mix(tone(1318.5, 0.9, 0.35, 5), tone(1975.5, 0.9, 0.18, 6))
def sfx_pop(): return mix(tone(660, 0.12, 0.3, 30), tone(990, 0.1, 0.15, 40))
def sfx_tick(): return tone(1500, 0.06, 0.25, 60)
def sfx_clap():
    rng = np.random.default_rng(3); n = rng.normal(0, 1, int(0.12 * SR)).astype(np.float32)
    return n * np.exp(-np.arange(len(n)) / SR * 40) * 0.3


def read_wav(path):
    with wave.open(path) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        sr, ch = w.getframerate(), w.getnchannels()
    if ch == 2: x = x.reshape(-1, 2).mean(1)
    if sr != SR: x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x).astype(np.float32)
    return x


def write_wav(path, x, sr=SR):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


# ------------------------------------------------------------------ the episode
class Episode:
    def __init__(self, job, workdir, voices: Voices, progress=lambda stage, pct, msg: None):
        self.job = job; self.dir = workdir; self.voices = voices; self.progress = progress
        os.makedirs(workdir, exist_ok=True)
        self.poem = json.load(open(os.path.join(ASSETS, "poem.json")))

    # -- voices
    def synth_all(self):
        cache = {}
        def clip(beat):
            key = (beat["who"], beat["text"])
            if key not in cache: cache[key] = self.voices.line(beat["who"], beat["text"], self.kind)
            return cache[key]
        self.kind = kind_of(self.job["topic"].get("friend", ""))
        title_len = 6.0
        def measure(beats):
            total = 0.0
            for b in beats:
                if b["kind"] in ("say", "title", "end"):
                    d = len(clip(b)) / SR
                    if b["kind"] == "title": d = max(d, title_len)
                    total += d + b["pause"]
                elif b["kind"] == "poem": total += b["seconds"] + b["pause"]
                else: total += b["pause"]
            return total
        self.plan = build_plan(self.job, self.poem, measure)
        n = sum(1 for b in self.plan.beats if b["kind"] in ("say", "title", "end")); done = 0
        t = 0.0; self.timeline = []
        for b in self.plan.beats:
            b = dict(b)
            if b["kind"] in ("say", "title", "end"):
                x = clip(b); b["audio"] = x
                if b["kind"] == "title": b["start"] = 1.5; b["end_"] = max(t + title_len, 1.5 + len(x) / SR)
                else: b["start"] = t; b["end_"] = t + len(x) / SR
                if b["kind"] == "title": b["voice_start"] = 1.5
                t = b["end_"] + b["pause"]; done += 1
                if done % 10 == 0: self.progress("voice", int(done * 100 / n), f"Recorded {done} of {n} lines.")
            elif b["kind"] == "poem":
                b["start"] = t; b["end_"] = t + b["seconds"]; t = b["end_"] + b["pause"]
            else:
                b["start"] = t; b["end_"] = t + b["pause"]; t = b["end_"]
            b["t0"] = b["start"]; b["t1"] = b["end_"] + (b["pause"] if b["kind"] != "wait" else 0)
            self.timeline.append(b)
        self.total = t + 0.5
        self.progress("voice", 100, f"Recorded {n} lines. The video will be {self.total / 60:.1f} minutes.")

    def mix_audio(self):
        N = int(self.total * SR)
        voice = np.zeros(N, np.float32); self.speaker = np.zeros(N, np.int8)
        sfx = np.zeros(N, np.float32)
        codes = {"Narrator": 0, "Faisal": 1}
        def put(arr, x, at, g=1.0):
            i = int(at * SR); j = min(N, i + len(x))
            if 0 <= i < N: arr[i:j] += g * x[:j - i]
        poem_at = None
        for b in self.timeline:
            if "audio" in b:
                at = b.get("voice_start", b["start"]); put(voice, b["audio"], at)
                i = int(at * SR); j = min(N, i + len(b["audio"]))
                self.speaker[i:j] = codes.get(b["who"], 2)
            if b["kind"] == "poem": poem_at = b["start"]
            if b.get("ding"): put(sfx, sfx_ding(), b["start"])
            if b.get("clap"):
                for k in range(3): put(sfx, sfx_clap(), b["end_"] - 1.2 + k * 0.4)
            if b.get("countdown"):
                for k in range(3): put(sfx, sfx_tick(), b["start"] + k + 0.1)
        # card pops
        prev = None
        for b in self.timeline:
            if b.get("card") and b.get("card") != prev: put(sfx, sfx_pop(), b["start"])
            prev = b.get("card")
        # music: louder for the title, chant and end; ducked under speech; off under the poem (it has its own backing)
        def section(ts):
            for b in self.timeline:
                if b["t0"] <= ts < b["t1"]: return b
            return self.timeline[-1]
        def energy(ts):
            b = section(ts); return 0.9 if b.get("song") or b["kind"] in ("title", "end") else 0.35
        mus = MU.music(N, energy)
        tt = np.arange(N) / SR
        vol = np.full(N, 0.11, np.float32)
        for b in self.timeline:
            if b.get("song") or b["kind"] in ("title", "end"):
                a, z = int(b["t0"] * SR), int(min(self.total, b["t1"]) * SR); vol[a:z] = 0.2
        env = np.abs(voice); k = int(0.25 * SR); env = np.clip(np.convolve(env, np.ones(k) / k, "same") / 0.04, 0, 1)
        mus = mus * vol * (1 - 0.5 * env)
        if poem_at is not None:
            pa = os.path.join(self.dir, "poem.wav")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(ASSETS, "poem.ogg"), "-ac", "1", "-ar", str(SR), pa], check=True)
            pw = read_wav(pa)
            a, z = int((poem_at - 0.4) * SR), int((poem_at + self.poem["duration"] + 0.3) * SR)
            ramp = np.ones(N, np.float32); ramp[max(0, a):min(N, z)] = 0; mus *= ramp
            put(voice, pw * 0.9, poem_at)
        mix = voice + mus + sfx * 0.6
        fade = int(2.5 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
        mix = mix / (np.abs(mix).max() + 1e-6) * 0.9
        raw = os.path.join(self.dir, "mix_raw.wav"); write_wav(raw, mix)
        out = os.path.join(self.dir, "mix.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", out], check=True)
        self.audio = out
        self.voice_env = voice

    # -- pictures
    def prepare_pictures(self):
        self.bg = {}
        names = {b["scene"] for b in self.timeline} - {"title", "end"} | {"hill"}
        for name in names:
            far, near = getattr(SC, f"bg_{name}")()
            im = far.convert("RGBA")
            if near is not None: im.alpha_composite(near)
            self.bg[name] = im.convert("RGB")
        self.title_bg = self.bg.get(self.plan.home) or next(iter(self.bg.values()))

    def mouth_at(self, ts):
        a = int(ts * SR); b = a + int(SR / FPS)
        seg = self.voice_env[a:b]
        if len(seg) == 0: return 0.0, -1
        who = int(np.bincount(self.speaker[a:b].astype(np.int64) + 1, minlength=4).argmax()) - 1 if np.abs(seg).max() > 0.01 else -1
        return float(min(1.0, np.sqrt(np.mean(seg ** 2)) * 7)), who

    def beat_at(self, ts):
        cur = self.timeline[0]
        for b in self.timeline:
            if b["t0"] <= ts: cur = b
            else: break
        return cur

    def frame(self, fr):
        ts = fr / FPS
        b = self.beat_at(ts)
        if b["scene"] == "title": return self.title_frame(ts, b)
        if b["scene"] == "end": return self.end_frame(ts, b)
        bg = self.bg[b["scene"]]
        pan = int((bg.width - W) / 2 + (bg.width - W) / 2.2 * math.sin(ts * 0.035))
        cv = bg.crop((pan, 0, pan + W, H)).convert("RGBA")
        mo, who = self.mouth_at(ts)
        blink = ((fr % 97) in (0, 1, 2))
        if b["kind"] == "poem" or (b["scene"] == "hill" and b["kind"] != "say"):
            self.draw_lineup(cv, ts, b)
        else:
            self.draw_stage(cv, ts, b, mo, who, blink)
        self.draw_overlays(cv, ts, b)
        return cv.convert("RGB")

    def draw_stage(self, cv, ts, b, mo, who, blink):
        outfit = FP.SCENE_OUTFIT.get(b["scene"], "orange")
        talk_f = 1 if who == 1 else 0
        pose = b.get("pose", "idle") if b.get("who") == "Faisal" else ("cheer" if b.get("song") else "idle")
        FP.draw_faisal(cv, 560, 1000, 0.62, {"t": ts, "talk": talk_f, "mouth": mo if talk_f else 0, "blink": blink, "outfit": outfit, "pose": pose})
        talk_a = 1 if who == 2 else 0
        hop = abs(math.sin(ts * 5)) * 22 if b.get("song") or b.get("pose") == "cheer" else 0
        scale = {"rabbit": 1.25, "camel": 0.7, "horse": 0.8, "cow": 0.85, "bird": 1.2}.get(self.kind, 1.0)
        CP.draw_cut(cv, self.kind, 1360, 1000, scale, {"t": ts, "talk": talk_a, "mouth": mo if talk_a else 0, "blink": ((int(ts * FPS) + 40) % 113) < 3, "hop": hop}, "left")

    def draw_lineup(self, cv, ts, b):
        line = None
        if b["kind"] == "poem":
            rel = ts - b["start"]
            for i, l in enumerate(self.poem["lines"]):
                if l["start"] - 0.05 <= rel < l["end"] + 0.15: line = l
        kinds = line["kinds"] if line else []
        back = ["camel", "horse", "cow", "goat", "sheep", "goose"]
        front = ["cat", "duck", "chicken", "parrot", "bird"]
        beat = self.poem["beat"]
        for k, kind in enumerate(back):
            x = 170 + k * 316; hop = (40 if kind in kinds else 8) * abs(math.sin(ts * math.pi / beat + k))
            CP.draw_cut(cv, kind, x, 760 - hop, 0.42, {"t": ts, "talk": 1 if kind in kinds else 0, "mouth": 0.6 * abs(math.sin(ts * 9)) if kind in kinds else 0}, "left")
        FP.draw_faisal(cv, 700, 1010 - (36 if "faisal" in kinds else 6) * abs(math.sin(ts * math.pi / beat)), 0.5,
                       {"t": ts, "talk": 1 if "faisal" in kinds else 0, "mouth": 0.6 * abs(math.sin(ts * 9)) if "faisal" in kinds else 0, "outfit": "orange", "pose": "cheer"})
        CP.draw_cut(cv, "rabbit", 1220, 1010 - (40 if "rabbit" in kinds else 8) * abs(math.sin(ts * math.pi / beat + 1)), 0.9,
                    {"t": ts, "talk": 1 if "rabbit" in kinds else 0, "mouth": 0.6 * abs(math.sin(ts * 9)) if "rabbit" in kinds else 0}, "left")
        for k, kind in enumerate(front):
            x = [120, 330, 1500, 1680, 1840][k]; hop = (40 if kind in kinds else 8) * abs(math.sin(ts * math.pi / beat + k * 0.7))
            CP.draw_cut(cv, kind, x, 1030 - hop, 0.55, {"t": ts, "talk": 1 if kind in kinds else 0, "mouth": 0.6 * abs(math.sin(ts * 9)) if kind in kinds else 0}, "left")

    # -- overlays
    def text_center(self, d, text, cx, cy, size, fill, stroke=None, sw=0, maxw=1600):
        f = font(size)
        while d.textlength(text, font=f) > maxw and size > 28:
            size -= 4; f = font(size)
        bb = d.textbbox((0, 0), text, font=f, stroke_width=sw)
        d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1]), text, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)

    def wrap(self, d, text, f, maxw):
        words = text.split(); lines = []; cur = []
        for w in words:
            if d.textlength(" ".join(cur + [w]), font=f) <= maxw: cur.append(w)
            else: lines.append(cur); cur = [w]
        if cur: lines.append(cur)
        return lines

    def draw_overlays(self, cv, ts, b):
        d = ImageDraw.Draw(cv)
        if b.get("card"):
            k = min(1.0, (ts - b["t0"]) / 0.25) if b.get("pop_in", True) else 1
            col = tuple(b.get("color", PURPLE)); pic = b.get("pic")
            w = 1180 if pic else 980; h = 300 if b.get("sub") or pic else 250; x0 = (W - w) / 2; y0 = 60 - (1 - k) * 40
            d.rounded_rectangle((x0 + 8, y0 + 10, x0 + w + 8, y0 + h + 10), 48, fill=(0, 0, 0, 60))
            d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 48, fill=(255, 255, 255), outline=col, width=12)
            tx = W / 2 + (110 if pic else 0); tw = w - (300 if pic else 80)
            if b.get("sub"):
                self.text_center(d, b["card"], tx, y0 + h * 0.38, 130, col, OUTL, 0, maxw=tw)
                self.text_center(d, b["sub"], tx, y0 + h * 0.80, 66, OUTL, maxw=tw)
            else:
                self.text_center(d, b["card"], tx, y0 + h / 2, 120, col, OUTL, 0, maxw=tw)
            if pic:
                CP.draw_cut(cv, pic, x0 + 170, y0 + h - 22, self.pic_scale(pic), {"t": ts, "hop": 10 * abs(math.sin(ts * 4))}, "left")
                d = ImageDraw.Draw(cv)
            if b.get("prompt"):
                pulse = 1 + 0.06 * math.sin(ts * 8)
                self.text_center(d, b["prompt"], W / 2, y0 + h + 60, int(72 * pulse), YELLOW, PURPLE, 7)
        if b.get("quizcard"):
            self.text_center(d, b["quizcard"], W / 2, 200, 150, YELLOW, PURPLE, 12)
        if b.get("question"):
            self.draw_quiz(d, ts, b)
        if b.get("recap"):
            pts = [cap(p) for p in self.plan.points[:8]]
            for i, p in enumerate(pts):
                x = W / 2 + (i - (len(pts) - 1) / 2) * min(230, 1700 / max(1, len(pts)))
                col = CARD_COLORS[i % len(CARD_COLORS)]
                d.rounded_rectangle((x - 105, 80, x + 105, 200), 30, fill=(255, 255, 255), outline=col, width=8)
                self.text_center(d, p, x, 140, 44, col, maxw=180)
        if b.get("song"):
            f = font(68); lines = self.wrap(d, b["text"], f, 1500)
            for i, words in enumerate(lines):
                self.text_center(d, " ".join(words), W / 2, 150 + i * 90, 68, (255, 255, 255), PURPLE, 8)
        if b["kind"] == "poem":
            self.draw_poem_text(d, ts, b)
        elif b["kind"] == "say" and not b.get("song"):
            self.caption(d, ts, b)

    def pic_scale(self, kind):
        return {"camel": 0.3, "horse": 0.32, "cow": 0.34, "rabbit": 0.5, "bird": 0.55, "parrot": 0.45, "goose": 0.38}.get(kind, 0.42)

    def draw_quiz(self, d, ts, b):
        d.rounded_rectangle((260, 40, 1660, 200), 40, fill=(255, 255, 255), outline=PURPLE, width=10)
        q = re.sub(r"^Question \d+\.\s*", "", b["question"])
        self.text_center(d, q, W / 2, 120, 62, PURPLE, maxw=1300)
        n = len(b["choices"])
        for i, c in enumerate(b["choices"]):
            x = W / 2 + (i - (n - 1) / 2) * 560; y = 300
            right = b.get("reveal") and c == b["answer"]
            wrong = b.get("reveal") and c != b["answer"]
            fill = (90, 200, 110) if right else ((235, 235, 235) if wrong else (255, 255, 255))
            d.rounded_rectangle((x - 250, y - 70, x + 250, y + 70), 36, fill=fill, outline=OUTL, width=6)
            self.text_center(d, cap(c), x, y, 54, (255, 255, 255) if right else OUTL, maxw=460)
        if b.get("countdown"):
            left = 3 - int(ts - b["start"])
            if left > 0:
                d.ellipse((W / 2 - 80, 410, W / 2 + 80, 570), fill=YELLOW, outline=PURPLE, width=10)
                self.text_center(d, str(left), W / 2, 490, 110, PURPLE)

    def caption(self, d, ts, b):
        f = font(50); lines = self.wrap(d, b["text"], f, 1560)[:2]
        words = b["text"].split(); start, end = b["start"], b["end_"]
        tot = sum(len(w) + 1 for w in words); acc = 0; times = []
        for w in words: times.append(start + (end - start) * acc / tot); acc += len(w) + 1
        hh = 70 * len(lines) + 30; y0 = H - hh - 22
        d.rounded_rectangle((150, y0, W - 150, H - 22), 34, fill=(255, 255, 255, 235), outline=PURPLE, width=5)
        k = 0
        for i, ln in enumerate(lines):
            text = " ".join(ln); x = W / 2 - d.textlength(text, font=f) / 2; y = y0 + 18 + i * 70
            for w in ln:
                on = k < len(times) and ts >= times[k]
                d.text((x, y), w, font=f, fill=PURPLE if on else (150, 140, 160))
                x += d.textlength(w + " ", font=f); k += 1

    def draw_poem_text(self, d, ts, b):
        rel = ts - b["start"]; lines = self.poem["lines"]
        cur = 0
        for i, l in enumerate(lines):
            if rel >= l["start"] - 0.3: cur = i
        l = lines[cur]; f = font(64); words = l["text"].split()
        total = d.textlength(l["text"], font=f); x = W / 2 - total / 2; y = 70
        d.rounded_rectangle((W / 2 - total / 2 - 50, y - 20, W / 2 + total / 2 + 50, y + 100), 40, fill=(255, 255, 255), outline=PURPLE, width=8)
        for k, w in enumerate(words):
            on = k < len(l["words"]) and rel >= l["words"][k]
            d.text((x, y), w, font=f, fill=(235, 72, 72) if on else PURPLE)
            x += d.textlength(w + " ", font=f)
        self.text_center(d, "Sing along!", W / 2, 230, 56, YELLOW, PURPLE, 6)

    def title_frame(self, ts, b):
        cv = self.title_bg.crop((200, 0, 200 + W, H)).convert("RGBA")
        k = min(1.0, ts / 0.8)
        FP.draw_faisal(cv, 430, 1040, 0.55, {"t": ts, "talk": 0, "outfit": "orange", "pose": "wave"})
        CP.draw_cut(cv, "rabbit", 1500, 1040 - abs(math.sin(ts * 4)) * 20, 1.15, {"t": ts}, "left")
        d = ImageDraw.Draw(cv)
        d.rounded_rectangle((330, 250 - (1 - k) * 60, 1590, 650), 60, fill=(255, 255, 255, 230), outline=PURPLE, width=12)
        f = font(110); lines = self.wrap(d, self.plan.title, f, 1100)[:3]
        for i, ln in enumerate(lines):
            self.text_center(d, " ".join(ln), W / 2, 360 + i * 120 - (len(lines) - 1) * 40, 110, YELLOW, PURPLE, 10, maxw=1150)
        self.text_center(d, "Faisal & Bunny", W / 2, 600, 64, PURPLE)
        return cv.convert("RGB")

    def end_frame(self, ts, b):
        cv = self.bg["hill"].crop((240, 0, 240 + W, H)).convert("RGBA")
        FP.draw_faisal(cv, 520, 1040, 0.6, {"t": ts, "outfit": "orange", "pose": "wave"})
        CP.draw_cut(cv, "rabbit", 1400, 1040, 1.2, {"t": ts, "hop": abs(math.sin(ts * 4)) * 20}, "left")
        d = ImageDraw.Draw(cv)
        self.text_center(d, "Faisal & Bunny", W / 2, 230, 140, YELLOW, PURPLE, 12)
        pulse = 1 + 0.05 * math.sin(ts * 6)
        w = 520 * pulse; d.rounded_rectangle((W / 2 - w / 2, 380, W / 2 + w / 2, 500), 60, fill=(230, 40, 40))
        self.text_center(d, "SUBSCRIBE", W / 2, 440, int(64 * pulse), (255, 255, 255))
        self.text_center(d, "New video every day!", W / 2, 570, 56, (255, 255, 255), PURPLE, 6)
        return cv.convert("RGB")

    # -- render
    def __getstate__(self):
        state = dict(self.__dict__); state.pop("voices", None); state.pop("progress", None)
        return state

    def render(self, out_path, ffmpeg="ffmpeg", workers=None):
        """Draws every frame on several processes (one video piece each), then joins the pieces and adds the sound."""
        frames = int(self.total * FPS)
        workers = workers or max(1, (os.cpu_count() or 2) - 1)
        parts_dir = os.path.join(self.dir, "parts"); os.makedirs(parts_dir, exist_ok=True)
        state = os.path.join(parts_dir, "episode.pickle")
        with open(state, "wb") as fh: pickle.dump(self, fh)
        n_parts = max(1, min(frames // (FPS * 5), workers * 8))
        edges = [round(i * frames / n_parts) for i in range(n_parts + 1)]
        jobs = []
        for i in range(n_parts):
            seg = os.path.join(parts_dir, f"part{i:03d}.mp4")
            done = os.path.join(parts_dir, f"part{i:03d}.ok")
            jobs.append((state, edges[i], edges[i + 1], seg, done, ffmpeg))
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
        cmd = [ffmpeg, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", listing, "-i", self.audio,
               "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out_path]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0: raise RuntimeError("FFmpeg could not join the video: " + res.stderr[-400:])
        shutil.rmtree(parts_dir, ignore_errors=True)
        self.progress("animation", 100, f"Rendered {frames} frames.")
        return out_path

    def chapters(self):
        """YouTube chapters from the real timeline: the first at 0:00, each at least 10 seconds long, three or more."""
        kept = []
        for b in self.timeline:
            if not b.get("chapter"): continue
            at = 0 if not kept else int(b["t0"])
            if kept and at - kept[-1][0] < 10: continue  # too close to the last chapter: YouTube needs 10 seconds each
            kept.append((at, b["chapter"]))
        if kept and self.total - kept[-1][0] < 10: kept.pop()
        return [{"at": int(at), "name": name} for at, name in kept] if len(kept) >= 3 else []

    def names_prophet(self):
        """The owner's rule: no video or Short ever says or shows a Prophet's name. True if this job's words would."""
        words = json.dumps({"topic": self.job.get("topic", {}), "lesson": self.job.get("lesson")}, ensure_ascii=False)
        plan = getattr(self, "plan", None)
        if plan: words += json.dumps([[b.get("text", ""), b.get("card", ""), b.get("question", "")] for b in plan.beats], ensure_ascii=False)
        return bool(PROPHET_WORDS.search(words))

    def short_allowed(self):
        """The owner's rule: a topic that names a Prophet never gets a Short (its full video is made as usual)."""
        topic = self.job.get("topic", {}) if hasattr(self, "job") else {}
        song = [b.get("text", "") for b in self.timeline if b.get("song")]
        texts = [topic.get("title", ""), topic.get("learn", ""), *song]
        return not any(PROPHET_WORDS.search(t or "") for t in texts)

    def short_window(self):
        """The part of the video for the Short: the sing-along song, at most 58 seconds."""
        song = [b for b in self.timeline if b.get("song")]
        if song: start, end = max(0.0, song[0]["t0"] - 1.0), song[-1]["t1"] + 1.5
        else: start, end = 0.0, 45.0
        end = min(end, start + 58.0, self.total)
        if end - start < 20: end = min(self.total, start + 45.0)
        return round(start, 2), round(end, 2)

    def short_overlay(self, out_path):
        """The banner drawn over the vertical Short: the topic at the top, the full-video note at the bottom."""
        im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        f = font(84); words = self.plan.title.split(); lines = []; line = ""
        for word in words:
            test = (line + " " + word).strip()
            if d.textlength(test, font=f) > 900 and line: lines.append(line); line = word
            else: line = test
        if line: lines.append(line)
        lines = lines[:2]
        # the box fits the title; the cartoon sits in the middle (y 512-1408)
        d.rounded_rectangle((40, 110, 1040, 300 + 100 * len(lines)), 50, fill=PURPLE + (235,))
        sing = font(60); d.text((540, 180), "Sing along!", font=sing, fill=(255, 255, 255), anchor="mm")
        for i, ln in enumerate(lines):
            d.text((540, 285 + i * 100), ln, font=f, fill=YELLOW, anchor="mm", stroke_width=6, stroke_fill=OUTL)
        d.rounded_rectangle((90, 1500, 990, 1720), 50, fill=(230, 40, 40, 235))
        small = font(58)
        d.text((540, 1570), "Full video on", font=small, fill=(255, 255, 255), anchor="mm")
        d.text((540, 1650), "Faisal & Bunny!", font=small, fill=YELLOW, anchor="mm")
        im.save(out_path, "PNG")
        return out_path

    def make_short(self, video, out_path, ffmpeg="ffmpeg"):
        """A vertical 1080x1920 Short (under a minute) cut from the finished video's song. The middle of the picture,
        where Faisal, the friend and the cards are, is shown large over a blurred copy of the scene."""
        start, end = self.short_window()
        overlay = self.short_overlay(os.path.join(self.dir, "short_overlay.png"))
        graph = ("[0:v]split=2[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2[bg];"
                 "[b]crop=1300:1080:310:0,scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2[v];[v][1:v]overlay=0:0[out]")
        cmd = [ffmpeg, "-y", "-loglevel", "error", "-ss", f"{start}", "-t", f"{end - start}", "-i", video, "-i", overlay,
               "-filter_complex", graph, "-map", "[out]", "-map", "0:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
               "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out_path]
        res = subprocess.run(cmd, capture_output=True, text=True)
        try: os.remove(overlay)
        except OSError: pass
        if res.returncode != 0: raise RuntimeError("FFmpeg could not cut the Short: " + res.stderr[-300:])
        return out_path

    def thumbnail(self, out_path):
        bg = self.bg.get(self.plan.play) or self.title_bg
        im = bg.crop((240, 0, 240 + W, H)).convert("RGBA")
        FP.draw_faisal(im, 470, 1060, 0.72, {"t": 0.2, "outfit": FP.SCENE_OUTFIT.get(self.plan.play, "orange"), "pose": "wave", "mouth": 0.5, "talk": 1})
        scale = {"rabbit": 1.45, "camel": 0.85, "horse": 0.95, "cow": 1.0, "bird": 1.4}.get(self.kind, 1.15)
        CP.draw_cut(im, self.kind, 1450, 1060, scale, {"t": 0.2, "talk": 1, "mouth": 0.5}, "left")
        d = ImageDraw.Draw(im)
        f = font(150); lines = self.wrap(d, self.plan.title, f, 1500)[:3]
        for i, ln in enumerate(lines):
            self.text_center(d, " ".join(ln), W / 2, 150 + i * 160, 150, YELLOW, PURPLE, 14, maxw=1700)
        d.rounded_rectangle((W / 2 - 330, H - 150, W / 2 + 330, H - 50), 50, fill=PURPLE)
        self.text_center(d, "Faisal & Bunny", W / 2, H - 100, 64, (255, 255, 255))
        im.convert("RGB").resize((1280, 720), Image.LANCZOS).save(out_path, "PNG", optimize=True)
        return out_path


_LOADED = {}


def _render_part(job):
    state, a, b, seg, done, ffmpeg = job
    ep = _LOADED.get(state)
    if ep is None:
        with open(state, "rb") as fh: ep = pickle.load(fh)
        ep.voices = None; ep.progress = lambda *args: None
        _LOADED.clear(); _LOADED[state] = ep
    cmd = [ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-g", str(FPS * 4), "-an", seg]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for fr in range(a, b): proc.stdin.write(ep.frame(fr).tobytes())
    finally:
        proc.stdin.close(); proc.wait()
    if proc.returncode != 0: raise RuntimeError("FFmpeg could not encode a part of the video.")
    open(done, "w").close()
    return b - a


# ------------------------------------------------------------------ quality check
def probe(path, ffprobe="ffprobe"):
    out = subprocess.run([ffprobe, "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration", "-of", "json", path], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def loudness(path, ffmpeg="ffmpeg"):
    res = subprocess.run([ffmpeg, "-hide_banner", "-nostats", "-i", path, "-map", "0:a", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
    m = re.findall(r"I:\s*(-?\d+(?:\.\d+)?) LUFS", res.stderr)
    return float(m[-1]) if m else None


def quality_check(path, ffmpeg="ffmpeg", ffprobe="ffprobe"):
    info = probe(path, ffprobe)
    seconds = float(info["format"]["duration"])
    video = [s for s in info["streams"] if s.get("codec_type") == "video"]
    audio = [s for s in info["streams"] if s.get("codec_type") == "audio"]
    lufs = loudness(path, ffmpeg)
    problems = []
    if seconds < 480: problems.append(f"The video is {seconds / 60:.1f} minutes; it must be at least 8.")
    if not video or video[0].get("width") != W or video[0].get("height") != H: problems.append("The picture is not 1920x1080.")
    if not audio: problems.append("The video has no sound.")
    if lufs is None or not (-19 <= lufs <= -13): problems.append(f"The sound level is {lufs} LUFS; it should be about -16.")
    return {"ok": not problems, "seconds": round(seconds, 1), "lufs": lufs, "problems": problems}
