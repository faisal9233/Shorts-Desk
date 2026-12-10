"""Kids studio checks that run without Blender, Piper, or a GPU."""

from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

np = pytest.importorskip("numpy")

from shorts_worker.kids import pipeline, soundtrack, studio_scene  # noqa: E402
from shorts_worker.kids.camera import CameraRig, aim_rotation, plan_shots  # noqa: E402
from shorts_worker.kids.hindi_voice import find_hindi_models  # noqa: E402
from shorts_worker.kids.motion import Motion  # noqa: E402
from shorts_worker.kids.timeline import build_timeline, check_bounds, subtitle_cues, to_ass, to_srt  # noqa: E402
from shorts_worker.kids.visemes import devanagari_phonemes, schedule  # noqa: E402

FIXTURE = Path(__file__).parent / "fixtures" / "pilot-episode.json"
DEVANAGARI = re.compile(r"[ऀ-ॿ]")
CAST = ("bunny", "pip", "momo", "lulu")


@pytest.fixture(scope="module")
def episode() -> dict:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def timeline(episode) -> dict:
    lines = [line for scene in episode["story"]["scenes"] for line in scene["lines"]]
    # Real clips are measured from Piper; ~12.4 Hindi characters a second is close.
    durations = [max(1.2, len(line["text"]) / 12.4) for line in lines]
    built = build_timeline(episode, durations)
    # narrate() adds mouth shapes from the phonemizer; the script reading stands in here.
    visemes: dict = {}
    for scene in built["scenes"]:
        for line in scene["lines"]:
            if line["speaker"] != "narrator":
                visemes.setdefault(line["speaker"], []).extend(schedule(devanagari_phonemes(line["text"]), line["start"], line["end"] - line["start"], 24))
    built["visemes"] = visemes
    return built


def test_pilot_fixture_is_the_hindi_pilot(episode):
    story = episode["story"]
    assert story["titleHi"] == "नन्हा खरगोश और जादुई पेड़"
    assert story["language"] == "hi"
    assert len(story["scenes"]) == 12
    for scene in story["scenes"]:
        for line in scene["lines"]:
            assert DEVANAGARI.search(line["text"]), line["text"]


def test_timeline_is_contiguous_and_in_bounds(timeline):
    check_bounds(timeline)
    assert 300 <= timeline["seconds"] <= 600
    assert timeline["fps"] == 24 and timeline["width"] == 1920 and timeline["height"] == 1080
    assert timeline["frames"] == round(timeline["seconds"] * 24)
    assert timeline["upload"] is False
    scenes = timeline["scenes"]
    assert scenes[0]["start"] == 0 and scenes[0]["startFrame"] == 1
    assert scenes[-1]["endFrame"] == timeline["frames"]
    for before, after in zip(scenes, scenes[1:]):
        assert after["startFrame"] == before["endFrame"] + 1
        assert abs(after["start"] - before["end"]) < 1e-6
    for scene in scenes:
        for line in scene["lines"]:
            assert scene["start"] <= line["start"] < line["end"] <= scene["end"] + 1e-6


def test_timeline_refuses_padding_a_short_story(episode):
    lines = [line for scene in episode["story"]["scenes"] for line in scene["lines"]]
    short = build_timeline(episode, [0.5] * len(lines))
    with pytest.raises(RuntimeError, match="not padded"):
        check_bounds(short)


def test_subtitles_match_lines_and_are_hindi(timeline):
    lines = [line for scene in timeline["scenes"] for line in scene["lines"]]
    cues = subtitle_cues(timeline)
    assert len(cues) == len(lines)
    srt = to_srt(timeline)
    blocks = [block for block in re.split(r"\n\s*\n", srt.strip()) if block.strip()]
    assert len(blocks) == len(lines)
    assert all(DEVANAGARI.search(block) for block in blocks)
    ass = to_ass(timeline, "Noto Sans Devanagari")
    assert "Noto Sans Devanagari" in ass
    assert "नन्हा खरगोश और जादुई पेड़" in ass
    assert "सीख" in ass


def test_motion_poses_are_finite_and_cast_moves(timeline):
    motion = Motion(timeline)
    seconds = timeline["seconds"]
    moved = {who: set() for who in CAST}
    for step in range(0, int(seconds), 7):
        for who in CAST:
            pose = motion.pose(who, float(step))
            for key in ("yaw", "lean", "roll", "sit", "blink", "smile"):
                assert math.isfinite(float(pose[key])), (who, key)
            x, y, z = pose["location"]
            assert all(math.isfinite(value) for value in (x, y, z))
            assert 0.0 <= pose["blink"] <= 1.0
            if pose["present"]:
                moved[who].add(round(x, 1))
    for who in CAST:
        assert len(moved[who]) > 1, f"{who} never moves"


def test_mouths_move_while_characters_talk(timeline):
    motion = Motion(timeline)
    talking = [line for scene in timeline["scenes"] for line in scene["lines"] if line["speaker"] in CAST]
    assert talking
    line = talking[0]
    openings = [motion.mouth(line["speaker"], line["start"] + offset * 0.04)[2] for offset in range(int((line["end"] - line["start"]) / 0.04))]
    assert max(openings) > min(openings)


def test_tree_glows_only_after_the_friends_help(timeline):
    motion = Motion(timeline)
    revive = next(scene for scene in timeline["scenes"] if scene["id"] == "s10-revive")
    dull = next(scene for scene in timeline["scenes"] if scene["id"] == "s07-dull-tree")
    assert motion.tree_glow(dull["start"] + 1) < 0.2
    assert motion.tree_glow(revive["end"] - 0.5) > 0.9


def test_camera_shots_cover_the_episode(timeline):
    shots = plan_shots(timeline)
    assert shots[0]["start"] == 0
    assert shots[-1]["end"] == pytest.approx(timeline["seconds"])
    assert {shot["kind"] for shot in shots} >= {"wide", "close", "tree"}
    rig = CameraRig(timeline)
    for t in range(0, int(timeline["seconds"]), 11):
        view = rig.frame(float(t))
        assert 20 <= view["lens"] <= 60
        assert view["location"][1] > view["target"][1] - 0.01  # the camera stays in front of the stage


def test_aim_rotation_points_at_the_target():
    pitch, roll, yaw = aim_rotation((0, 10, 0), (0, 0, 0))
    assert pitch == pytest.approx(math.pi / 2)
    assert roll == 0
    assert math.cos(yaw) == pytest.approx(-1.0)
    assert math.sin(yaw) == pytest.approx(0.0, abs=1e-9)
    pitch, _roll, _yaw = aim_rotation((0, 0, 10), (0, 0, 0))
    assert pitch == pytest.approx(0.0)


def test_render_batches_follow_scenes(timeline):
    frames = list(range(1, timeline["frames"] + 1, 5))
    batches = studio_scene.plan_batches(timeline, frames)
    assert sum(len(batch) for _index, batch in batches) == len(frames)
    for index, batch in batches:
        scene = timeline["scenes"][index]
        assert all(scene["startFrame"] <= frame <= scene["endFrame"] for frame in batch)


def test_chunks_never_cross_a_scene_change(timeline):
    chunks = pipeline.chunk_ranges(timeline, [(1, timeline["frames"])], 240)
    assert chunks[0][0] == 1 and chunks[-1][1] == timeline["frames"]
    starts = {scene["startFrame"] for scene in timeline["scenes"]}
    for (start, end), following in zip(chunks, chunks[1:]):
        assert end - start + 1 <= 240
        assert following[0] == end + 1
    for start, end in chunks:
        assert not any(start < cut <= end for cut in starts)


def test_blender_version_parse():
    assert pipeline.parse_blender_version("Blender 5.3.1\n\tbuild date") == (5, 3)
    assert pipeline.parse_blender_version("nothing") is None


def _probe(frames=9745, fps="24/1", width=1920, height=1080, vcodec="h264", acodec="aac", duration=None):
    seconds = duration if duration is not None else frames / 24
    return {
        "streams": [
            {"codec_type": "video", "codec_name": vcodec, "width": width, "height": height, "avg_frame_rate": fps, "nb_read_packets": str(frames), "pix_fmt": "yuv420p", "display_aspect_ratio": "16:9"},
            {"codec_type": "audio", "codec_name": acodec, "duration": str(seconds)},
            {"codec_type": "subtitle", "codec_name": "mov_text"},
        ],
        "format": {"duration": str(seconds)},
    }


def test_probe_checks_pass_for_a_good_episode():
    checks = pipeline.check_probe(_probe(), 9745, 24)
    assert all(check["ok"] for check in checks), [check for check in checks if not check["ok"]]


@pytest.mark.parametrize(
    "probe, failing",
    [
        (_probe(width=1080, height=1920), "1920x1080"),
        (_probe(fps="30/1"), "24 fps"),
        (_probe(vcodec="hevc"), "codec h264"),
        (_probe(acodec="mp3"), "codec aac"),
        (_probe(frames=2400), "length 5-10 minutes"),
    ],
)
def test_probe_checks_catch_problems(probe, failing):
    frames = int(probe["streams"][0]["nb_read_packets"])
    checks = {check["name"]: check["ok"] for check in pipeline.check_probe(probe, frames if failing == "length 5-10 minutes" else 9745, 24)}
    assert checks[failing] is False


def test_subtitle_checks_read_the_srt(tmp_path, timeline):
    (tmp_path / "subtitles.srt").write_text(to_srt(timeline), encoding="utf-8")
    checks = pipeline.check_subtitles(tmp_path, timeline)
    assert all(check["ok"] for check in checks), checks
    (tmp_path / "subtitles.srt").write_text("1\n00:00:01,000 --> 00:00:02,000\nhello\n", encoding="utf-8")
    assert not all(check["ok"] for check in pipeline.check_subtitles(tmp_path, timeline))


def test_status_file_records_stages_and_errors(tmp_path):
    pipeline.set_stage(tmp_path, "narration", "running", "10/79 lines")
    data = pipeline.set_stage(tmp_path, "narration", "failed", "No Hindi voice")
    assert data["error"]["stage"] == "narration"
    data = pipeline.set_stage(tmp_path, "narration", "done", "ok")
    assert "error" not in data
    assert data["upload"] is False
    assert set(data["stages"]) >= {"story", "narration", "render", "validate"}


def test_episode_without_hindi_story_is_refused(tmp_path):
    (tmp_path / "episode.json").write_text(json.dumps({"id": "x", "upload": False}), encoding="utf-8")
    with pytest.raises(pipeline.StudioError, match="no Hindi story"):
        pipeline.load_episode(tmp_path)
    (tmp_path / "episode.json").write_text(json.dumps({"id": "x", "upload": True, "story": {"scenes": [1], "language": "hi"}}), encoding="utf-8")
    with pytest.raises(pipeline.StudioError, match="upload is off"):
        pipeline.load_episode(tmp_path)


def test_cleanup_keeps_frames_until_the_mp4_passes(tmp_path):
    frames = tmp_path / "frames"
    frames.mkdir()
    (frames / "frame_0001.png").write_bytes(b"x" * 2000)
    (tmp_path / "episode.mp4").write_bytes(b"keep")
    assert pipeline.cleanup_frames(tmp_path) == 0
    (tmp_path / "validation.json").write_text(json.dumps({"ok": False}), encoding="utf-8")
    assert pipeline.cleanup_frames(tmp_path) == 0
    (tmp_path / "validation.json").write_text(json.dumps({"ok": True}), encoding="utf-8")
    assert pipeline.cleanup_frames(tmp_path) == 1
    assert (tmp_path / "episode.mp4").read_bytes() == b"keep"


def test_english_voice_is_never_taken_as_hindi(tmp_path, monkeypatch):
    fake = tmp_path / "hi_IN-priyamvada-medium.onnx"
    fake.write_bytes(b"0" * 1_100_000)
    (tmp_path / "hi_IN-priyamvada-medium.onnx.json").write_text(json.dumps({"language": {"code": "en_US"}}), encoding="utf-8")
    monkeypatch.setenv("KIDS_HINDI_FEMALE_MODEL", str(fake))
    assert "female" not in find_hindi_models()
    (tmp_path / "hi_IN-priyamvada-medium.onnx.json").write_text(json.dumps({"language": {"code": "hi_IN"}}), encoding="utf-8")
    assert find_hindi_models()["female"] == fake


def test_devanagari_phonemes_drive_mouths():
    phones = devanagari_phonemes("नमस्ते दोस्तों")
    assert len(phones) >= 6


def test_music_and_effects_are_clean():
    for mood in soundtrack.MOODS:
        piece = soundtrack.music_for_scene(mood, 3.0, seed=7)
        assert piece.shape[0] == int(3.0 * soundtrack.RATE)
        assert np.isfinite(piece).all()
        assert 0 < float(np.max(np.abs(piece))) < 4
    for kind in ("hop", "step", "flap", "chime", "sparkle", "splash", "whoosh"):
        effect = soundtrack.sfx(kind, seed=1)
        assert np.isfinite(effect).all()


def test_movement_effects_follow_the_timeline(timeline):
    events = soundtrack.movement_effects(timeline)
    assert events
    assert all(0 <= event["time"] <= timeline["seconds"] for event in events)
