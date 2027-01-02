"""Dunya Ki Sair renderer checks that need no voice model and no video encoding."""
import json, os, sys, unittest

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
ROOT = os.path.dirname(os.path.dirname(HERE))

from shorts_worker.why_studio import visuals as V  # noqa: E402
from shorts_worker.why_studio.episode import SR, WhyEpisode, caption_chunks, background_music  # noqa: E402
from shorts_worker.why_studio.text import is_urdu  # noqa: E402


def pilot(tmp, photo=False):
    """The Lahore episode with tiny stand-in AI clips (a few frames each), optionally with one real-photo scene first."""
    from PIL import Image
    from shorts_worker.why_studio import aiclips
    with open(os.path.join(ROOT, "src", "lib", "why", "episodes.json"), encoding="utf-8") as fh:
        ep = json.load(fh)["1"]
    if photo:
        ep["chapters"][0]["scenes"].insert(0, {"visual": {"kind": "photo", "args": ["Badshahi Mosque night || Lahore Fort night", "", "", "badshahi"]},
                                                "lines": [{"ur": "یہ بادشاہی مسجد ہے۔", "hi": "यह बादशाही मस्जिद है।"}]})
    aiclips.attach(ep, tmp)
    for i, (name, _, _) in enumerate(aiclips.shots(ep)):
        folder = os.path.join(tmp, "clips", name)
        os.makedirs(folder, exist_ok=True)
        for k in range(3): Image.new("RGB", (96, 54), (40 + (i * 7) % 150, 60 + k * 20, 90)).save(os.path.join(folder, f"{k:03d}.png"))
    e = WhyEpisode({"episode": ep}, tmp, tmp)
    # Silent clips sized like speech (about 2.4 words a second) stand in for the voice.
    e.clips = {(ci, si, li): np.zeros(int(SR * len(line["ur"].split()) / 2.4), np.float32) for ci, si, li, line in e.lines()}
    e.layout()
    return e


class WhyStudioTest(unittest.TestCase):
    def setUp(self):
        import tempfile
        self.tmp = tempfile.mkdtemp(prefix="why-")

    def test_pilot_is_long_enough_and_has_chapters(self):
        e = pilot(self.tmp)
        self.assertGreater(e.total, 480)
        chapters = e.chapters()
        self.assertGreaterEqual(len(chapters), 3)
        self.assertEqual(chapters[0]["at"], 0)
        self.assertTrue(all(is_urdu(c["name"]) for c in chapters))
        start, end = e.short_window()
        self.assertLessEqual(end - start, 58.0)
        self.assertGreater(end - start, 20)

    def test_every_scene_and_caption_draws_at_1080p(self):
        e = pilot(self.tmp)
        for scene in e.scenes:
            img = e.picture(scene["t0"] + 1.5)
            self.assertEqual(img.size, (1920, 1080))
        self.assertTrue(all(len(c[2]) for c in e.captions))
        self.assertTrue(all(c[0] < c[1] for c in e.captions))

    def test_every_visual_kind_draws(self):
        from PIL import Image, ImageDraw
        args = {"sky": ["night"], "question": ["کیوں؟"], "wave": ["لمبی: سرخ", "چھوٹی: نیلی"], "layers": ["ا", "ب", "ج"],
                "compare": ["زمین: نیلا", "مریخ: سرخ"], "fact": ["ایک بات"], "flow": ["ا", "ب", "ج"], "steps": ["ا", "ب"],
                "icon": ["brain"], "cycle": ["ا", "ب", "ج", "د"], "bars": ["ا=3", "ب=5"], "quiz": ["سوال؟"]}
        for kind, drawer in V.DRAWERS.items():
            img = V.base_frame(kind)
            d = ImageDraw.Draw(img)
            if kind == "title": drawer(img, d, [], 2.0, 6.0, 1, "آسمان نیلا کیوں ہے؟")
            else: drawer(img, d, args.get(kind, []), 2.0, 6.0, 1)
            self.assertIsInstance(img, Image.Image, kind)

    def test_long_sentences_split_into_short_captions(self):
        text = "یہ ایک بہت لمبا جملہ ہے، جس میں بہت سارے الفاظ ہیں، اور یہ دو لائنوں سے زیادہ لمبا ہو سکتا ہے، اس لیے اسے چھوٹے حصوں میں توڑنا ضروری ہے، تاکہ دیکھنے والا آرام سے پڑھ سکے۔"
        parts = caption_chunks(text, 0.0, 10.0)
        self.assertGreaterEqual(len(parts), 1)
        self.assertAlmostEqual(parts[-1][1], 10.0, places=3)
        self.assertEqual(" ".join(p[2] for p in parts).replace("  ", " "), text)

    def test_music_is_original_and_quiet_enough_to_mix(self):
        music = background_music(8.0, seed=3)
        self.assertEqual(len(music), int(8.0 * SR))
        self.assertLessEqual(float(np.max(np.abs(music))), 1.0)

    def test_kids_voices_use_kokoro_only(self):
        from shorts_worker.kids_studio import voices
        self.assertFalse(hasattr(voices, "MODELS"))
        for spec in [voices.NARRATOR, voices.FAISAL, *voices.ANIMALS.values()]:
            self.assertRegex(spec[0], r"^[ab][fm]_")


if __name__ == "__main__":
    unittest.main()


class DocumentaryTest(unittest.TestCase):
    def test_photo_scenes_use_downloaded_photos_or_fall_back_to_drawings(self):
        import tempfile
        from PIL import Image
        tmp = tempfile.mkdtemp(prefix="why-doc-")
        e = pilot(tmp, photo=True)
        self.assertTrue(e.doc)
        photo = os.path.join(tmp, "p.jpg")
        Image.new("RGB", (2400, 1400), (120, 90, 60)).save(photo)
        from shorts_worker.why_studio import photos
        calls = []

        def fake_fetch(query, folder, pick=0, log=print):
            calls.append(query)
            if "Badshahi" in query: return photo, {"title": "File:B.jpg", "artist": "A", "licence": "CC BY-SA 4.0", "page": "https://commons.wikimedia.org/wiki/File:B.jpg"}
            return None, None
        real, photos.fetch = photos.fetch, fake_fetch
        try:
            credits = e.prepare_photos()
        finally:
            photos.fetch = real
        self.assertTrue(calls)
        self.assertTrue(credits)
        for scene in [s for s in e.scenes if s["kind"] == "photo"]:
            img = e.picture(scene["t0"] + 3)
            self.assertEqual(img.size, (1920, 1080))
            self.assertGreater(np.asarray(img).std(), 3)

    def test_suspense_score_has_booms_at_chapters(self):
        from shorts_worker.why_studio.suspense import suspense_score
        bed, fx = suspense_score(40, [0, 20], [10], sr=8000)
        self.assertEqual(len(bed), 40 * 8000)
        self.assertGreater(np.abs(fx[20 * 8000: 21 * 8000]).max(), 0.5)


class BoardTest(unittest.TestCase):
    def test_board_scene_pins_a_print_and_stamps_on_the_word(self):
        import tempfile
        from PIL import Image
        tmp = tempfile.mkdtemp(prefix="why-board-")
        photo = os.path.join(tmp, "p.jpg")
        Image.new("RGB", (1600, 1000), (150, 110, 70)).save(photo)
        shot = {"path": photo, "credit": "Photo: A / CC BY-SA 4.0", "stamp": "1566", "at": "چھیاسٹھ", "label": "شاہی قلعہ"}
        line = {"ur": "اکبر نے پندرہ سو چھیاسٹھ میں اسے بنوایا۔", "hi": "अकबर ने पंद्रह सौ छियासठ में इसे बनवाया।"}
        ep = {"no": 1, "style": "documentary", "title_ur": "ٹیسٹ", "chapters": [{"name": "ایک", "scenes": [{"visual": {"kind": "board", "args": [json.dumps([shot], ensure_ascii=False)]}, "lines": [line]}]}]}
        e = WhyEpisode({"episode": ep}, tmp, tmp)
        e.clips = {(0, 0, 0): np.zeros(SR * 4, np.float32)}
        e.layout()
        self.assertEqual(len(e.whooshes), 1)
        self.assertEqual(len(e.thuds), 1)
        self.assertTrue(0 < e.thuds[0] < 4)
        before, after = e.picture(e.thuds[0] - 0.3), e.picture(e.thuds[0] + 0.3)
        self.assertEqual(after.size, (1920, 1080))
        # The yellow stamp appears in the top right once its word is spoken.
        def yellow(img):
            a = np.asarray(img)[120:420, 1300:1900].astype(int)
            return ((a[..., 0] > 200) & (a[..., 1] > 150) & (a[..., 2] < 120)).mean()
        self.assertGreater(yellow(after), yellow(before) + 0.02)


class CineTest(unittest.TestCase):
    def test_cine_scene_fills_the_frame_moves_and_tags_ai_shots(self):
        import tempfile
        from PIL import Image
        tmp = tempfile.mkdtemp(prefix="why-cine-")
        photo = os.path.join(tmp, "p.png")
        # Stripes, so any camera move changes the pixels.
        stripes = ((np.indices((900, 1600)).sum(0) // 40) % 2 * 200 + 20).astype(np.uint8)
        Image.fromarray(np.stack([stripes] * 3, -1)).save(photo)
        depth = os.path.join(tmp, "p.depth.npy")
        np.save(depth, np.tile(np.linspace(0, 1, 900, dtype=np.float32)[:, None], (1, 1600)))
        shot = {"path": photo, "depth": depth, "ai": True, "stamp": "1640", "at": "چالیس"}
        line = {"ur": "یہ سولہ سو چالیس کی بات ہے۔", "hi": "यह सोलह सौ चालीस की बात है।"}
        ep = {"no": 1, "style": "documentary", "title_ur": "ٹیسٹ", "chapters": [{"name": "ایک", "scenes": [{"visual": {"kind": "cine", "args": [json.dumps([shot])]}, "lines": [line]}]}]}
        e = WhyEpisode({"episode": ep}, tmp, tmp)
        e.clips = {(0, 0, 0): np.zeros(SR * 5, np.float32)}
        e.layout()
        self.assertEqual(len(e.thuds), 1)
        a, b = np.asarray(e.picture(1.0)).astype(int), np.asarray(e.picture(4.5)).astype(int)
        self.assertEqual(a.shape, (1080, 1920, 3))
        self.assertGreater(np.abs(a[300:700] - b[300:700]).mean(), 2)  # the camera moved
        self.assertLess(a[:60].mean(), 40)  # letterbox bar

    def test_clip_scene_plays_animated_frames_at_1080p(self):
        import tempfile
        from PIL import Image
        from shorts_worker.why_studio import cine
        folder = tempfile.mkdtemp(prefix="why-clip-")
        for i in range(16):
            Image.new("RGB", (640, 360), (i * 15, 80, 120)).save(os.path.join(folder, f"{i:03d}.png"))
        a, b = cine.clip_frame(folder, 0.0, 6, 1), cine.clip_frame(folder, 3.0, 6, 1)
        c = cine.clip_frame(folder, 5.9, 6, 1)
        self.assertGreater(c[540, 960, 0], b[540, 960, 0] + 40)  # still moving forward, never back
        self.assertEqual(a.shape, (1080, 1920, 3))
        self.assertGreater(b[540, 960, 0], a[540, 960, 0] + 40)  # moved forward


class CityLookTest(unittest.TestCase):
    """The city films: a new shot every few seconds, the Urdu title banner, and the warm grade."""

    def test_long_lines_get_more_clips_and_cut_every_few_seconds(self):
        from shorts_worker.why_studio import aiclips, cine
        shot = lambda **k: {"visual": {"kind": "cine", "args": [json.dumps([k])]}, "lines": []}
        ep = {"chapters": [{"name": "a", "scenes": [shot(prompt="sea", people=False), shot(prompt="bazaar", people=True)]}]}
        names = aiclips.shots(ep, [3.0, 11.0])
        self.assertEqual([n for n, _, _ in names], ["L000", "L001", "L001b", "L001c"])
        self.assertTrue(all("behind" in p or "distance" in p or p == "bazaar" for n, p, _ in names if n.startswith("L001")))  # no faces filling the frame
        aiclips.attach(ep, "/w", [3.0, 11.0])
        second = json.loads(ep["chapters"][0]["scenes"][1]["visual"]["args"][0])[0]
        self.assertEqual(len(second["clips"]), 3)
        for dur, sources in ((3, 1), (7, 1), (12, 1), (11, 3), (5, 3)):
            plan = cine.cut_plan(dur, sources)
            self.assertAlmostEqual(plan[-1][1], dur)
            self.assertTrue(all(b - a <= 4.6 or len(plan) == 1 for a, b, _, _ in plan), (dur, plan))
            self.assertTrue(all(b - a >= cine.MIN_CUT - 0.01 for a, b, _, _ in plan) or len(plan) == 1)

    def test_one_clip_line_cuts_to_a_new_framing(self):
        import tempfile
        from PIL import Image
        from shorts_worker.why_studio import cine
        folder = tempfile.mkdtemp(prefix="why-cut-")
        for i in range(4):
            im = Image.fromarray(np.tile(np.linspace(0, 255, 640, dtype=np.uint8)[None, :, None], (360, 1, 3)))
            im.save(os.path.join(folder, f"{i:03d}.png"))
        shot = {"clip": folder}
        before, after = cine.cut_frame(shot, 3.3, 7.0, 1), cine.cut_frame(shot, 3.7, 7.0, 1)
        self.assertGreater(np.abs(before - after).mean(), 8)  # a visible cut at 3.5 s

    def test_city_frames_are_warm_and_carry_the_title_banner(self):
        import tempfile
        from shorts_worker.why_studio import look as L
        from shorts_worker.why_studio.episode import BANNER_TOP
        from PIL import Image
        grey = Image.new("RGB", (1920, 1080), (150, 150, 150))
        r, g, b = L.warm_grade(grey).getpixel((5, 5))
        self.assertGreater(r, b + 10)
        e = pilot(tempfile.mkdtemp(prefix="why-city-"))
        e.city = True
        scene = next(s for s in e.scenes if s["kind"] == "cine")
        img = np.asarray(e.picture(scene["t0"] + 1.5), np.float32)
        band = img[BANNER_TOP + 6:, 300:1900]
        self.assertGreater(band.max(), 180)            # the title is written in the banner
        self.assertLess(np.median(band), 40)           # on a dark strip


class FribidiTest(unittest.TestCase):
    def test_windows_gets_fribidi_from_the_pinned_download(self):
        import io, tarfile, tempfile, hashlib
        from unittest import mock
        from shorts_worker.why_studio import run
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:bz2") as tar:
            data = b"MZ fake dll"
            info = tarfile.TarInfo("Library/bin/fribidi-0.dll"); info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
        blob = buf.getvalue()
        class Resp(io.BytesIO):
            def __enter__(self): return self
            def __exit__(self, *a): return False
        root = tempfile.mkdtemp()
        env = {"PATH": "/usr/bin"}
        with mock.patch.object(run.os, "name", "nt"), mock.patch.dict(run.os.environ, env, clear=True), \
             mock.patch.object(run, "FRIBIDI_SHA256", hashlib.sha256(blob).hexdigest()), \
             mock.patch.object(run.urllib.request, "urlopen", return_value=Resp(blob)), \
             mock.patch.object(run.os, "add_dll_directory", create=True):
            run.ensure_fribidi(root, log=lambda m: None)
            folder = os.path.join(root, "data", "bin")
            self.assertTrue(run.os.environ["PATH"].startswith(folder))
        self.assertEqual(open(os.path.join(root, "data", "bin", "fribidi-0.dll"), "rb").read(), b"MZ fake dll")

    def test_a_download_with_the_wrong_checksum_is_refused(self):
        import io, tempfile
        from unittest import mock
        from shorts_worker.why_studio import run
        class Resp(io.BytesIO):
            def __enter__(self): return self
            def __exit__(self, *a): return False
        root = tempfile.mkdtemp()
        with mock.patch.object(run.os, "name", "nt"), mock.patch.object(run.urllib.request, "urlopen", return_value=Resp(b"not it")):
            with self.assertRaises(RuntimeError): run.ensure_fribidi(root, log=lambda m: None)
        self.assertFalse(os.path.exists(os.path.join(root, "data", "bin", "fribidi-0.dll")))


class ClosingAndSharpnessTest(unittest.TestCase):
    def test_city_film_ends_with_next_city_and_subscribe(self):
        from shorts_worker.why_studio.episode import with_closing
        ep = {"place": "Khai Gala, Pakistan", "chapters": [{"name": "x", "scenes": [{"visual": {"kind": "cine", "args": []}, "lines": [
            {"ur": "یہ تھا کھائی گلہ۔", "hi": "यह था खाई गला।"}, {"ur": "پھر ملیں گے، ایک نئے شہر کی سیر پر۔ خدا حافظ۔", "hi": "फिर मिलेंगे"}]}]}]}
        lines = with_closing(ep, {"ur": "مٹیاری", "hi": "मटियारी"})["chapters"][0]["scenes"][0]["lines"]
        urdu = [l["ur"] for l in lines]
        self.assertEqual(urdu[0], "یہ تھا کھائی گلہ۔")
        self.assertEqual(urdu[1], "اگلی بار ہم چلیں گے مٹیاری کی سیر پر۔")
        self.assertIn("اپنا خیال رکھیں", urdu[2])
        self.assertTrue(all(w in urdu[3] for w in ("سبسکرائب", "لائک", "شیئر")))
        self.assertEqual(urdu[-1], "خدا حافظ۔")
        self.assertEqual(sum("خدا حافظ" in u for u in urdu), 1)  # the old goodbye is not said twice
        self.assertTrue(all(l["hi"] for l in lines))

    def test_soft_clip_is_found(self):
        import tempfile
        from PIL import Image, ImageFilter
        from shorts_worker.why_studio.aiclips import Maker
        sharp, soft = tempfile.mkdtemp(), tempfile.mkdtemp()
        rnd = np.random.default_rng(1)
        img = Image.fromarray((rnd.random((540, 960, 3)) * 255).astype(np.uint8)).resize((1920, 1080), Image.NEAREST)
        for i in range(4):
            img.save(os.path.join(sharp, f"{i:03d}.jpg"))
            img.filter(ImageFilter.GaussianBlur(8)).save(os.path.join(soft, f"{i:03d}.jpg"))
        m = Maker("/nowhere")
        self.assertFalse(m.blurry(sharp))
        self.assertTrue(m.blurry(soft))


class MusicTest(unittest.TestCase):
    def test_chapter_music_crossfades_tracks_at_chapter_marks(self):
        import subprocess, tempfile
        from shorts_worker.why_studio.music import chapter_music
        tmp = tempfile.mkdtemp(prefix="why-music-")
        files = []
        for i, hz in enumerate((220, 440)):
            f = os.path.join(tmp, f"{i}.wav")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", f"sine=frequency={hz}:duration=6", f], check=True)
            files.append({"file": f, "start": 0})
        x = chapter_music(10, [0, 5], files, 8000)
        self.assertEqual(len(x), 80000)
        def hz(a): return np.argmax(np.abs(np.fft.rfft(a))) * 8000 / len(a)
        self.assertAlmostEqual(hz(x[8000:24000]), 220, delta=5)
        self.assertAlmostEqual(hz(x[56000:72000]), 440, delta=5)  # the second chapter's track, looped past its end


class AiClipsAndMusicTest(unittest.TestCase):
    def test_prompt_shots_get_clip_folders_and_city_seeds(self):
        import json
        from shorts_worker.why_studio import aiclips
        shot = lambda **k: {"visual": {"kind": "cine", "args": [json.dumps([k])]}, "lines": []}
        ep = {"chapters": [{"name": "a", "scenes": [shot(prompt="sea", people=False), {"visual": {"kind": "map", "args": []}, "lines": []},
                                                     shot(prompt="bazaar", people=True, prompt2="hands", stamp="1839")]}]}
        self.assertEqual(aiclips.shots(ep), [("L000", "sea", False), ("L001", "bazaar", True), ("L001b", "hands", True)])
        aiclips.attach(ep, "/w")
        second = json.loads(ep["chapters"][0]["scenes"][2]["visual"]["args"][0])[0]
        self.assertEqual(second["clips"], ["/w/clips/L001", "/w/clips/L001b"])
        self.assertEqual(second["stamp"], "1839")
        self.assertNotEqual(aiclips.seed_for("Karachi, Pakistan", "L001"), aiclips.seed_for("Lahore, Pakistan", "L001"))
        self.assertEqual(aiclips.seed_for("Karachi, Pakistan", "L001"), aiclips.seed_for("karachi", "L001"))

    def test_every_video_gets_its_own_music(self):
        from shorts_worker.why_studio import music
        moods = ["mystery", "modern", "epic", "emotional", "mystery", "epic", "warm", "emotional", "festive", "modern", "mystery", "upbeat", "emotional"]
        picks = [[r["id"] for r in music.choose(moods, n)] for n in range(1, 30)]
        for ids in picks: self.assertEqual(len(set(ids)), len(moods))
        for a, b in zip(picks, picks[1:]): self.assertFalse(set(a) & set(b))
        for r in music.load_catalog(): self.assertIn(r["licence"], ("CC0 1.0", "CC BY 4.0", "CC BY 3.0", "Public domain"))
