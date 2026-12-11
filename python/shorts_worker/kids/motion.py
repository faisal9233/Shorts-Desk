"""Character poses from the timeline, one moment at a time.

`Motion(timeline).pose(who, t)` returns plain numbers (position, facing, squash,
arm and head angles, ears, blink, mouth, brows) that the Blender scene copies onto
the character rig. Keeping the maths here means walking, hopping, gestures, and
expressions can be tested without Blender.
"""

from __future__ import annotations

import bisect
import math


MOUTH_SHAPES = {
    "rest": (1.0, 1.0, 0.18),
    "small": (0.9, 1.0, 0.45),
    "ah": (0.95, 1.0, 1.0),
    "ee": (1.25, 1.0, 0.4),
    "oh": (0.7, 1.0, 0.85),
    "closed": (1.05, 1.0, 0.08),
    "teeth": (1.1, 1.0, 0.3),
}

EMOTION_FACE = {
    # brow_raise, brow_tilt (inner up +), smile (-1 frown .. 1 big smile), ears (0 up .. 1 droop), eye_scale, head_pitch
    "happy": (0.05, 0.0, 0.8, 0.05, 1.0, 0.0),
    "calm": (0.0, 0.0, 0.45, 0.12, 1.0, 0.0),
    "excited": (0.12, 0.0, 1.0, 0.0, 1.08, -0.04),
    "proud": (0.06, -0.1, 0.75, 0.05, 1.0, -0.1),
    "curious": (0.1, 0.05, 0.25, 0.08, 1.06, 0.0),
    "surprised": (0.18, 0.0, 0.0, 0.0, 1.18, -0.05),
    "worried": (0.06, 0.45, -0.25, 0.45, 1.02, 0.06),
    "sad": (-0.02, 0.55, -0.7, 0.85, 0.95, 0.14),
    "scared": (0.16, 0.5, -0.4, 0.7, 1.15, 0.05),
}

HOP_PERIOD = 0.45
# Furthest a speaking friend turns away from the camera (radians, about 50 degrees, so the
# face still reads when the camera itself stands off to one side).
SPEAKING_TURN = 0.87
WALK_STEPS = 2.4
RUN_STEPS = 4.2


def smoothstep(value: float) -> float:
    value = max(0.0, min(1.0, value))
    return value * value * (3 - 2 * value)


def lerp(a: float, b: float, blend: float) -> float:
    return a + (b - a) * blend


def angle_lerp(a: float, b: float, blend: float) -> float:
    diff = (b - a + math.pi) % (2 * math.pi) - math.pi
    return a + diff * blend


def _hash01(*parts) -> float:
    value = 2166136261
    for char in "|".join(str(part) for part in parts):
        value = ((value ^ ord(char)) * 16777619) & 0xFFFFFFFF
    return value / 0xFFFFFFFF


class Motion:
    def __init__(self, timeline: dict):
        self.timeline = timeline
        self.fps = int(timeline["fps"])
        self.tracks = timeline["tracks"]
        self.visemes = {}
        for who, keys in (timeline.get("visemes") or {}).items():
            ordered = sorted(keys, key=lambda item: int(item["frame"]))
            self.visemes[who] = ([int(item["frame"]) for item in ordered], [str(item["shape"]) for item in ordered])
        self.lines = [line for scene in timeline["scenes"] for line in scene["lines"]]
        self._starts = {who: [float(seg["t0"]) for seg in track["segments"]] for who, track in self.tracks.items()}

    # ------------------------------------------------------------ placement

    def segment_at(self, who: str, t: float):
        segments = self.tracks[who]["segments"]
        if not segments:
            return None
        index = bisect.bisect_right(self._starts[who], t) - 1
        return segments[max(0, index)]

    def position(self, who: str, t: float) -> tuple[float, float, str, float]:
        """x, y, current action (or 'idle'), and progress through the move."""
        segment = self.segment_at(who, t)
        if segment is None:
            return 0.0, 0.0, "idle", 0.0
        t0, t1 = float(segment["t0"]), float(segment["t1"])
        fx, fy = segment["from"]
        tx, ty = segment["to"]
        if t >= t1 or t1 <= t0:
            return tx, ty, "idle", 1.0
        raw = (t - t0) / (t1 - t0)
        blend = raw if segment["action"] in ("hop", "fly") else smoothstep(raw) * 0.6 + raw * 0.4
        return lerp(fx, tx, blend), lerp(fy, ty, blend), segment["action"], raw

    def present(self, who: str, t: float) -> bool:
        if who not in self.tracks:
            return False
        if not any(start <= t <= end for start, end in self.tracks[who]["present"]):
            return False
        x, _y, _action, _p = self.position(who, t)
        return abs(x) < 6.2

    def _heading(self, who: str, t: float) -> float | None:
        segment = self.segment_at(who, t)
        if segment is None or not (float(segment["t0"]) <= t < float(segment["t1"])):
            return None
        dx = segment["to"][0] - segment["from"][0]
        dy = segment["to"][1] - segment["from"][1]
        if abs(dx) + abs(dy) < 1e-4:
            return None
        return math.atan2(-dx, dy)

    def look_target(self, who: str, t: float) -> str:
        looks = self.tracks[who]["looks"]
        target = "camera"
        for item in looks:
            if float(item["t"]) <= t:
                target = item["target"]
            else:
                break
        return target

    def _desired_yaw(self, who: str, t: float) -> float:
        heading = self._heading(who, t)
        if heading is not None:
            if self.speaking(who, t):
                # Talking while walking: keep at least a three-quarter view of the face.
                return max(-SPEAKING_TURN, min(SPEAKING_TURN, heading))
            return heading
        target = self.look_target(who, t)
        x, y, _a, _p = self.position(who, t)
        if target in self.tracks and target != who and self.present(target, t):
            tx, ty, _a2, _p2 = self.position(target, t)
        elif target == "tree":
            tx, ty = 0.0, -3.4
        else:
            return 0.0
        yaw = math.atan2(-(tx - x), (ty - y) + 2.2)  # bias toward the camera so faces stay readable
        limit = SPEAKING_TURN if self.speaking(who, t) else 1.05
        return max(-limit, min(limit, yaw))

    def yaw(self, who: str, t: float) -> float:
        samples = [self._desired_yaw(who, t - step * 0.06) for step in range(6)]
        sx = sum(math.sin(value) for value in samples)
        cy = sum(math.cos(value) for value in samples)
        return math.atan2(sx, cy)

    # ------------------------------------------------------------ state

    def emotion(self, who: str, t: float) -> str:
        emotion = "calm"
        for item in self.tracks[who]["emotions"]:
            if float(item["t"]) <= t:
                emotion = item["emotion"]
            else:
                break
        return emotion

    def speaking(self, who: str, t: float) -> bool:
        return any(start <= t <= end for start, end in self.tracks[who]["speaking"])

    def sit_amount(self, who: str, t: float) -> float:
        """0 standing, 1 sitting. A new scene always starts with everyone standing."""
        scene_start = None
        for start, end in self.tracks[who]["present"]:
            if start <= t <= end:
                scene_start = start
        if scene_start is None:
            return 0.0
        amount = 0.0
        for item in self.tracks[who]["sits"]:
            start = float(item["t"])
            if start > t:
                break
            if start < scene_start:
                continue
            blend = smoothstep((t - start) / 0.45)
            amount = blend if item["sit"] else 1.0 - blend
        return amount

    def gesture(self, who: str, t: float) -> tuple[str | None, float]:
        for item in reversed(self.tracks[who]["gestures"]):
            start = float(item["t"])
            if start <= t <= start + float(item["seconds"]):
                return item["kind"], (t - start) / float(item["seconds"])
            if start + float(item["seconds"]) < t - 5:
                break
        return None, 0.0

    def mouth(self, who: str, t: float) -> tuple[float, float, float]:
        if who not in self.visemes:
            return MOUTH_SHAPES["rest"]
        frames, shapes = self.visemes[who]
        frame = t * self.fps + 1
        index = bisect.bisect_right(frames, frame) - 1
        if index < 0:
            return MOUTH_SHAPES["rest"]
        current = MOUTH_SHAPES.get(shapes[index], MOUTH_SHAPES["rest"])
        if index + 1 < len(frames):
            gap = max(1, frames[index + 1] - frames[index])
            blend = smoothstep((frame - frames[index]) / min(gap, 3))
            following = MOUTH_SHAPES.get(shapes[index + 1], MOUTH_SHAPES["rest"])
            if blend > 0.999:
                return following
            return tuple(lerp(a, b, blend * 0.5) for a, b in zip(current, following))
        return current

    def blink(self, who: str, t: float) -> float:
        """0 open, 1 closed. Each friend blinks on their own rhythm."""
        period = 3.2 + _hash01(who, "period") * 1.6
        cycle = math.floor(t / period)
        offset = _hash01(who, cycle) * (period - 0.4)
        local = t - cycle * period - offset
        if 0 <= local <= 0.16:
            return math.sin(local / 0.16 * math.pi)
        return 0.0

    def pose(self, who: str, t: float) -> dict:
        x, y, action, progress = self.position(who, t)
        emotion = self.emotion(who, t)
        brow_raise, brow_tilt, smile, ears, eye_scale, head_pitch = EMOTION_FACE.get(emotion, EMOTION_FACE["calm"])
        sit = self.sit_amount(who, t)
        z = 0.0
        squash = [1.0, 1.0, 1.0]
        lean = 0.0
        roll = 0.0
        arm_l = [0.0, 0.0, 0.0]
        arm_r = [0.0, 0.0, 0.0]
        leg_swing = 0.0
        head = [head_pitch, 0.0, 0.0]
        ear_extra = 0.0
        wing = 0.0
        breathe = 1.0 + 0.015 * math.sin(t * 2 * math.pi * 0.32 + _hash01(who) * 6)
        squash[2] *= breathe
        segment = self.segment_at(who, t)
        elapsed = t - float(segment["t0"]) if segment else 0.0
        if who == "pip":
            hover = 0.95 + 0.06 * math.sin(t * 2 * math.pi * 0.8)
            z = hover
            wing = 0.45 * math.sin(t * 2 * math.pi * 7.0)
            if action == "fly":
                z = hover + 0.65 * math.sin(math.pi * progress)
                wing = 0.85 * math.sin(t * 2 * math.pi * 12.0)
                lean = 0.25
        elif action == "walk":
            phase = elapsed * WALK_STEPS * math.pi
            z = 0.045 * abs(math.sin(phase))
            leg_swing = 0.5 * math.sin(phase)
            arm_l[0] = 0.35 * math.sin(phase)
            arm_r[0] = -0.35 * math.sin(phase)
            roll = 0.05 * math.sin(phase)
        elif action == "run":
            phase = elapsed * RUN_STEPS * math.pi
            z = 0.09 * abs(math.sin(phase))
            leg_swing = 0.9 * math.sin(phase)
            arm_l[0] = 0.8 * math.sin(phase)
            arm_r[0] = -0.8 * math.sin(phase)
            lean = 0.18
            ear_extra = 0.35
        elif action == "hop":
            local = (elapsed % HOP_PERIOD) / HOP_PERIOD
            height = 0.34 if who != "momo" else 0.2
            z = height * 4 * local * (1 - local)
            stretch = 1.0 + 0.16 * math.sin(math.pi * local)
            land = max(0.0, 1.0 - local / 0.12) if local < 0.12 else 0.0
            squash = [1.0 / math.sqrt(stretch) * (1 + 0.12 * land), 1.0 / math.sqrt(stretch) * (1 + 0.12 * land), stretch * (1 - 0.18 * land)]
            ear_extra = 0.5 * math.cos(math.pi * local)
            leg_swing = -0.6 * math.sin(math.pi * local)
            arm_l[0] = arm_r[0] = -0.4 * math.sin(math.pi * local)
        # Gestures on top of the base motion.
        kind, local = self.gesture(who, t)
        if kind:
            env = smoothstep(min(local / 0.18, (1 - local) / 0.18, 1.0))
            if kind == "wave":
                arm_r = [lerp(arm_r[0], -0.2, env), lerp(arm_r[1], -2.5, env), 0.45 * env * math.sin(local * 2 * math.pi * 4)]
            elif kind == "point":
                arm_r = [lerp(arm_r[0], -1.45, env), lerp(arm_r[1], -0.3, env), 0.0]
            elif kind == "cheer":
                arm_l = [0.0, 2.6 * env, 0.0]
                arm_r = [0.0, -2.6 * env, 0.0]
                z += 0.22 * env * abs(math.sin(local * math.pi * 2))
            elif kind == "clap":
                beat = 0.5 + 0.5 * math.sin(local * 2 * math.pi * 3)
                arm_l = [-1.25 * env, 0.0, -0.55 * env * beat]
                arm_r = [-1.25 * env, 0.0, 0.55 * env * beat]
            elif kind == "nod":
                head[0] += 0.28 * env * max(0.0, math.sin(local * 2 * math.pi * 2))
            elif kind == "shake":
                head[2] += 0.38 * env * math.sin(local * 2 * math.pi * 2.5)
            elif kind == "jump":
                if local < 0.2:
                    squash = [1.1, 1.1, 1.0 - 0.25 * smoothstep(local / 0.2)]
                else:
                    air = (local - 0.2) / 0.8
                    z += 0.55 * 4 * air * (1 - air)
                    squash = [0.92, 0.92, 1.15 - 0.15 * air]
                    arm_l = [0.0, 1.8 * math.sin(math.pi * air), 0.0]
                    arm_r = [0.0, -1.8 * math.sin(math.pi * air), 0.0]
                ear_extra -= 0.3
            elif kind == "think":
                arm_r = [lerp(arm_r[0], -2.0, env), lerp(arm_r[1], -0.25, env), 0.7 * env]
                head[1] += 0.16 * env
                head[0] -= 0.08 * env
            elif kind == "bow":
                lean += 0.38 * env
                head[0] += 0.2 * env
        if emotion == "scared":
            roll += 0.02 * math.sin(t * 2 * math.pi * 9)
        if emotion == "curious" and not kind:
            head[1] += 0.14
        speaking = self.speaking(who, t)
        if speaking and not kind:
            head[0] += 0.03 * math.sin(t * 2 * math.pi * 1.7)
            head[2] += 0.04 * math.sin(t * 2 * math.pi * 0.9)
        z -= 0.2 * sit
        return {
            "present": self.present(who, t),
            "location": (x, y, z),
            "yaw": self.yaw(who, t),
            "action": action,
            "lean": lean,
            "roll": roll,
            "squash": tuple(squash),
            "sit": sit,
            "legSwing": leg_swing * (1 - sit),
            "armL": tuple(arm_l),
            "armR": tuple(arm_r),
            "head": tuple(head),
            "ears": max(-0.4, min(1.2, ears + ear_extra)),
            "wing": wing,
            "tail": 0.35 * math.sin(t * 2 * math.pi * (1.6 if emotion in ("happy", "excited") else 0.6)),
            "blink": self.blink(who, t),
            "eyeScale": eye_scale,
            "mouth": self.mouth(who, t) if speaking else MOUTH_SHAPES["rest"],
            "speaking": speaking,
            "smile": smile * (0.55 if speaking else 1.0),
            "browRaise": brow_raise,
            "browTilt": brow_tilt,
            "emotion": emotion,
        }

    def tree_glow(self, t: float) -> float:
        for scene in self.timeline["scenes"]:
            if scene["start"] <= t <= scene["end"] and scene.get("treeGlow"):
                keys = scene["treeGlow"]
                if t <= keys[0][0]:
                    return keys[0][1]
                for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
                    if t0 <= t <= t1:
                        return lerp(v0, v1, smoothstep((t - t0) / max(1e-6, t1 - t0)))
                return keys[-1][1]
        return 0.0

    def tree_pose(self, t: float) -> dict:
        speaking = any(line["speaker"] == "tree" and line["start"] <= t <= line["end"] for line in self.lines)
        return {
            "glow": self.tree_glow(t),
            "mouth": self.mouth("tree", t) if speaking else MOUTH_SHAPES["rest"],
            "blink": self.blink("tree", t),
            "speaking": speaking,
            "sway": 0.015 * math.sin(t * 2 * math.pi * 0.2),
        }
