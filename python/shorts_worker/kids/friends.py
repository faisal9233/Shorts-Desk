"""The friends episode. Timing only. It does not render or upload."""

from __future__ import annotations

import json

FPS = 24
MAX_SECONDS = 300

LINES = (
    (0.6, "Benny wakes up in the sunny garden."),
    (6.2, "Pip flies down beside him."),
    (12.2, "Momo waves a friendly paw."),
    (18.2, "Lulu hops over to say hello."),
    (24.4, "The friends sit together and smile."),
)

BEATS = (
    {"action": "wake", "who": "benny", "start": 0.0, "end": 6.0},
    {"action": "arrive", "who": "pip", "start": 6.0, "end": 12.0},
    {"action": "wave", "who": "momo", "start": 12.0, "end": 18.0},
    {"action": "hop", "who": "lulu", "start": 18.0, "end": 24.0},
    {"action": "sit", "who": "all", "start": 24.0, "end": 30.0},
)


def friends_episode(seconds: int = 30) -> dict:
    if seconds not in (30, 180, 300):
        raise RuntimeError("Prepared episodes are 30 seconds, 3 minutes, or 5 minutes.")
    scale = 1.0 if seconds == 30 else None
    if scale is None:
        beats = []
        hold = 8.0
        anchors = (0.0, 0.16, 0.36, 0.58, 0.8)
        for beat, anchor in zip(BEATS, anchors):
            start = round(anchor * seconds, 3)
            beats.append({**beat, "start": start, "end": round(min(seconds, start + hold), 3)})
    else:
        beats = [dict(beat) for beat in BEATS]
    lines = []
    for index, (start, text) in enumerate(LINES):
        when = start if seconds == 30 else beats[index]["start"] + 0.4
        lines.append({"start": round(when, 3), "text": text})
    return {
        "id": f"friends-garden-{seconds}",
        "module": "kids",
        "title": "Friends on the Garden Path",
        "summary": "Benny wakes in the garden. Pip flies down, Momo waves, Lulu hops over, and the friends sit together.",
        "format": "landscape",
        "width": 1920,
        "height": 1080,
        "fps": FPS,
        "seconds": seconds,
        "frames": FPS * seconds,
        "upload": False,
        "characters": ["benny", "pip", "momo", "lulu"],
        "environment": {"id": "garden"},
        "beats": beats,
        "lines": lines,
        "outputName": "friends-garden.mp4",
    }


def render_spec(raw: dict) -> dict:
    """Turn a desk package or a friends plan into the scene Blender can render."""
    if raw.get("characters") == ["benny", "pip", "momo", "lulu"]:
        validate_friends(raw)
        return raw
    seconds = int(raw.get("seconds") or 0)
    frames = int(raw.get("frames") or 0)
    if seconds > MAX_SECONDS:
        raise RuntimeError("Episodes longer than 5 minutes are not rendered yet. The 3-minute and 5-minute timings are ready.")
    scenes = list(raw.get("scenes") or [])
    if seconds == 2 and frames == 48:
        spec = friends_episode(30)
        spec["previewFrames"] = 48
        if scenes:
            spec["lines"] = [{"start": 0.6, "text": str(scenes[0].get("narration") or spec["lines"][0]["text"])}]
        if raw.get("title"):
            spec["title"] = raw["title"]
        spec["upload"] = False
        return spec
    if seconds in (30, 180, 300) and frames == seconds * FPS:
        spec = friends_episode(seconds)
        if scenes:
            lines = []
            for index, scene in enumerate(scenes[:5]):
                start = spec["lines"][index]["start"]
                lines.append({"start": start, "text": str(scene.get("narration") or spec["lines"][index]["text"])})
            spec["lines"] = lines
        if raw.get("title"):
            spec["title"] = raw["title"]
        spec["upload"] = False
        validate_friends(spec)
        return spec
    raise RuntimeError("The episode package is not a 2-second preview or a 30-second, 3-minute, or 5-minute episode.")


def prepare_folder(folder) -> dict:
    from pathlib import Path

    from shorts_worker.kids.audio import narrate_episode

    folder = Path(folder)
    raw = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
    spec = render_spec(raw)
    (folder / "render-spec.json").write_text(json.dumps(spec), encoding="utf-8")
    report = narrate_episode(spec, folder)
    report["spec"] = "render-spec.json"
    report["upload"] = False
    return report


def validate_friends(plan: dict) -> None:
    if plan.get("upload") is True:
        raise RuntimeError("YouTube upload stays off.")
    if plan.get("format") != "landscape" or plan.get("width") != 1920 or plan.get("height") != 1080:
        raise RuntimeError("The friends episode is 1920 by 1080 landscape.")
    seconds = int(plan.get("seconds") or 0)
    if seconds not in (30, 180, 300) or int(plan.get("frames") or 0) != seconds * FPS or plan.get("fps") != FPS:
        raise RuntimeError("Prepared episodes are 30 seconds, 3 minutes, or 5 minutes at 24 fps.")
    if plan.get("characters") != ["benny", "pip", "momo", "lulu"]:
        raise RuntimeError("The friends episode uses Benny, Pip, Momo, and Lulu.")
    if (plan.get("environment") or {}).get("id") != "garden":
        raise RuntimeError("The friends episode stays in the garden.")
