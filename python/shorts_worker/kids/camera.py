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
# Measured from studio_assets (root scale applied): half width, lowest and highest point
# above the root, for the whole body and for the head with ears. Pip is relative to his hover height.
BODY = {"bunny": (0.44, 0.0, 1.9), "lulu": (0.37, 0.0, 1.56), "momo": (0.6, 0.0, 1.7), "pip": (0.36, -0.22, 0.45)}
HEAD = {"bunny": (0.38, 0.74, 1.9), "lulu": (0.32, 0.6, 1.56), "momo": (0.52, 1.0, 1.72), "pip": (0.36, -0.22, 0.45)}
TREE_POINT = (0.0, -3.4, 2.4)
LENS = {"wide": 28.0, "two": 36.0, "medium": 40.0, "close": 52.0, "tree": 26.0}
SENSOR_WIDTH = 36.0
ASPECT = 16 / 9
# Shot sizes: how much of the frame height the subjects may fill.
FILL = {"close": 0.72, "medium": 0.7, "two": 0.7}
SIDE_CHOICES = (0.0, -0.4, 0.4, -0.8, 0.8, -1.2, 1.2)
# Pan slides camera and aim together so the subject can sit on a third of the frame.
PAN_CHOICES = (0.0, -0.3, 0.3, -0.6, 0.6)
DISTANCE_CHOICES = (1.0, 0.9, 1.12, 1.26, 1.42)
# A friend who walks or flies into (or out of) the picture joins the framing over this many seconds.
ENTRANCE_SECONDS = 2.0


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


def _extent(boxes) -> tuple[float, float, float, float, float]:
    """Left, right, bottom and top of a group of character boxes, and its mean depth."""
    x0 = min(root[0] - box[0] for _who, root, box in boxes)
    x1 = max(root[0] + box[0] for _who, root, box in boxes)
    z0 = min(root[2] + box[1] for _who, root, box in boxes)
    z1 = max(root[2] + box[2] for _who, root, box in boxes)
    return x0, x1, z0, z1, sum(root[1] for _who, root, _box in boxes) / len(boxes)


class CameraRig:
    """Frames every shot from the characters' real sizes.

    For each shot the rig tries a few sideways offsets and distances once, scores them over the
    whole shot (subjects fully in frame, nobody cut in half at the edge, as little change from the
    plain framing as possible) and keeps the winner for the shot, so the camera never jumps.
    """

    def __init__(self, timeline: dict, motion: Motion | None = None):
        self.timeline = timeline
        self.motion = motion or Motion(timeline)
        self.shots = plan_shots(timeline)
        self._starts = [shot["start"] for shot in self.shots]
        self._choices: dict[int, tuple] = {}
        self._locations: dict[tuple[str, float], tuple[float, float, float]] = {}

    def shot_at(self, t: float) -> dict:
        import bisect

        index = max(0, bisect.bisect_right(self._starts, t) - 1)
        return self.shots[index]

    def _root(self, who: str, t: float, smooth: bool = True) -> tuple[float, float, float] | None:
        """Character root, averaged over a moment so hops do not shake the camera."""
        if who == "tree" or not self.motion.present(who, t):
            return None
        samples = 5 if smooth else 1
        total = [0.0, 0.0, 0.0]
        for step in range(samples):
            x, y, z = self.location(who, max(0.0, t - step * 0.1))
            total[0] += x
            total[1] += y
            total[2] += z if who == "pip" else 0.0
        return (total[0] / samples, total[1] / samples, total[2] / samples)

    def location(self, who: str, t: float) -> tuple[float, float, float]:
        key = (who, round(t, 4))
        found = self._locations.get(key)
        if found is None:
            if len(self._locations) > 200000:
                self._locations.clear()
            found = self._locations[key] = tuple(self.motion.pose(who, t)["location"])
        return found

    def _subject_point(self, who: str, t: float) -> tuple[float, float, float] | None:
        if who == "tree":
            return TREE_POINT
        root = self._root(who, t)
        if root is None:
            return None
        return (root[0], root[1], root[2] + HEAD_HEIGHT.get(who, 1.0))

    @staticmethod
    def _box(kind: str, who: str) -> tuple[float, float, float]:
        if kind == "close":
            return HEAD[who]
        half, low, high = BODY[who]
        if kind == "medium":
            return (half, low + (high - low) * 0.32, high)
        return BODY[who]

    def _resolve(self, shot: dict, t: float) -> tuple[str, list[str]]:
        kind = shot["kind"]
        subjects = [who for who in shot["subjects"] if who == "tree" or self._root(who, t) is not None]
        if kind in ("close", "medium", "two") and not subjects:
            if self._ever_present(shot):
                return kind, []  # they are just walking in or out: frame() holds or waits
            kind = "wide"
        if kind in ("wide", "end") or not subjects:
            scene = self._scene_at(t)
            subjects = [who for who in scene["cast"] if self._root(who, t) is not None]
        return kind, subjects

    def _presence(self, who: str, t: float, shot: dict) -> float:
        """1 for a friend who is in the picture, easing from 0 to 1 over ENTRANCE_SECONDS as they
        arrive and back to 0 as they leave. Time outside the shot counts as present, so a cut
        stays a clean cut."""
        if who == "tree":
            return 1.0
        steps = 10
        nearest = ENTRANCE_SECONDS
        for direction in (-1, 1):
            for k in range(1, steps + 1):
                moment = t + direction * ENTRANCE_SECONDS * k / steps
                if moment < shot["start"] or moment > shot["end"]:
                    break
                if not self.motion.present(who, moment):
                    # Find the moment of arrival or departure precisely, so the framing glides.
                    inside, outside = ENTRANCE_SECONDS * (k - 1) / steps, ENTRANCE_SECONDS * k / steps
                    for _ in range(6):
                        middle = (inside + outside) / 2
                        if self.motion.present(who, t + direction * middle):
                            inside = middle
                        else:
                            outside = middle
                    nearest = min(nearest, inside)
                    break
        return smoothstep(nearest / ENTRANCE_SECONDS)

    def _ever_present(self, shot: dict) -> bool:
        key = ("present", shot["index"], shot["kind"], tuple(shot["subjects"]))
        if key not in self._choices:
            length = max(0.0, shot["end"] - shot["start"])
            moments = [shot["start"] + length * k / 24 for k in range(25)]
            self._choices[key] = any(self.motion.present(who, moment) for who in shot["subjects"] for moment in moments)
        return self._choices[key]

    def _scene_at(self, t: float) -> dict:
        return next((scene for scene in self.timeline["scenes"] if scene["start"] <= t <= scene["end"]), self.timeline["scenes"][-1])

    def _view(self, shot: dict, t: float, side: float, scale: float, pan: float = 0.0) -> dict:
        kind, subjects = self._resolve(shot, t)
        progress = smoothstep((t - shot["start"]) / max(0.5, shot["end"] - shot["start"]))
        if kind == "tree":
            distance = (9.0 - 0.8 * progress) * scale
            drift = (shot["index"] % 3 - 1) * 0.35
            location = (0.4 * drift + side * 0.5, TREE_POINT[1] + distance, 1.1)
            return {"location": location, "target": (0.0, TREE_POINT[1], 2.2), "lens": LENS["tree"], "shot": kind}
        roots = [(who, self._root(who, t)) for who in subjects]
        roots = [(who, root) for who, root in roots if root is not None] or [("bunny", (0.0, 0.0, 0.0))]
        lens = LENS["wide" if kind == "end" else kind]
        tan_h = SENSOR_WIDTH / 2 / lens
        tan_v = tan_h / ASPECT
        boxes = [(who, root, self._box(kind if kind in ("close", "medium") else "two", who if who in BODY else "bunny")) for who, root in roots]
        # Friends arriving or leaving join the framing in proportion to how present they are,
        # most present first, so the group framing changes continuously.
        weights = {who: self._presence(who, t, shot) for who, _root, _box in boxes}
        anchor = max(boxes, key=lambda item: (weights[item[0]], item[0]))
        strongest = max(weights[anchor[0]], 1e-3)
        a0, a1, b0, b1, _ay = _extent([anchor])
        x0, x1, z0, z1 = a0, a1, b0, b1
        depth_sum, share_sum = 0.0, 0.0
        for who, root, box in boxes:
            share = min(1.0, weights[who] / strongest)
            m0, m1, n0, n1, _my = _extent([(who, root, box)])
            # Each friend pulls the framing toward including them, on their own (order-free).
            x0 = min(x0, lerp(a0, min(a0, m0), share))
            x1 = max(x1, lerp(a1, max(a1, m1), share))
            z0 = min(z0, lerp(b0, min(b0, n0), share))
            z1 = max(z1, lerp(b1, max(b1, n1), share))
            depth_sum += root[1] * share
            share_sum += share
        cy = depth_sum / share_sum if share_sum > 0 else anchor[1][1]
        cx = (x0 + x1) / 2
        cz = (z0 + z1) / 2
        depth = max(box[0] for _who, _root, box in boxes)
        if kind in ("close", "medium", "two"):
            fill = FILL[kind]
            need = max((z1 - z0) / 2 / (tan_v * fill), (x1 - x0) / 2 / (tan_h * fill))
            distance = (need + depth) * scale * (1.0 - 0.05 * progress)
            lift = {"close": 0.12, "medium": 0.3, "two": 0.35}[kind]
            location = (cx + side + pan, cy + distance, cz + lift)
            return {"location": location, "target": (cx + pan, cy, cz), "lens": lens, "shot": kind}
        # Wide and end shots: everyone in the scene, feet to ears, with room around them.
        need = max((z1 - z0) / 2 / (tan_v * 0.62), (x1 - x0) / 2 / (tan_h * 0.82))
        distance = max(7.2, need + depth) * scale
        if kind == "end":
            distance *= lerp(1.0, 1.22, progress)
        else:
            distance *= lerp(1.06, 0.97, progress)
        drift = (shot["index"] % 3 - 1) * 0.35
        location = (cx * 0.7 + drift + side, cy + distance, 1.75 + 0.15 * progress)
        return {"location": location, "target": (cx * 0.85, cy - 0.6, 0.7), "lens": lens, "shot": kind}

    def score(self, view: dict, shot: dict, t: float) -> float:
        """Lower is better: subjects cut off or too big, and bystanders cut in half at the edge."""
        kind, subjects = self._resolve(shot, t)
        penalty = 0.0
        for who in self.motion.tracks:
            if not self.motion.present(who, t):
                continue
            root = self.location(who, t)
            if who in subjects and kind != "tree":
                rect = box_on_screen(view, root, self._box(kind if kind in ("close", "medium") else "two", who))
                penalty += 60.0 * (1.0 - visible_fraction(rect, 0.96))
                if rect[3] - rect[2] > 1.84 or rect[1] - rect[0] > 1.84:
                    penalty += 12.0
            else:
                fraction = visible_fraction(box_on_screen(view, root, BODY[who]))
                if 0.03 < fraction < 0.97:
                    penalty += 8.0 * min(fraction, 1.0 - fraction) * 2 + 2.0
        return penalty

    def _options(self, shot: dict) -> list[tuple[dict, float]]:
        """The planned shot, plus a two-shot with a friend standing right beside the subject."""
        options = [(shot, 0.0)]
        if shot["kind"] in ("close", "medium") and len(shot["subjects"]) == 1:
            middle = (shot["start"] + shot["end"]) / 2
            subject = self._root(shot["subjects"][0], middle)
            if subject is not None:
                for who in self.motion.tracks:
                    other = self._root(who, middle)
                    if who != shot["subjects"][0] and other is not None and abs(other[0] - subject[0]) < 2.4:
                        options.append(({**shot, "kind": "two", "subjects": [shot["subjects"][0], who]}, 3.0))
        return options

    def _choose(self, shot: dict) -> tuple[dict, float, float, float]:
        if shot["index"] in self._choices:
            return self._choices[shot["index"]]
        length = max(0.0, shot["end"] - shot["start"])
        count = int(min(8, max(3, length / 1.5)))
        times = [shot["start"] + length * (k + 0.5) / count for k in range(count)]
        prefer = 1.0 if shot["index"] % 2 else -1.0
        best = None
        for option, cost in self._options(shot):
            kind = option["kind"]
            pans = PAN_CHOICES if kind in ("close", "medium", "two") else (0.0,)
            scales = DISTANCE_CHOICES if kind != "wide" else tuple(value for value in DISTANCE_CHOICES if value >= 1.0)
            for scale in scales:
                for side in SIDE_CHOICES:
                    if kind == "close" and side == 0.0:
                        side = 0.55 * prefer  # the gentle three-quarter close-up stays the default
                    for pan in pans:
                        total = sum(self.score(self._view(option, t, side, scale, pan), option, t) for t in times) / count
                        total += cost + 0.6 * abs(side) + 0.8 * abs(pan) + 2.5 * abs(scale - 1.0) + (0.1 if side * prefer < 0 else 0.0)
                        if best is None or total < best[0] - 1e-9:
                            best = (total, option, side, scale, pan)
        self._choices[shot["index"]] = best[1:]
        return self._choices[shot["index"]]

    def framed_shot(self, t: float) -> dict:
        """The shot as it is actually framed (a close-up may have become a two-shot)."""
        option = self._choose(self.shot_at(t))[0]
        kind, subjects = self._resolve(option, t)
        return {**option, "kind": kind, "subjects": subjects}

    def frame(self, t: float) -> dict:
        shot = self.shot_at(t)
        option, side, scale, pan = self._choose(shot)
        return self._view(option, self._framing_moment(option, t), side, scale, pan)

    def _framing_moment(self, shot: dict, t: float) -> float:
        """When nobody is in the picture, frame them where they will appear (or hold where
        they were last) instead of snapping to the middle of the set."""
        if shot["kind"] == "tree" or self._resolve(shot, t)[1]:
            return t
        moment = t
        while moment - 0.1 >= shot["start"]:
            moment -= 0.1
            if self._resolve(shot, moment)[1]:
                return moment
        moment = t
        while moment + 0.1 <= shot["end"]:
            moment += 0.1
            if self._resolve(shot, moment)[1]:
                return moment
        return t


def _basis(location, target):
    fx, fy, fz = (target[0] - location[0], target[1] - location[1], target[2] - location[2])
    length = math.sqrt(fx * fx + fy * fy + fz * fz) or 1.0
    f = (fx / length, fy / length, fz / length)
    rx, ry = f[1], -f[0]  # forward x world-up, the camera has no roll
    rl = math.hypot(rx, ry) or 1.0
    r = (rx / rl, ry / rl, 0.0)
    u = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0])
    return f, r, u


def project(view: dict, point) -> tuple[float, float, float]:
    """Screen position of a world point: x and y run -1..1 across the frame, plus depth."""
    f, r, u = _basis(view["location"], view["target"])
    d = (point[0] - view["location"][0], point[1] - view["location"][1], point[2] - view["location"][2])
    depth = d[0] * f[0] + d[1] * f[1] + d[2] * f[2]
    if depth <= 0.05:
        return (9.0, 9.0, depth)
    tan_h = SENSOR_WIDTH / 2 / view["lens"]
    tan_v = tan_h / ASPECT
    sx = (d[0] * r[0] + d[1] * r[1] + d[2] * r[2]) / depth / tan_h
    sy = (d[0] * u[0] + d[1] * u[1] + d[2] * u[2]) / depth / tan_v
    return (sx, sy, depth)


def box_on_screen(view: dict, centre, box) -> tuple[float, float, float, float]:
    """Screen rectangle (x0, x1, y0, y1) of a character's box at centre (x, y, z of the root)."""
    half, low, high = box
    xs, ys = [], []
    for dx in (-half, half):
        for dy in (-half, half):
            for z in (low, high):
                sx, sy, _depth = project(view, (centre[0] + dx, centre[1] + dy, centre[2] + z))
                xs.append(sx)
                ys.append(sy)
    return (min(xs), max(xs), min(ys), max(ys))


def visible_fraction(rect, margin: float = 1.0) -> float:
    x0, x1, y0, y1 = rect
    area = max(1e-9, (x1 - x0) * (y1 - y0))
    ix = max(0.0, min(x1, margin) - max(x0, -margin))
    iy = max(0.0, min(y1, margin) - max(y0, -margin))
    return ix * iy / area


def aim_rotation(location, target) -> tuple[float, float, float]:
    """Euler XYZ rotation that points a Blender camera (looking down -Z) at target."""
    dx = target[0] - location[0]
    dy = target[1] - location[1]
    dz = target[2] - location[2]
    horizontal = math.hypot(dx, dy)
    pitch = math.atan2(horizontal, -dz)  # 0 looks straight down, pi/2 looks level
    yaw = math.atan2(dy, dx) - math.pi / 2
    return (pitch, 0.0, yaw)


def framing_report(timeline: dict, step: int = 6, rig: CameraRig | None = None) -> dict:
    """Check the whole episode's camera work without rendering a single frame.

    Samples every `step`-th frame and counts subjects whose head or ears leave the frame,
    subjects that overfill it, friends cut in half at the edge, and speaking friends who turn
    more than SPEAKING_TURN away from the camera once the first moment of their line has passed.
    """
    from shorts_worker.kids.motion import SPEAKING_TURN

    rig = rig or CameraRig(timeline)
    motion = rig.motion
    fps = int(timeline["fps"])
    report = {"samples": 0, "subjectCut": 0, "subjectTooBig": 0, "bystanderCut": 0, "speakerTurnedAway": 0, "speakerLines": 0, "shots": len(rig.shots), "problemShots": []}
    problems: dict[int, dict] = {}
    for frame in range(1, int(timeline["frames"]) + 1, step):
        t = (frame - 1) / fps
        view = rig.frame(t)
        shot = rig.framed_shot(t)
        if shot["kind"] in ("tree", "end"):
            continue
        report["samples"] += 1
        for who in motion.tracks:
            if not motion.present(who, t):
                continue
            root = rig.location(who, t)
            issue = None
            if who in shot["subjects"] and rig._presence(who, t, shot) < 1.0:
                continue  # walking or flying into or out of the picture
            if who in shot["subjects"]:
                rect = box_on_screen(view, root, CameraRig._box(shot["kind"] if shot["kind"] in ("close", "medium") else "two", who))
                if visible_fraction(rect) < 0.98:
                    report["subjectCut"] += 1
                    issue = f"{who} cut"
                elif rect[3] - rect[2] > 1.9:
                    report["subjectTooBig"] += 1
                    issue = f"{who} too big"
            else:
                fraction = visible_fraction(box_on_screen(view, root, BODY[who]))
                if 0.05 < fraction < 0.95:
                    report["bystanderCut"] += 1
                    issue = f"{who} at the edge"
            if issue:
                entry = problems.setdefault(shot["index"], {"shot": shot["index"], "kind": shot["kind"], "start": round(shot["start"], 2), "issues": set()})
                entry["issues"].add(issue)
    for scene in timeline["scenes"]:
        for line in scene["lines"]:
            who = line["speaker"]
            if who not in motion.tracks:
                continue
            report["speakerLines"] += 1
            start = line["start"] + 0.4
            if line["end"] <= start:
                continue
            checks = [start + (line["end"] - start) * k / 8 for k in range(9)]
            if any(abs(motion.yaw(who, t)) > SPEAKING_TURN + 0.05 for t in checks):
                report["speakerTurnedAway"] += 1
    report["problemShots"] = [{**entry, "issues": sorted(entry["issues"])} for entry in sorted(problems.values(), key=lambda item: item["shot"])]
    return report
