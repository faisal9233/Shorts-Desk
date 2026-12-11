"""Production-readiness checks: camera framing, speakers facing the audience, voice licences,
and the Windows preflight helpers. None of these render anything."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from shorts_worker.kids import hindi_voice, pipeline, preflight  # noqa: E402
from shorts_worker.kids.camera import BODY, HEAD, CameraRig, box_on_screen, framing_report, project, visible_fraction  # noqa: E402
from shorts_worker.kids.motion import SPEAKING_TURN, Motion  # noqa: E402


@pytest.fixture(scope="module")
def timeline(tmp_path_factory) -> dict:
    folder = tmp_path_factory.mktemp("sample")
    preflight.sample_timeline(folder)
    return json.loads((folder / "timeline.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def rig(timeline) -> CameraRig:
    return CameraRig(timeline)


def test_projection_centres_the_target():
    view = {"location": (1.0, 6.0, 1.5), "target": (0.2, 0.0, 1.0), "lens": 40.0}
    x, y, depth = project(view, view["target"])
    assert abs(x) < 1e-9 and abs(y) < 1e-9 and depth > 0
    # The camera looks toward -Y, so world -X is on the right of the picture.
    right, _y, _d = project(view, (-3.0, 0.0, 1.0))
    assert right > 0
    assert visible_fraction((-0.5, 0.5, -0.5, 0.5)) == pytest.approx(1.0)
    assert visible_fraction((0.5, 1.5, -0.5, 0.5)) == pytest.approx(0.5)


def test_whole_episode_framing_is_clean(timeline, rig):
    report = framing_report(timeline, rig=rig)
    samples = report["samples"]
    assert samples > 1000
    assert report["speakerTurnedAway"] == 0
    assert report["subjectCut"] <= samples * 0.02
    assert report["subjectTooBig"] <= samples * 0.02
    assert report["bystanderCut"] <= samples * 0.05


def test_close_ups_keep_ears_and_heads_in_frame(timeline, rig):
    checked = 0
    for shot in rig.shots:
        option = rig._choose(shot)[0]
        if option["kind"] != "close" or shot["end"] - shot["start"] < 1.0:
            continue
        t = (shot["start"] + shot["end"]) / 2
        who = option["subjects"][0]
        rect = box_on_screen(rig.frame(t), rig.location(who, t), HEAD[who])
        assert visible_fraction(rect) > 0.97, (shot["index"], who)
        checked += 1
    assert checked >= 5


def test_camera_never_jumps_within_a_shot(timeline, rig):
    """Friends walking or flying in and out, or a subject leaving, must not make the camera
    snap: frame to frame it moves at most 0.2 m (4.8 m/s) inside a shot."""
    for shot in rig.shots:
        frames = int((shot["end"] - shot["start"]) * 24) - 1
        previous = None
        for k in range(max(0, frames)):
            view = rig.frame(shot["start"] + (k + 0.5) / 24)
            if previous is not None:
                jump = math.dist(view["location"], previous)
                assert jump < 0.2, (shot["index"], k, jump)
            previous = view["location"]


def test_speakers_turn_toward_the_audience_while_walking(timeline):
    motion = Motion(timeline)
    for scene in timeline["scenes"]:
        for line in scene["lines"]:
            who = line["speaker"]
            if who not in motion.tracks or line["end"] - line["start"] < 1.0:
                continue
            t = (line["start"] + line["end"]) / 2
            assert abs(motion.yaw(who, t)) <= SPEAKING_TURN + 0.05


def test_character_boxes_cover_every_friend():
    assert set(BODY) == set(HEAD) == {"bunny", "lulu", "momo", "pip"}
    for who, (half, low, high) in HEAD.items():
        assert half > 0 and high > low
        assert high <= BODY[who][2] + 0.05


def test_non_commercial_voices_are_recorded_as_such():
    for name in ("hi_IN-priyamvada-medium", "hi_IN-pratham-medium", "hi_IN-rohan-medium.onnx"):
        assert hindi_voice.voice_license(name)["commercial"] is False
    assert hindi_voice.voice_license("someone-elses-voice.onnx")["commercial"] is False


def test_monetized_mode_blocks_non_commercial_voices(monkeypatch):
    nc = {"engine": "piper", "language": "hi", "models": {"female": "hi_IN-priyamvada-medium.onnx", "male": "hi_IN-pratham-medium.onnx"}}
    monkeypatch.delenv("KIDS_COMMERCIAL_USE", raising=False)
    relaxed = pipeline.check_voice_license(nc)
    assert relaxed["ok"] and "not for a monetized channel" in relaxed["detail"]
    monkeypatch.setenv("KIDS_COMMERCIAL_USE", "1")
    assert pipeline.check_voice_license(nc)["ok"] is False
    assert pipeline.check_voice_license({"engine": "espeak", "language": "hi", "models": {}})["ok"] is True


def test_plan_voices_refuses_non_commercial_voices_in_monetized_mode(monkeypatch, tmp_path):
    model = tmp_path / "hi_IN-priyamvada-medium.onnx"
    model.write_bytes(b"0")
    monkeypatch.setattr(hindi_voice, "find_hindi_models", lambda: {"female": model, "male": model})
    monkeypatch.setattr(hindi_voice, "_piper_module_available", lambda: True)
    monkeypatch.setattr(hindi_voice, "find_espeak", lambda: None)
    monkeypatch.setattr(hindi_voice, "find_kokoro", lambda: {})
    monkeypatch.delenv("KIDS_HINDI_ENGINE", raising=False)
    monkeypatch.setenv("KIDS_COMMERCIAL_USE", "1")
    with pytest.raises(RuntimeError, match="not cleared for commercial use"):
        hindi_voice.plan_voices()
    monkeypatch.setenv("KIDS_COMMERCIAL_USE", "0")
    plan = hindi_voice.plan_voices()
    assert plan.engine == "piper" and plan.commercial_use is False
    assert plan.describe()["commercialUse"] is False


def test_preflight_sample_and_estimate(tmp_path):
    info = preflight.sample_timeline(tmp_path)
    assert info["frames"] > 9000 and info["sampleFrames"]
    assert all(1 <= frame <= info["frames"] for frame in info["sampleFrames"])
    frames = tmp_path / "frames" / "f1"
    frames.mkdir(parents=True)
    for k in range(3):
        (frames / f"frame_{k + 1:04d}.png").write_bytes(b"x" * 2_000_000)
    result = preflight.estimate(tmp_path, tmp_path / "frames", 30.0)
    assert result["ok"] and result["secondsPerFrame"] == 10.0
    assert result["estimatedHours"] == pytest.approx(10.0 * info["frames"] / 3600 * 1.05, rel=0.01)
    assert result["framesGb"] == pytest.approx(2_000_000 * info["frames"] / 1e9, rel=0.01)


# ---------------------------------------------------------------- Kokoro Hindi voice

def _fake_kokoro(folder: Path, monkeypatch, good: bool = True) -> Path:
    """Kokoro files of the right size; the checksum is faked so no 92 MB file is needed."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "model_quantized.onnx").write_bytes(b"0")
    for name in hindi_voice.KOKORO_VOICES:
        (folder / f"{name}.bin").write_bytes(b"0")
    monkeypatch.setattr(hindi_voice, "_verified", lambda path, size, sha: good and path.is_file())
    monkeypatch.setattr(hindi_voice, "_kokoro_module_available", lambda: True)
    monkeypatch.setenv("KIDS_KOKORO_DIR", str(folder))
    return folder


def test_kokoro_is_preferred_and_cleared_for_commercial_use(monkeypatch, tmp_path):
    _fake_kokoro(tmp_path / "kokoro", monkeypatch)
    monkeypatch.delenv("KIDS_HINDI_ENGINE", raising=False)
    monkeypatch.setenv("KIDS_COMMERCIAL_USE", "1")
    plan = hindi_voice.plan_voices()
    assert plan.engine == "kokoro" and plan.commercial_use
    described = plan.describe()
    assert described["models"]["model"] == hindi_voice.KOKORO_ID
    assert set(described["models"].values()) == {hindi_voice.KOKORO_ID, *(f"kokoro-{name}" for name in hindi_voice.KOKORO_VOICES)}
    assert pipeline.check_voice_license(described)["ok"] is True
    assert pipeline.check_voice_license({**described, "engine": "kokoro"})["name"] == "voice licence allows monetized use"


def test_kokoro_files_that_fail_the_checksum_are_not_used(monkeypatch, tmp_path):
    _fake_kokoro(tmp_path / "kokoro", monkeypatch, good=False)
    monkeypatch.setattr(hindi_voice, "find_hindi_models", lambda: {})
    monkeypatch.setattr(hindi_voice, "find_espeak", lambda: None)
    monkeypatch.delenv("KIDS_COMMERCIAL_USE", raising=False)
    assert hindi_voice.find_kokoro() == {}
    monkeypatch.setenv("KIDS_HINDI_ENGINE", "kokoro")
    with pytest.raises(RuntimeError, match="published checksums"):
        hindi_voice.plan_voices()


def test_piper_can_still_be_chosen_over_kokoro(monkeypatch, tmp_path):
    _fake_kokoro(tmp_path / "kokoro", monkeypatch)
    model = tmp_path / "hi_IN-priyamvada-medium.onnx"
    model.write_bytes(b"0")
    monkeypatch.setattr(hindi_voice, "find_hindi_models", lambda: {"female": model, "male": model})
    monkeypatch.setattr(hindi_voice, "_piper_module_available", lambda: True)
    monkeypatch.delenv("KIDS_COMMERCIAL_USE", raising=False)
    monkeypatch.setenv("KIDS_HINDI_ENGINE", "piper")
    assert hindi_voice.plan_voices().engine == "piper"


def test_every_speaker_has_a_kokoro_voice():
    for who, settings in hindi_voice.SPEAKERS.items():
        assert settings["kokoro"] in hindi_voice.KOKORO_VOICES, who
    assert hindi_voice.SPEAKERS["narrator"]["kokoro"].startswith("hf_")
    assert hindi_voice.SPEAKERS["lulu"]["kokoro"].startswith("hf_")
    assert all(hindi_voice.SPEAKERS[who]["kokoro"].startswith("hm_") for who in ("bunny", "pip", "momo", "tree"))
    for size, sha in [*hindi_voice.KOKORO_MODELS.values(), *hindi_voice.KOKORO_VOICES.values()]:
        assert size > 0 and len(sha) == 64


def test_kokoro_text_keeps_hindi_sentence_breaks():
    assert hindi_voice.kokoro_text("कोई बात नहीं। मैं थैले में गाजरें रख लेता हूँ।") == "कोई बात नहीं. मैं थैले में गाजरें रख लेता हूँ."
    assert "॥" not in hindi_voice.kokoro_text("सब खुश थे॥")


def test_kokoro_levelling_targets_loudness_under_the_ceiling():
    np = pytest.importorskip("numpy")
    rate = 24000
    t = np.arange(rate) / rate
    quiet = 0.05 * np.sin(2 * np.pi * 220 * t)
    levelled = hindi_voice.level_kokoro(quiet)
    rms_db = 20 * np.log10(np.sqrt(np.mean(levelled ** 2)))
    assert abs(rms_db - hindi_voice.KOKORO_TARGET_RMS_DB) < 0.2
    spiky = np.zeros(rate, dtype=np.float32)
    spiky[100] = 1.04  # a peak over full scale, like hf_alpha can produce
    spiky[200:2200] = 0.01
    assert float(np.max(np.abs(hindi_voice.level_kokoro(spiky)))) <= hindi_voice.KOKORO_CEILING + 1e-6
    assert hindi_voice.level_kokoro(np.zeros(10)).tolist() == [0.0] * 10


@pytest.mark.skipif(not hindi_voice.find_kokoro() or not hindi_voice._kokoro_module_available(), reason="Kokoro model or kokoro-onnx not installed here")
def test_kokoro_really_speaks_hindi(tmp_path):
    np = pytest.importorskip("numpy")
    import wave

    plan = hindi_voice.VoicePlan("kokoro", hindi_voice.find_kokoro(), None, None, hindi_voice.KOKORO_LICENSE, "")
    raw = tmp_path / "raw.wav"
    hindi_voice.synthesize_raw(plan, "bunny", "सुप्रभात, प्यारे बगीचे! आज कितनी सुहानी धूप है!", raw)
    with wave.open(str(raw)) as handle:
        rate = handle.getframerate()
        pcm = np.frombuffer(handle.readframes(handle.getnframes()), dtype="<i2").astype(np.float32) / 32768
    assert rate == 24000 and 2.0 < len(pcm) / rate < 6.0
    assert float(np.max(np.abs(pcm))) <= hindi_voice.KOKORO_CEILING + 0.01
    phones = hindi_voice.phonemes(plan, "नमस्ते दोस्तों।", "narrator")
    assert len(phones) >= 6 and any(char in phones for char in "əaːn")


# ---------------------------------------------------------------- studio voice and look

def test_voice_chain_keeps_formants_for_small_characters():
    with_rb = hindi_voice.voice_filters("pip", 24000, rubberband=True)
    joined = ",".join(with_rb)
    assert "rubberband=" in joined and "formant=preserved" in joined
    # half the shift (in octaves) comes from the tract, half from formant-preserving pitch
    tract = float(next(f for f in with_rb if f.startswith("atempo=")).split("=")[1])
    assert abs(1 / tract - hindi_voice.SPEAKERS["pip"]["pitch"] ** 0.5) < 1e-3
    for step in ("highpass=", "deesser", "acompressor", "alimiter"):
        assert step in joined
    plain = ",".join(hindi_voice.voice_filters("pip", 24000, rubberband=False))
    assert "rubberband" not in plain and f"asetrate={int(24000 * hindi_voice.SPEAKERS['pip']['pitch'])}" in plain
    assert "asetrate" not in ",".join(hindi_voice.voice_filters("narrator", 24000, rubberband=True))
    assert "aecho" in ",".join(hindi_voice.voice_filters("tree", 24000, rubberband=True))


def test_every_line_ends_at_the_same_level(tmp_path):
    np = pytest.importorskip("numpy")
    import wave

    rate = 44100
    t = np.arange(rate * 2) / rate
    levels = []
    for name, amp in (("quiet", 0.02), ("loud", 0.6)):
        sig = amp * np.sin(2 * np.pi * 200 * t) * (t < 1.5)  # speech, then a pause
        path = tmp_path / f"{name}.wav"
        with wave.open(str(path), "wb") as handle:
            handle.setnchannels(1)
            handle.setsampwidth(2)
            handle.setframerate(rate)
            handle.writeframes((sig * 32767).astype("<i2").tobytes())
        hindi_voice.match_level(path)
        with wave.open(str(path)) as handle:
            pcm = np.frombuffer(handle.readframes(handle.getnframes()), "<i2").astype(float) / 32768
        speech = pcm[: int(rate * 1.5)]
        levels.append(20 * np.log10(np.sqrt(np.mean(speech ** 2))))
        assert np.abs(pcm).max() <= hindi_voice.VOICE_CEILING + 1e-3
    assert abs(levels[0] - levels[1]) < 0.3
    assert abs(levels[0] - hindi_voice.VOICE_TARGET_DB) < 0.5


def test_emotions_change_the_pace_but_stay_natural():
    pace = hindi_voice.EMOTION_PACE
    assert pace["sad"] < pace["calm"] == 1.0 < pace["excited"]
    assert all(0.85 <= value <= 1.1 for value in pace.values())


def test_studio_quality_is_known_everywhere():
    from shorts_worker.kids import studio_scene

    assert "studio" in pipeline.QUALITIES and "studio" in pipeline.BYTES_PER_FRAME
    percent, samples = studio_scene.QUALITY["studio"]
    assert studio_scene.QUALITY["draft"][0] < percent < studio_scene.QUALITY["final"][0]
    assert set(studio_scene.APERTURE) >= {"close", "medium", "two", "wide", "tree", "end"}
