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
    for no in ("1", "2", "4", "7"):
        lesson = lessons[no]
        job = {"runId": "x", "topic": {"no": int(no), "title": "T", "category": "", "learn": "", "friend": "Bunny the Rabbit"}, "lesson": lesson}
        plan = build_plan(job, poem, fake_measure)
        assert fake_measure(plan.beats) >= MIN_SECONDS
        cards = {b.get("card") for b in plan.beats}
        assert all(item["card"] in cards for item in lesson["items"])
    abc = [b for b in build_plan({"runId": "x", "topic": {"no": 1, "title": "ABC", "friend": "Bunny the Rabbit"}, "lesson": lessons["1"]}, poem, fake_measure).beats if b.get("card")]
    assert abc[0]["card"] == "A a" and any(b["card"] == "Z z" for b in abc)
