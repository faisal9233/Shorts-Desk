"""30-second landscape test plan for Bunny in the garden.

The plan is data only. Blender on the Windows laptop executes
``benny_scene.py``. This module does not render, upload, or create a Short.
"""

from __future__ import annotations

import json
import sys

WIDTH = 1920
HEIGHT = 1080
FPS = 24
SECONDS = 30
OUTPUT_NAME = "bunny-garden-test.mp4"

BUNNY = {
    "id": "bunny",
    "name": "Bunny",
    "kind": "peach rabbit",
    "appearance": "The same peach body, long pink-lined ears, round nose, short paws, and fluffy tail in every episode.",
    "colors": {
        "fur": (0.96, 0.50, 0.38, 1.0),
        "inner_ear": (0.92, 0.34, 0.42, 1.0),
        "eye_white": (0.97, 0.97, 0.95, 1.0),
        "eye": (0.08, 0.08, 0.09, 1.0),
    },
}

GARDEN = {
    "id": "garden",
    "name": "Garden",
    "appearance": "Green ground, a tan path, three trees, two bushes, and one yellow flower.",
    "colors": {
        "ground": (0.34, 0.58, 0.28, 1.0),
        "path": (0.72, 0.58, 0.36, 1.0),
        "bark": (0.45, 0.30, 0.18, 1.0),
        "leaf": (0.22, 0.55, 0.24, 1.0),
        "flower": (0.95, 0.78, 0.18, 1.0),
        "sky": (0.55, 0.78, 0.95, 1.0),
    },
}

SHOTS = (
    {"start": 0.0, "end": 5.0, "action": "idle", "camera": "wide", "emotion": "calm"},
    {"start": 5.0, "end": 15.0, "action": "walk", "camera": "follow", "emotion": "cheerful"},
    {"start": 15.0, "end": 20.0, "action": "wave", "camera": "close", "emotion": "friendly"},
    {"start": 20.0, "end": 25.0, "action": "look", "camera": "close", "emotion": "curious"},
    {"start": 25.0, "end": 30.0, "action": "sit", "camera": "wide", "emotion": "happy"},
)


def bunny_garden_test() -> dict:
    frames = FPS * SECONDS
    return {
        "id": "bunny-garden-30",
        "format": "landscape",
        "width": WIDTH,
        "height": HEIGHT,
        "fps": FPS,
        "seconds": SECONDS,
        "frames": frames,
        "outputName": OUTPUT_NAME,
        "character": BUNNY,
        "environment": GARDEN,
        "shots": [dict(shot) for shot in SHOTS],
        "rendered": False,
        "requiresLaptop": True,
        "audio": "none",
    }


def validate_episode_plan(plan: dict) -> None:
    if plan.get("format") != "landscape":
        raise RuntimeError("The episode test is landscape. A vertical Short was not planned.")
    if plan.get("width") != WIDTH or plan.get("height") != HEIGHT:
        raise RuntimeError("The episode test is 1920 by 1080. A Short frame was not planned.")
    if plan.get("height", 0) > plan.get("width", 0):
        raise RuntimeError("The frame is taller than it is wide. A Short was not planned.")
    if plan.get("fps") != FPS or plan.get("seconds") != SECONDS or plan.get("frames") != FPS * SECONDS:
        raise RuntimeError("The episode test is 30 seconds at 24 frames per second.")
    if plan.get("outputName") != OUTPUT_NAME:
        raise RuntimeError("The test file must be named bunny-garden-test.mp4.")
    character = plan.get("character") or {}
    if character.get("id") != "bunny":
        raise RuntimeError("This test uses the Bunny character.")
    colors = character.get("colors") or {}
    for name in ("fur", "inner_ear", "eye_white", "eye"):
        if name not in colors:
            raise RuntimeError(f"Bunny is missing the {name} color, so the character would not stay consistent.")
    environment = plan.get("environment") or {}
    if environment.get("id") != "garden":
        raise RuntimeError("This test uses the garden environment.")
    shots = plan.get("shots") or []
    if not shots:
        raise RuntimeError("The test has no shots.")
    if abs(float(shots[0]["start"]) - 0.0) > 0.001:
        raise RuntimeError("The first shot does not start at the beginning.")
    if abs(float(shots[-1]["end"]) - float(SECONDS)) > 0.001:
        raise RuntimeError("The last shot does not end at 30 seconds.")
    for earlier, later in zip(shots, shots[1:]):
        if abs(float(earlier["end"]) - float(later["start"])) > 0.001:
            raise RuntimeError("The shots leave a gap or an overlap.")
        if float(later["end"]) <= float(later["start"]):
            raise RuntimeError("A shot has no duration.")
    actions = [shot["action"] for shot in shots]
    if actions != ["idle", "walk", "wave", "look", "sit"]:
        raise RuntimeError("The test must show Bunny idle, walking, waving, looking, and sitting.")


def main() -> int:
    plan = bunny_garden_test()
    validate_episode_plan(plan)
    print(json.dumps(plan))
    return 0


if __name__ == "__main__":
    sys.exit(main())
