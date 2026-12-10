"""Shot planning for the kids studio: which shot each line gets, and where the camera is.

Rules, in the style of a gentle picture book:
- every scene opens on a wide establishing shot with a slow push in;
- narration frames the friend it is about, or everyone;
- dialogue cuts to the speaker, with a two-shot every third line;
- very short lines keep the previous shot so the picture does not flicker;
- the end card pulls back slowly.
"""

from __future__ import annotations

import math

from shorts_worker.kids.motion import Motion, lerp, smoothstep

# Eye height above the character root (Pip adds his hover height from the pose).
HEAD_HEIGHT = {"bunny": 1.12, "pip": 0.24, "momo": 1.36, "lulu": 0.92}
TREE_POINT = (0.0, -3.4, 2.4)
LENS = {"wide": 28.0, "two": 36.0, "medium": 40.0, "close": 52.0, "tree": 26.0}


def _shot(kind: str, start: float, end: float, subjects: list[str], index: int) -> dict:
    return {"kind": kind, "start": start, "end": end, "subjects": subjects, "index": index}


def plan_shots(timeline: dict) -> list[dict]:
    shots: list[dict] = []
    dialogue = 0
    for scene in timeline["scenes"]:
        cast = list(scene["cast"])
        scene_shots = [_shot("wide", scene["start"], scene["start"], cast, len(shots))]
        for line in scene["lines"]:
            speaker = line["speaker"]
            focus = line.get("focus")
            seconds = line["end"] - line["start"]
            previous = scene_shots[-1]
            if seconds < 1.6 and previous["kind"] != "wide":
                continue
            if speaker == "tree" or focus == "tree":
                kind, subjects = "tree", ["tree"]
            elif speaker == "narrator":
                if focus in cast:
                    kind, subjects = "medium", [focus]
                else:
                    kind, subjects = "wide", cast
            else:
                dialogue += 1
                look = line.get("look")
                if dialogue % 3 == 0 and look in cast and look != speaker:
                    kind, subjects = "two", [speaker, look]
                elif seconds > 2.4:
                    kind, subjects = "close", [speaker]
                else:
                    kind, subjects = "medium", [speaker]
            if line.get("moves") and kind in ("close", "medium"):
                kind, subjects = "wide", cast
            cut = max(scene["start"], line["start"] - 0.15)
            if previous["kind"] == kind and previous["subjects"] == subjects:
                continue
            scene_shots.append(_shot(kind, cut, cut, subjects, len(shots) + len(scene_shots)))
        if scene["index"] == len(timeline["scenes"]) - 1:
            scene_shots.append(_shot("end", timeline["endCard"]["start"], timeline["endCard"]["start"], cast, len(shots) + len(scene_shots)))
        shots.extend(scene_shots)
    for current, following in zip(shots, shots[1:]):
        current["end"] = following["start"]
    shots[-1]["end"] = float(timeline["seconds"])
    return shots


class CameraRig:
    def __init__(self, timeline: dict, motion: Motion | None = None):
        self.timeline = timeline
        self.motion = motion or Motion(timeline)
        self.shots = plan_shots(timeline)
        self._starts = [shot["start"] for shot in self.shots]

    def shot_at(self, t: float) -> dict:
        import bisect

        index = max(0, bisect.bisect_right(self._starts, t) - 1)
        return self.shots[index]

    def _subject_point(self, who: str, t: float) -> tuple[float, float, float] | None:
        if who == "tree":
            return TREE_POINT
        if not self.motion.present(who, t):
            return None
        total = [0.0, 0.0, 0.0]
        samples = 5
        for step in range(samples):
            pose = self.motion.pose(who, max(0.0, t - step * 0.1))
            x, y, z = pose["location"]
            total[0] += x
            total[1] += y
            total[2] += z if who == "pip" else 0.0
        return (total[0] / samples, total[1] / samples, total[2] / samples + HEAD_HEIGHT.get(who, 1.0))

    def frame(self, t: float) -> dict:
        shot = self.shot_at(t)
        kind = shot["kind"]
        points = [point for point in (self._subject_point(who, t) for who in shot["subjects"]) if point]
        if not points:
            scene = next((scene for scene in self.timeline["scenes"] if scene["start"] <= t <= scene["end"]), self.timeline["scenes"][-1])
            points = [point for point in (self._subject_point(who, t) for who in scene["cast"]) if point] or [(0.0, 0.0, 0.8)]
            if kind in ("close", "medium", "two"):
                kind = "wide"
        xs = [point[0] for point in points]
        cx = (min(xs) + max(xs)) / 2
        cy = sum(point[1] for point in points) / len(points)
        cz = sum(point[2] for point in points) / len(points)
        span = max(xs) - min(xs)
        progress = smoothstep((t - shot["start"]) / max(0.5, shot["end"] - shot["start"]))
        drift = (shot["index"] % 3 - 1) * 0.35
        if kind == "tree":
            distance = 9.0 - 0.8 * progress
            location = (0.4 * drift, TREE_POINT[1] + distance, 1.1)
            target = (0.0, TREE_POINT[1], 2.2)
            lens = LENS["tree"]
        elif kind == "close":
            distance = 3.2 - 0.25 * progress
            side = 0.55 * (1 if shot["index"] % 2 else -1)
            location = (cx + side, cy + distance, cz + 0.12)
            target = (cx, cy, cz + 0.02)
            lens = LENS["close"]
        elif kind in ("medium", "two"):
            distance = (4.8 if kind == "medium" else 5.2 + span * 0.8) - 0.3 * progress
            location = (cx + drift, cy + distance, cz + 0.3)
            target = (cx, cy, cz - 0.1)
            lens = LENS[kind]
        else:
            distance = max(7.2, span * 1.35 + 4.8)
            if kind == "end":
                distance *= lerp(1.0, 1.22, progress)
            else:
                distance *= lerp(1.06, 0.97, progress)
            location = (cx * 0.7 + drift, cy + distance, 1.75 + 0.15 * progress)
            target = (cx * 0.85, cy - 0.6, 0.7)
            lens = LENS["wide"]
        return {"location": location, "target": target, "lens": lens, "shot": kind}


def aim_rotation(location, target) -> tuple[float, float, float]:
    """Euler XYZ rotation that points a Blender camera (looking down -Z) at target."""
    dx = target[0] - location[0]
    dy = target[1] - location[1]
    dz = target[2] - location[2]
    horizontal = math.hypot(dx, dy)
    pitch = math.atan2(horizontal, -dz)  # 0 looks straight down, pi/2 looks level
    yaw = math.atan2(dy, dx) - math.pi / 2
    return (pitch, 0.0, yaw)
