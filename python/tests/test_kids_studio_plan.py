"""The studio episode plan: long enough for YouTube's 8-minute mark, with a quiz and the goodbye poem."""
import json, os

from shorts_worker.kids_studio.episode import MIN_SECONDS, build_plan, kind_of

HERE = os.path.dirname(__file__)
ASSETS = os.path.join(HERE, "..", "shorts_worker", "kids_studio", "assets")


def fake_measure(beats):
    # About 2.5 words a second for speech, plus the written pauses.
    total = 0.0
    for b in beats:
        if b["kind"] in ("say", "title", "end"): total += len(b["text"].split()) / 2.5 + b["pause"]
        elif b["kind"] == "poem": total += b["seconds"] + b["pause"]
        else: total += b["pause"]
    return total


def load():
    job = json.load(open(os.path.join(HERE, "studio_job.json"), encoding="utf-8"))
    poem = json.load(open(os.path.join(ASSETS, "poem.json"), encoding="utf-8"))
    return job, poem


def test_plan_reaches_eight_minutes_and_ends_with_the_poem():
    job, poem = load()
    plan = build_plan(job, poem, fake_measure)
    assert fake_measure(plan.beats) >= MIN_SECONDS
    kinds = [b["kind"] for b in plan.beats]
    assert kinds[0] == "title" and kinds[-1] == "end"
    assert "poem" in kinds
    assert any(b.get("question") for b in plan.beats)


def test_plan_without_a_script_still_works():
    job, poem = load()
    job = {"runId": "x", "topic": {"no": 3, "title": "Counting to Five", "category": "Numbers", "learn": "one, two, three", "friend": "Gigi the Goat"}}
    plan = build_plan(job, poem, fake_measure)
    assert fake_measure(plan.beats) >= MIN_SECONDS


def test_friend_kind_falls_back_to_rabbit():
    assert kind_of("Star the Horse") == "horse"
    assert kind_of("Someone the Dragon") == "rabbit"
    assert kind_of("") == "rabbit"


def test_written_lessons_teach_every_item_and_reach_eight_minutes():
    lessons = json.load(open(os.path.join(HERE, "..", "..", "src", "lib", "studio", "lessons.json"), encoding="utf-8"))
    _, poem = load()
    for no in lessons:
        lesson = lessons[no]
        job = {"runId": "x", "topic": {"no": int(no), "title": "T", "category": "", "learn": "", "friend": "Bunny the Rabbit"}, "lesson": lesson}
        plan = build_plan(job, poem, fake_measure)
        assert fake_measure(plan.beats) >= MIN_SECONDS
        cards = {b.get("card") for b in plan.beats}
        assert all(item["card"] in cards for item in lesson["items"])
    abc = [b for b in build_plan({"runId": "x", "topic": {"no": 1, "title": "ABC", "friend": "Bunny the Rabbit"}, "lesson": lessons["1"]}, poem, fake_measure).beats if b.get("card")]
    assert abc[0]["card"] == "A a" and any(b["card"] == "Z z" for b in abc)


def test_lesson_plan_names_youtube_chapters_in_order():
    lessons = json.load(open(os.path.join(HERE, "..", "..", "src", "lib", "studio", "lessons.json"), encoding="utf-8"))
    _, poem = load()
    for no in ("1", "692"):  # a learning topic and a story topic
        job = {"runId": "x", "topic": {"no": int(no), "title": "T", "category": "", "learn": "", "friend": "Bunny the Rabbit"}, "lesson": lessons[no]}
        names = [b["chapter"] for b in build_plan(job, poem, fake_measure).beats if b.get("chapter")]
        assert names[0] == "Hello friends" and names[-1] == "Goodbye poem"
        assert "Sing along" in names and "Quiz time" in names
    assert "Story time" in names


def _episode(beats, total):
    from shorts_worker.kids_studio.episode import Episode
    ep = Episode.__new__(Episode)
    ep.timeline = beats; ep.total = total
    return ep


def test_chapters_start_at_zero_and_skip_short_ones():
    ep = _episode([
        {"t0": 1.5, "t1": 4, "chapter": "Hello friends"},
        {"t0": 5, "t1": 8, "chapter": "Story time"},  # only 5 seconds after the first: dropped
        {"t0": 40, "t1": 50, "chapter": "Let's learn"},
        {"t0": 300, "t1": 310, "chapter": "Quiz time"},
        {"t0": 495, "t1": 499, "chapter": "Goodbye poem"},  # under 10 seconds before the end: dropped
    ], 500)
    assert ep.chapters() == [{"at": 0, "name": "Hello friends"}, {"at": 40, "name": "Let's learn"}, {"at": 300, "name": "Quiz time"}]
    assert _episode([{"t0": 0, "t1": 1, "chapter": "Hello friends"}], 500).chapters() == []


def test_short_window_is_the_song_and_under_a_minute():
    song = [{"t0": 200 + k * 5, "t1": 204 + k * 5, "song": True} for k in range(16)]
    start, end = _episode([{"t0": 0, "t1": 1}, *song], 520).short_window()
    assert start == 199 and end - start <= 58
    start, end = _episode([{"t0": 0, "t1": 1}], 520).short_window()
    assert (start, end) == (0, 45)


def test_make_short_cuts_a_vertical_video(tmp_path):
    import shutil, subprocess
    import pytest
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"): pytest.skip("ffmpeg is not installed")
    src = str(tmp_path / "video.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=size=1920x1080:rate=24:duration=30",
                    "-f", "lavfi", "-i", "sine=frequency=440:duration=30", "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", "-shortest", src], check=True)
    ep = _episode([{"t0": 0, "t1": 1}, {"t0": 5, "t1": 12, "song": True}], 30)
    ep.dir = str(tmp_path)
    ep.plan = type("P", (), {"title": "Learning the Alphabet with a Very Long Title Here"})()
    out = ep.make_short(src, str(tmp_path / "short.mp4"))
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration", "-of", "json", out],
                                     capture_output=True, text=True, check=True).stdout)
    v = [s for s in info["streams"] if s["codec_type"] == "video"][0]
    assert (v["width"], v["height"]) == (1080, 1920)
    assert any(s["codec_type"] == "audio" for s in info["streams"])
    assert 20 <= float(info["format"]["duration"]) <= 26
    assert not os.path.exists(tmp_path / "short_overlay.png")


def test_no_short_for_a_topic_that_names_a_prophet():
    ep = _episode([{"t0": 0, "t1": 1, "song": True, "text": "Clap your hands!"}], 500)
    ep.job = {"topic": {"title": "Kindness of Prophet Muhammad (PBUH)", "learn": "mercy"}}
    assert not ep.short_allowed()
    ep.job = {"topic": {"title": "Counting to Ten", "learn": "1 to 10"}}
    assert ep.short_allowed()
    ep.timeline = [{"t0": 0, "t1": 1, "song": True, "text": "Our Prophet smiled, so kind and true!"}]
    assert not ep.short_allowed()


def test_no_topic_or_lesson_names_a_prophet():
    """The owner's rule: no video or Short ever says or shows a Prophet's name."""
    from shorts_worker.kids_studio.episode import PROPHET_WORDS
    root = os.path.join(HERE, "..", "..", "src", "lib", "studio")
    topics = json.load(open(os.path.join(root, "topics.json"), encoding="utf-8"))
    lessons = json.load(open(os.path.join(root, "lessons.json"), encoding="utf-8"))
    bad = [t["no"] for t in topics if PROPHET_WORDS.search(t["title"] + " " + t["learn"])]
    bad += [no for no, lesson in lessons.items() if PROPHET_WORDS.search(json.dumps(lesson, ensure_ascii=False))]
    assert bad == []
    assert PROPHET_WORDS.search("Prophet Musa") and PROPHET_WORDS.search("Eid Milad un Nabi")
    assert not PROPHET_WORDS.search("Quaid-e-Azam Muhammad Ali Jinnah") and not PROPHET_WORDS.search("Allama Muhammad Iqbal")


def test_a_job_that_names_a_prophet_is_refused():
    ep = _episode([], 500)
    ep.job = {"topic": {"title": "Kindness to Animals", "learn": "water"}, "lesson": {"items": [{"card": "Prophet", "lines": []}]}}
    assert ep.names_prophet()
    ep.job = {"topic": {"title": "Kindness to Animals", "learn": "water"}, "lesson": {"items": [{"card": "Water", "lines": []}]}}
    assert not ep.names_prophet()
