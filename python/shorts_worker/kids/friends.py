"""The friends episode. Timing only. It does not render or upload."""

from __future__ import annotations

import json

FPS = 24
MAX_SECONDS = 300

LINES = (
    (0.6, "Bunny wakes up in the sunny garden."),
    (6.2, "Pip flies down beside him."),
    (12.2, "Momo waves a friendly paw."),
    (18.2, "Lulu hops over to say hello."),
    (24.4, "The friends sit together and smile."),
)

BEATS = (
    {"action": "wake", "who": "bunny", "start": 0.0, "end": 6.0},
    {"action": "arrive", "who": "pip", "start": 6.0, "end": 12.0},
    {"action": "wave", "who": "momo", "start": 12.0, "end": 18.0},
    {"action": "hop", "who": "lulu", "start": 18.0, "end": 24.0},
    {"action": "sit", "who": "all", "start": 24.0, "end": 30.0},
)


def chapter_story() -> dict:
    """An original 180-second picnic. It is not a stretched 30-second film."""
    seconds = 180
    beats = (
        {"action": "wake", "who": "bunny", "start": 0.0, "end": 28.0},
        {"action": "arrive", "who": "pip", "start": 28.0, "end": 58.0},
        {"action": "walk", "who": "bunny", "start": 58.0, "end": 92.0},
        {"action": "wave", "who": "momo", "start": 92.0, "end": 124.0},
        {"action": "hop", "who": "lulu", "start": 124.0, "end": 156.0},
        {"action": "sit", "who": "all", "start": 156.0, "end": 180.0},
    )
    lines = (
        {"start": 1.2, "text": "Bunny wakes up in the sunny garden."},
        {"start": 14.0, "text": "He looks at the yellow flower beside the path."},
        {"start": 29.2, "text": "Pip flies down through the bright morning air."},
        {"start": 46.0, "text": "He folds his wings and sits beside Bunny."},
        {"start": 60.5, "text": "Bunny hops along the garden path."},
        {"start": 76.0, "text": "Pip rides along and watches the trees."},
        {"start": 94.0, "text": "Momo walks over from the shady trees."},
        {"start": 110.0, "text": "His paws stay close, and he waves hello."},
        {"start": 126.5, "text": "Lulu hops across the soft green grass."},
        {"start": 144.0, "text": "She lands, steadies her ears, and smiles."},
        {"start": 158.0, "text": "The four friends sit together by the flower."},
        {"start": 170.5, "text": "Bunny smiles, and the garden feels like home."},
    )
    shots = (
        {"start": 0.0, "lens": 32, "camera": [0.08, 7.45, 2.02], "target": [0.0, 0.15, 0.95]},
        {"start": 12.5, "lens": 38, "camera": [0.08, 6.15, 1.78], "target": [0.0, 0.22, 1.15]},
        {"start": 28.0, "lens": 32, "camera": [-0.45, 6.85, 2.28], "target": [-1.2, 0.1, 1.7]},
        {"start": 46.0, "lens": 36, "camera": [0.02, 6.35, 1.84], "target": [-0.28, 0.42, 1.05]},
        {"start": 58.0, "lens": 34, "camera": [2.25, 5.55, 1.7], "target": [0.1, 0.45, 0.9]},
        {"start": 92.0, "lens": 32, "camera": [1.85, 6.75, 1.76], "target": [0.5, 0.5, 0.88]},
        {"start": 124.0, "lens": 26, "camera": [-0.1, 7.9, 2.05], "target": [-0.85, 0.75, 0.72]},
        {"start": 156.0, "lens": 28, "camera": [0.04, 8.3, 2.32], "target": [0.0, 0.55, 0.78]},
    )
    effects = [{"time": 30.4, "kind": "whoosh"}, {"time": 40.5, "kind": "whoosh"}, {"time": 162.2, "kind": "sit"}]
    step = 60.2
    while step < 89.0:
        effects.append({"time": round(step, 3), "kind": "step"})
        step += 0.5
    hop = 126.4
    while hop < 152.0:
        effects.append({"time": round(hop, 3), "kind": "hop"})
        hop += 0.75
    return {
        "id": "picnic-garden-180",
        "module": "kids",
        "title": "The Yellow Flower Picnic",
        "summary": "Bunny wakes in the garden. Pip flies down, they hop the path, Momo waves, Lulu hops over, and the friends sit by the flower.",
        "format": "landscape",
        "width": 1920,
        "height": 1080,
        "fps": FPS,
        "seconds": seconds,
        "frames": FPS * seconds,
        "upload": False,
        "chapter": True,
        "characters": ["bunny", "pip", "momo", "lulu"],
        "environment": {"id": "garden"},
        "beats": [dict(beat) for beat in beats],
        "lines": [dict(line) for line in lines],
        "shots": [dict(shot) for shot in shots],
        "effects": effects,
        "outputName": "picnic-180.mp4",
    }


def meadow_story() -> dict:
    """An original 300-second picnic. Bunny leads. It is not a stretched shorter film."""
    seconds = 300
    beats = (
        {"action": "wake", "who": "bunny", "start": 0.0, "end": 42.0},
        {"action": "arrive", "who": "pip", "start": 42.0, "end": 88.0},
        {"action": "hop", "who": "bunny", "start": 88.0, "end": 140.0},
        {"action": "wave", "who": "momo", "start": 140.0, "end": 206.0},
        {"action": "greet", "who": "lulu", "start": 206.0, "end": 252.0},
        {"action": "sit", "who": "all", "start": 252.0, "end": 300.0},
    )
    lines = (
        {"start": 1.4, "text": "Bunny wakes in the sunny garden and lifts both ears."},
        {"start": 16.0, "text": "He blinks, wiggles his nose, and looks at the yellow flower."},
        {"start": 32.0, "text": "His fluffy tail gives a little wiggle."},
        {"start": 44.0, "text": "Pip flies down through the bright morning air."},
        {"start": 64.0, "text": "Bunny's ears perk up, and Pip folds his wings."},
        {"start": 82.0, "text": "Pip sits close, right beside Bunny's cheek."},
        {"start": 96.0, "text": "Bunny hops along the garden path, one soft bounce at a time."},
        {"start": 118.0, "text": "He takes a quicker hop, and Pip glides along to watch the trees."},
        {"start": 146.0, "text": "Momo walks over from the shady trees."},
        {"start": 170.0, "text": "His paws stay close, and he waves hello."},
        {"start": 192.0, "text": "Bunny tips one ear and waves a short paw back."},
        {"start": 210.0, "text": "Lulu hops across the soft green grass."},
        {"start": 232.0, "text": "She lands, steadies her ears, and smiles."},
        {"start": 256.0, "text": "The four friends sit together by the flower."},
        {"start": 274.0, "text": "Bunny listens, and his ears rest in a gentle curve."},
        {"start": 288.0, "text": "Bunny smiles, and the garden feels like home."},
    )
    shots = (
        {"start": 0.0, "lens": 32, "camera": [0.08, 7.2, 1.72], "target": [0.0, 0.15, 0.72]},
        {"start": 42.0, "lens": 34, "camera": [-0.35, 6.7, 1.85], "target": [-0.4, 0.2, 0.95]},
        {"start": 88.0, "lens": 32, "camera": [0.15, 7.4, 1.8], "target": [0.05, 0.45, 0.7]},
        {"start": 140.0, "lens": 32, "camera": [1.15, 7.1, 1.75], "target": [0.35, 0.4, 0.72]},
        {"start": 206.0, "lens": 26, "camera": [-0.05, 8.0, 1.95], "target": [-0.55, 0.65, 0.62]},
        {"start": 252.0, "lens": 28, "camera": [0.04, 8.15, 2.15], "target": [0.0, 0.5, 0.62]},
    )
    effects = [{"time": 46.5, "kind": "whoosh"}, {"time": 58.0, "kind": "whoosh"}, {"time": 262.0, "kind": "sit"}]
    hop = 90.2
    while hop < 136.0:
        effects.append({"time": round(hop, 3), "kind": "hop"})
        hop += 0.7
    step = 142.2
    while step < 188.0:
        effects.append({"time": round(step, 3), "kind": "step"})
        step += 0.5
    greet = 210.4
    while greet < 246.0:
        effects.append({"time": round(greet, 3), "kind": "hop"})
        greet += 0.75
    return {
        "id": "listening-garden-300",
        "module": "kids",
        "title": "Bunny's Listening Picnic",
        "summary": "Bunny wakes, perks his ears for Pip, hops the path, welcomes Momo and Lulu, and the friends sit by the flower.",
        "format": "landscape",
        "width": 1920,
        "height": 1080,
        "fps": FPS,
        "seconds": seconds,
        "frames": FPS * seconds,
        "upload": False,
        "chapter": True,
        "feature": True,
        "characters": ["bunny", "pip", "momo", "lulu"],
        "environment": {"id": "garden"},
        "beats": [dict(beat) for beat in beats],
        "lines": [dict(line) for line in lines],
        "shots": [dict(shot) for shot in shots],
        "effects": effects,
        "outputName": "bunny-300.mp4",
    }


def friends_episode(seconds: int = 30) -> dict:
    if seconds not in (30, 180, 300):
        raise RuntimeError("Prepared episodes are 30 seconds, 3 minutes, or 5 minutes.")
    if seconds == 180:
        return chapter_story()
    if seconds == 300:
        return meadow_story()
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
        "summary": "Bunny wakes in the garden. Pip flies down, Momo waves, Lulu hops over, and the friends sit together.",
        "format": "landscape",
        "width": 1920,
        "height": 1080,
        "fps": FPS,
        "seconds": seconds,
        "frames": FPS * seconds,
        "upload": False,
        "characters": ["bunny", "pip", "momo", "lulu"],
        "environment": {"id": "garden"},
        "beats": beats,
        "lines": lines,
        "outputName": "friends-garden.mp4",
    }


def _timed_scene_lines(scenes: list, seconds: int) -> list:
    """Speak the desk story across the episode. Extra picnic lines are not added."""
    cursor = 1.0
    lines = []
    for scene in scenes:
        text = str(scene.get("narration") or "").strip()
        if text:
            lines.append({"start": round(min(cursor, max(0.4, seconds - 1)), 3), "text": text})
        cursor += float(scene.get("seconds") or 0)
    return lines


def render_spec(raw: dict) -> dict:
    """Turn a desk package or a friends plan into the scene Blender can render."""
    if raw.get("characters") == ["bunny", "pip", "momo", "lulu"]:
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
            if seconds == 300:
                spec["lines"] = _timed_scene_lines(scenes[:5], seconds)
            else:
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
    if plan.get("characters") != ["bunny", "pip", "momo", "lulu"]:
        raise RuntimeError("The friends episode uses Bunny, Pip, Momo, and Lulu.")
    if (plan.get("environment") or {}).get("id") != "garden":
        raise RuntimeError("The friends episode stays in the garden.")
