"""Garden friends. One PNG range at a time. Nothing is uploaded.

Bunny, Pip, Momo, and Lulu are built from the reusable asset library. Bunny's
mouth keys come from visemes.json beside the frame folder when that file exists.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

_PACKAGE_ROOT = Path(__file__).resolve().parents[2]
if str(_PACKAGE_ROOT) not in sys.path:
    sys.path.insert(0, str(_PACKAGE_ROOT))

from shorts_worker.kids.assets import LULU_START, MOMO_START, MOUTH, PIP_START, build_bunny, build_garden, build_lulu, build_momo, build_pip
from shorts_worker.kids.friends import render_spec
from shorts_worker.kids.jobs import write_progress
from shorts_worker.kids.resume import completed_frames, protected_frames

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None
    Vector = None


def say(message: str) -> None:
    print(message, flush=True)


def parse_arguments(argv: list[str]) -> tuple[Path, int, int, dict, Path | None]:
    raw = argv[argv.index("--") + 1 :] if "--" in argv else []
    values: dict[str, str] = {}
    cursor = 0
    while cursor < len(raw):
        key = raw[cursor]
        if cursor + 1 >= len(raw) or not key.startswith("--"):
            raise SystemExit("Blender needs --spec, --frames-dir, --start, and --end.")
        values[key] = raw[cursor + 1]
        cursor += 2
    if not {"--spec", "--frames-dir", "--start", "--end"} <= set(values):
        raise SystemExit("Blender needs --spec, --frames-dir, --start, and --end.")
    frames_dir = Path(values["--frames-dir"])
    start = int(values["--start"])
    end = int(values["--end"])
    plan = render_spec(json.loads(Path(values["--spec"]).read_text(encoding="utf-8")))
    limit = int(plan.get("previewFrames") or plan["frames"])
    if start < 1 or end > limit or end < start:
        raise SystemExit(f"Refusing frames {start} to {end}. The range must stay inside 1 to {limit}.")
    frames_dir.mkdir(parents=True, exist_ok=True)
    viseme_path = Path(values["--visemes"]) if values.get("--visemes") else frames_dir.parent / "visemes.json"
    return frames_dir, start, end, plan, viseme_path if viseme_path.is_file() else None


def clear_scene() -> None:
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)


def use_eevee(scene: bpy.types.Scene) -> str:
    choices = [item.identifier for item in scene.render.bl_rna.properties["engine"].enum_items]
    for name in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        if name in choices:
            scene.render.engine = name
            return name
    raise SystemExit("Blender has no real-time 3D engine. No picture was rendered.")


def ease(obj: bpy.types.Object) -> None:
    for curve in animation_curves(obj):
        for point in curve.keyframe_points:
            point.interpolation = "BEZIER"
            point.handle_left_type = "AUTO_CLAMPED"
            point.handle_right_type = "AUTO_CLAMPED"


def key_location(obj: bpy.types.Object, frame: int, location: tuple[float, float, float]) -> None:
    bpy.context.scene.frame_set(frame)
    obj.location = location
    obj.keyframe_insert("location", frame=frame)


def key_rotation(obj: bpy.types.Object, frame: int, rotation: tuple[float, float, float]) -> None:
    bpy.context.scene.frame_set(frame)
    obj.rotation_euler = rotation
    obj.keyframe_insert("rotation_euler", frame=frame)


def key_scale(obj: bpy.types.Object, frame: int, scale: tuple[float, float, float]) -> None:
    bpy.context.scene.frame_set(frame)
    obj.scale = scale
    obj.keyframe_insert("scale", frame=frame)


def aim(obj: bpy.types.Object, target: tuple[float, float, float]) -> None:
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def frame_of(seconds: float, fps: int, total: int) -> int:
    return min(total, max(1, int(round(float(seconds) * fps)) + 1))


def beat_map(plan: dict) -> dict:
    return {str(beat["action"]): beat for beat in plan["beats"]}


def animation_curves(obj: bpy.types.ID):
    animation = getattr(obj, "animation_data", None)
    action = animation.action if animation else None
    if action is None:
        return []
    slot = getattr(animation, "action_slot", None)
    try:
        if slot is not None and action.layers:
            return list(action.layers[0].strips[0].channelbag(slot).fcurves)
    except (AttributeError, IndexError, RuntimeError):
        pass
    curves = getattr(action, "fcurves", None)
    if curves:
        return list(curves)
    try:
        return list(action.layers[0].strips[0].channelbag(action.slots[0]).fcurves)
    except (AttributeError, IndexError, RuntimeError):
        return []


def force_interpolation(obj: bpy.types.Object, mode: str) -> None:
    for curve in animation_curves(obj):
        for point in curve.keyframe_points:
            point.interpolation = mode


def lerp(start: tuple[float, float, float], end: tuple[float, float, float], blend: float) -> tuple[float, float, float]:
    blend = max(0.0, min(1.0, blend))
    return tuple(a + (b - a) * blend for a, b in zip(start, end))


def animate_chapter(cast: dict, visemes: list[dict], plan: dict) -> None:
    """Six scenes for the 3-minute picnic. Wings, paws, and ears stay parented."""
    fps = int(plan["fps"])
    total = int(plan["frames"])
    beats = beat_map(plan)
    bunny = cast["bunny"]["root"]
    head = cast["bunny"]["head"]
    mouth = cast["bunny"]["mouth"]
    bunny_ears = cast["bunny"]["ears"]
    pip = cast["pip"]["root"]
    momo = cast["momo"]["root"]
    paws = cast["momo"].get("paws") or (cast["momo"]["paw"],)
    lulu = cast["lulu"]["root"]
    ears = cast["lulu"]["ears"]
    walk = beats["walk"]
    arrive = beats["arrive"]
    wave = beats["wave"]
    hop = beats["hop"]
    sit = beats["sit"]
    bunny_end = (0.0, 0.72, 0.0)
    key_location(bunny, 1, (0.0, 0.0, 0.0))
    key_location(bunny, frame_of(14.0, fps, total), (0.0, 0.0, 0.04))
    key_location(bunny, frame_of(walk["start"], fps, total), (0.0, 0.0, 0.0))
    walk_start = frame_of(walk["start"], fps, total)
    walk_end = frame_of(float(walk["start"]) + 30.0, fps, total)
    span = max(1, walk_end - walk_start)
    for frame in range(walk_start, walk_end + 1, 8):
        blend = (frame - walk_start) / span
        lift = 0.035 if ((frame - walk_start) // 8) % 2 == 0 else 0.0
        key_location(bunny, frame, (0.0, bunny_end[1] * blend, lift))
    key_location(bunny, frame_of(sit["start"], fps, total), bunny_end)
    key_location(bunny, frame_of(float(sit["start"]) + 2.0, fps, total), (bunny_end[0], bunny_end[1], -0.2))
    key_location(bunny, total, (bunny_end[0], bunny_end[1], -0.2))
    force_interpolation(bunny, "LINEAR")
    key_rotation(head, 1, (0.06, 0.0, 0.0))
    key_rotation(head, frame_of(14.0, fps, total), (-0.04, 0.0, 0.08))
    key_rotation(head, frame_of(arrive["start"], fps, total), (0.0, 0.0, 0.0))
    key_rotation(head, frame_of(38.0, fps, total), (0.02, 0.0, 0.34))
    key_rotation(head, frame_of(wave["start"], fps, total), (0.0, 0.0, 0.0))
    key_rotation(head, frame_of(108.0, fps, total), (-0.02, 0.0, -0.3))
    key_rotation(head, frame_of(hop["start"], fps, total), (0.0, 0.0, 0.0))
    key_rotation(head, frame_of(136.0, fps, total), (0.02, 0.0, 0.26))
    key_rotation(head, total, (0.0, 0.0, 0.0))
    key_rotation(bunny_ears, 1, (0.2, 0.0, 0.0))
    key_rotation(bunny_ears, frame_of(arrive["start"], fps, total), (-0.35, 0.0, 0.0))
    key_rotation(bunny_ears, frame_of(float(arrive["start"]) + 18.0, fps, total), (0.05, 0.0, 0.0))
    key_rotation(bunny_ears, frame_of(wave["start"], fps, total), (0.15, 0.0, 0.0))
    key_rotation(bunny_ears, frame_of(hop["start"], fps, total), (-0.2, 0.0, 0.0))
    key_rotation(bunny_ears, total, (0.35, 0.0, 0.0))
    ease(bunny_ears)
    blink_lids(cast["bunny"]["lids"], total)
    key_scale(mouth, 1, MOUTH["rest"])
    for item in visemes:
        frame = min(total, max(1, int(item["frame"])))
        key_scale(mouth, frame, MOUTH.get(str(item["shape"]), MOUTH["rest"]))
    if not visemes:
        key_scale(mouth, min(40, total), MOUTH["ah"])
        key_scale(mouth, min(70, total), MOUTH["rest"])
    shoulder = (-0.52, 0.22, 0.78)
    flown = (-0.52, 0.38, 0.7)
    arrive_start = frame_of(arrive["start"], fps, total)
    land = frame_of(48.0, fps, total)
    key_location(pip, 1, PIP_START)
    key_location(pip, arrive_start, PIP_START)
    key_location(pip, frame_of(38.0, fps, total), (-2.4, -0.15, 2.15))
    key_location(pip, land, flown)
    key_location(pip, walk_start, (shoulder[0], shoulder[1], shoulder[2]))
    key_location(pip, walk_end, (shoulder[0], shoulder[1] + bunny_end[1], shoulder[2]))
    key_location(pip, frame_of(float(sit["start"]) + 2.0, fps, total), (shoulder[0], shoulder[1] + bunny_end[1], 0.9))
    key_location(pip, total, (shoulder[0], shoulder[1] + bunny_end[1], 0.88))
    for wing in cast["pip"]["wings"]:
        key_rotation(wing, 1, (0.0, 0.22, 0.0))
        key_rotation(wing, arrive_start, (0.0, 0.22, 0.0))
        key_scale(wing, 1, (0.9, 1.2, 0.48))
        key_scale(wing, arrive_start, (0.9, 1.2, 0.48))
        key_scale(wing, min(total, arrive_start + 8), (1.0, 1.0, 1.0))
        key_scale(wing, land, (0.9, 1.2, 0.48))
        key_scale(wing, total, (0.9, 1.2, 0.48))
    for offset, frame in enumerate(range(arrive_start, land + 1, 5)):
        for index, wing in enumerate(cast["pip"]["wings"]):
            direction = 1.0 if index == 0 else -1.0
            flap = direction * (0.34 if offset % 2 == 0 else -0.08)
            key_rotation(wing, frame, (0.0, flap, 0.0))
    for wing in cast["pip"]["wings"]:
        key_rotation(wing, land, (0.0, 0.22, 0.0))
        key_rotation(wing, total, (0.0, 0.22, 0.0))
        force_interpolation(wing, "LINEAR")
    momo_end = (1.42, 0.78, 0.0)
    wave_start = frame_of(wave["start"], fps, total)
    wave_done = frame_of(float(wave["start"]) + 26.0, fps, total)
    key_location(momo, 1, MOMO_START)
    key_location(momo, wave_start, MOMO_START)
    momo_span = max(1, wave_done - wave_start)
    step_stop = frame_of(106.0, fps, total)
    for frame in range(wave_start, wave_done + 1, 8):
        blend = (frame - wave_start) / momo_span
        lift = 0.03 if ((frame - wave_start) // 8) % 2 == 0 else 0.0
        key_location(momo, frame, lerp(MOMO_START, momo_end, blend)[:2] + (lift,))
        if frame <= step_stop:
            for index, paw in enumerate(paws):
                swing = 0.28 if ((frame - wave_start) // 8 + index) % 2 == 0 else -0.22
                key_rotation(paw, frame, (swing, 0.0, 0.0))
    key_location(momo, frame_of(sit["start"], fps, total), momo_end)
    key_location(momo, frame_of(float(sit["start"]) + 2.0, fps, total), (momo_end[0], momo_end[1], -0.08))
    key_location(momo, total, (momo_end[0], momo_end[1], -0.08))
    raised = (0.35, -1.25, 0.2)
    for paw in paws:
        key_rotation(paw, frame_of(108.0, fps, total), (0.0, 0.0, 0.0))
    key_rotation(paws[-1], frame_of(110.5, fps, total), raised)
    key_rotation(paws[-1], frame_of(118.0, fps, total), raised)
    key_rotation(paws[-1], frame_of(122.0, fps, total), (0.0, 0.0, 0.0))
    for paw in paws:
        key_rotation(paw, total, (0.0, 0.0, 0.0))
        force_interpolation(paw, "LINEAR")
    force_interpolation(momo, "LINEAR")
    hop_start = frame_of(hop["start"], fps, total)
    hop_end = frame_of(150.0, fps, total)
    lulu_from = (-3.5, 1.45, 0.0)
    lulu_end = (-1.62, 0.95, 0.0)
    key_location(lulu, 1, lulu_from)
    key_location(lulu, hop_start, lulu_from)
    key_scale(lulu, hop_start, (1.0, 1.0, 1.0))
    hop_span = max(1, hop_end - hop_start)
    hop_length = 18
    frame = hop_start
    while frame < hop_end:
        land_frame = min(hop_end, frame + hop_length)
        apex = min(hop_end, frame + hop_length // 2)
        start_blend = (frame - hop_start) / hop_span
        end_blend = (land_frame - hop_start) / hop_span
        start_pos = lerp(lulu_from, lulu_end, start_blend)
        end_pos = lerp(lulu_from, lulu_end, end_blend)
        mid = lerp(start_pos, end_pos, 0.5)
        key_location(lulu, frame, (start_pos[0], start_pos[1], 0.0))
        key_location(lulu, apex, (mid[0], mid[1], 0.72))
        key_location(lulu, land_frame, (end_pos[0], end_pos[1], 0.0))
        key_scale(lulu, apex, (0.9, 0.9, 1.22))
        key_scale(lulu, land_frame, (1.16, 1.16, 0.7))
        settle = min(total, land_frame + 4)
        key_scale(lulu, settle, (1.0, 1.0, 1.0))
        key_rotation(ears, apex, (0.28, 0.0, 0.0))
        key_rotation(ears, land_frame, (0.0, 0.0, 0.0))
        frame = land_frame
    key_location(lulu, frame_of(sit["start"], fps, total), lulu_end)
    key_location(lulu, frame_of(float(sit["start"]) + 2.0, fps, total), (lulu_end[0], lulu_end[1], -0.05))
    key_location(lulu, total, (lulu_end[0], lulu_end[1], -0.05))
    key_scale(lulu, total, (1.0, 1.0, 1.0))
    force_interpolation(lulu, "LINEAR")
    for obj in (head, mouth, pip):
        ease(obj)
    force_interpolation(ears, "LINEAR")


def blink_lids(lids, total: int) -> None:
    opened = (1.15, 0.22, 0.2)
    closed = (1.3, 0.55, 2.5)
    for lid in lids:
        key_scale(lid, 1, opened)
    frame = 56
    while frame < total - 6:
        for lid in lids:
            key_scale(lid, frame, opened)
            key_scale(lid, min(total, frame + 2), closed)
            key_scale(lid, min(total, frame + 5), opened)
        frame += 84
    for lid in lids:
        force_interpolation(lid, "LINEAR")


def hop_along(obj, start_frame: int, end_frame: int, start_pos, end_pos, apex: float, step: int, total: int) -> None:
    span = max(1, end_frame - start_frame)
    frame = start_frame
    key_location(obj, start_frame, start_pos)
    key_scale(obj, start_frame, (1.0, 1.0, 1.0))
    while frame < end_frame:
        land = min(end_frame, frame + step)
        crest = min(end_frame, frame + max(1, step // 2))
        start_blend = (frame - start_frame) / span
        end_blend = (land - start_frame) / span
        begin = lerp(start_pos, end_pos, start_blend)
        finish = lerp(start_pos, end_pos, end_blend)
        mid = lerp(begin, finish, 0.5)
        key_location(obj, frame, (begin[0], begin[1], 0.0))
        key_location(obj, crest, (mid[0], mid[1], apex))
        key_location(obj, land, (finish[0], finish[1], 0.0))
        key_scale(obj, crest, (0.94, 0.94, 1.14))
        key_scale(obj, land, (1.1, 1.1, 0.76))
        key_scale(obj, min(total, land + 3), (1.0, 1.0, 1.0))
        frame = land
    force_interpolation(obj, "LINEAR")


def animate_feature(cast: dict, visemes: list[dict], plan: dict) -> None:
    """Five-minute picnic. Bunny hops, listens, and sits with Pip, Momo, and Lulu."""
    fps = int(plan["fps"])
    total = int(plan["frames"])
    beats = beat_map(plan)
    bunny = cast["bunny"]["root"]
    head = cast["bunny"]["head"]
    mouth = cast["bunny"]["mouth"]
    ears = cast["bunny"]["ears"]
    tail = cast["bunny"]["tail"]
    paws = cast["bunny"]["paws"]
    pip = cast["pip"]["root"]
    momo = cast["momo"]["root"]
    momo_paws = cast["momo"].get("paws") or (cast["momo"]["paw"],)
    lulu = cast["lulu"]["root"]
    lulu_ears = cast["lulu"]["ears"]
    arrive = beats["arrive"]
    hop = beats["hop"]
    wave = beats["wave"]
    greet = beats["greet"]
    sit = beats["sit"]
    home = (0.0, 0.82, 0.0)
    hop_start = frame_of(hop["start"], fps, total)
    hop_mid = frame_of(118.0, fps, total)
    hop_end = frame_of(hop["end"], fps, total)
    mid_home = (0.0, home[1] * 0.55, 0.0)
    hop_along(bunny, hop_start, hop_mid, (0.0, 0.0, 0.0), mid_home, 0.32, 16, total)
    hop_along(bunny, hop_mid, hop_end, mid_home, home, 0.5, 8, total)
    key_location(bunny, 1, (0.0, 0.0, 0.0))
    key_location(bunny, hop_start, (0.0, 0.0, 0.0))
    key_location(bunny, frame_of(sit["start"], fps, total), home)
    key_location(bunny, frame_of(float(sit["start"]) + 3.0, fps, total), (home[0], home[1], -0.26))
    key_location(bunny, total, (home[0], home[1], -0.26))
    force_interpolation(bunny, "LINEAR")
    key_rotation(head, 1, (0.08, 0.0, 0.0))
    key_rotation(head, frame_of(16.0, fps, total), (-0.06, 0.0, 0.05))
    key_rotation(head, frame_of(arrive["start"], fps, total), (0.0, 0.0, 0.28))
    key_rotation(head, frame_of(wave["start"], fps, total), (0.0, 0.0, -0.22))
    key_rotation(head, frame_of(greet["start"], fps, total), (0.0, 0.0, 0.2))
    key_rotation(head, frame_of(sit["start"], fps, total), (0.12, 0.0, 0.0))
    key_rotation(head, total, (0.04, 0.0, 0.0))
    ease(head)
    key_rotation(ears, 1, (0.45, 0.0, 0.0))
    key_rotation(ears, frame_of(12.0, fps, total), (-0.15, 0.0, 0.0))
    key_rotation(ears, frame_of(arrive["start"], fps, total), (-0.55, 0.0, 0.0))
    key_rotation(ears, frame_of(float(arrive["end"]) - 6.0, fps, total), (0.05, 0.0, 0.0))
    key_rotation(ears, frame_of(wave["start"], fps, total), (0.2, 0.0, 0.0))
    key_rotation(ears, frame_of(192.0, fps, total), (0.15, 0.0, 0.35))
    key_rotation(ears, frame_of(greet["start"], fps, total), (-0.25, 0.0, 0.0))
    key_rotation(ears, frame_of(274.0, fps, total), (0.55, 0.0, 0.0))
    key_rotation(ears, total, (0.4, 0.0, 0.0))
    ease(ears)
    blink_lids(cast["bunny"]["lids"], total)
    for frame in range(1, total + 1, 16):
        wag = 0.35 if (frame // 16) % 2 == 0 else -0.35
        key_rotation(tail, frame, (0.1, 0.0, wag))
    force_interpolation(tail, "LINEAR")
    for frame in range(hop_start, hop_end + 1, 14):
        for index, paw in enumerate(paws):
            swing = 0.45 if ((frame // 14) + index) % 2 == 0 else -0.2
            key_rotation(paw, frame, (swing, 0.0, 0.0))
    key_rotation(paws[1], frame_of(192.0, fps, total), (-0.9, 0.2, 0.4))
    key_rotation(paws[1], frame_of(204.0, fps, total), (0.0, 0.0, 0.0))
    for paw in paws:
        key_rotation(paw, total, (0.0, 0.0, 0.0))
        force_interpolation(paw, "LINEAR")
    key_scale(mouth, 1, MOUTH["rest"])
    for item in visemes:
        frame = min(total, max(1, int(item["frame"])))
        key_scale(mouth, frame, MOUTH.get(str(item["shape"]), MOUTH["rest"]))
    if not visemes:
        key_scale(mouth, min(40, total), MOUTH["ah"])
        key_scale(mouth, min(70, total), MOUTH["rest"])
    beside = (-0.5, 0.28, 0.72)
    arrive_start = frame_of(arrive["start"], fps, total)
    land = frame_of(float(arrive["start"]) + 22.0, fps, total)
    key_location(pip, 1, PIP_START)
    key_location(pip, arrive_start, (1.55, 1.7, 2.25))
    key_location(pip, frame_of(float(arrive["start"]) + 10.0, fps, total), (0.2, 0.5, 1.25))
    key_location(pip, land, beside)
    key_location(pip, frame_of(hop["end"], fps, total), (beside[0], beside[1] + home[1], beside[2]))
    key_location(pip, total, (beside[0], beside[1] + home[1], 0.62))
    for wing in cast["pip"]["wings"]:
        key_rotation(wing, 1, (0.0, 0.22, 0.0))
        key_rotation(wing, arrive_start, (0.0, 0.22, 0.0))
        key_scale(wing, 1, (0.9, 1.2, 0.48))
        key_scale(wing, arrive_start, (0.9, 1.2, 0.48))
        key_scale(wing, min(total, arrive_start + 8), (1.0, 1.0, 1.0))
        key_scale(wing, land, (0.9, 1.2, 0.48))
        key_scale(wing, total, (0.9, 1.2, 0.48))
    for offset, frame in enumerate(range(arrive_start, land + 1, 5)):
        for index, wing in enumerate(cast["pip"]["wings"]):
            direction = 1.0 if index == 0 else -1.0
            flap = direction * (0.34 if offset % 2 == 0 else -0.08)
            key_rotation(wing, frame, (0.0, flap, 0.0))
    for wing in cast["pip"]["wings"]:
        key_rotation(wing, land, (0.0, 0.22, 0.0))
        key_rotation(wing, total, (0.0, 0.22, 0.0))
        force_interpolation(wing, "LINEAR")
    momo_end = (1.15, 0.7, 0.0)
    wave_start = frame_of(wave["start"], fps, total)
    wave_done = frame_of(float(wave["start"]) + 48.0, fps, total)
    key_location(momo, 1, MOMO_START)
    key_location(momo, wave_start, MOMO_START)
    momo_span = max(1, wave_done - wave_start)
    step_stop = frame_of(float(wave["start"]) + 28.0, fps, total)
    for frame in range(wave_start, wave_done + 1, 8):
        blend = (frame - wave_start) / momo_span
        lift = 0.03 if ((frame - wave_start) // 8) % 2 == 0 else 0.0
        key_location(momo, frame, lerp(MOMO_START, momo_end, blend)[:2] + (lift,))
        if frame <= step_stop:
            for index, paw in enumerate(momo_paws):
                swing = 0.28 if ((frame - wave_start) // 8 + index) % 2 == 0 else -0.22
                key_rotation(paw, frame, (swing, 0.0, 0.0))
    key_location(momo, frame_of(sit["start"], fps, total), momo_end)
    key_location(momo, frame_of(float(sit["start"]) + 3.0, fps, total), (momo_end[0], momo_end[1], -0.12))
    key_location(momo, total, (momo_end[0], momo_end[1], -0.12))
    raised = (2.2, 0.0, 0.4)
    key_rotation(momo_paws[0], frame_of(170.0, fps, total), raised)
    key_rotation(momo_paws[0], frame_of(186.0, fps, total), raised)
    key_rotation(momo_paws[0], frame_of(198.0, fps, total), (0.0, 0.0, 0.0))
    key_scale(momo_paws[0], frame_of(168.0, fps, total), (1.0, 1.0, 1.0))
    key_scale(momo_paws[0], frame_of(170.0, fps, total), (1.15, 1.15, 1.7))
    key_scale(momo_paws[0], frame_of(186.0, fps, total), (1.15, 1.15, 1.7))
    key_scale(momo_paws[0], frame_of(198.0, fps, total), (1.0, 1.0, 1.0))
    for paw in momo_paws:
        key_rotation(paw, total, (0.0, 0.0, 0.0))
        force_interpolation(paw, "LINEAR")
    force_interpolation(momo, "LINEAR")
    greet_start = frame_of(greet["start"], fps, total)
    greet_end = frame_of(float(greet["start"]) + 36.0, fps, total)
    lulu_from = (-2.15, 1.05, 0.0)
    lulu_end = (-1.2, 0.78, 0.0)
    hop_along(lulu, greet_start, greet_end, lulu_from, lulu_end, 0.72, 16, total)
    key_location(lulu, 1, LULU_START)
    key_location(lulu, greet_start - 1, LULU_START)
    key_location(lulu, greet_start, lulu_from)
    key_location(lulu, frame_of(sit["start"], fps, total), lulu_end)
    key_location(lulu, total, (lulu_end[0], lulu_end[1], -0.08))
    force_interpolation(lulu, "LINEAR")
    key_rotation(lulu_ears, greet_start, (0.0, 0.0, 0.0))
    key_rotation(lulu_ears, greet_start + 8, (0.28, 0.0, 0.0))
    key_rotation(lulu_ears, greet_end, (0.0, 0.0, 0.0))
    force_interpolation(lulu_ears, "LINEAR")
    ease(pip)


def animate(cast: dict, visemes: list[dict], plan: dict) -> None:
    if plan.get("feature"):
        animate_feature(cast, visemes, plan)
        return
    if plan.get("chapter"):
        animate_chapter(cast, visemes, plan)
        return
    fps = int(plan["fps"])
    total = int(plan["frames"])
    beats = beat_map(plan)
    wake = beats["wake"]
    arrive = beats["arrive"]
    wave = beats["wave"]
    hop = beats["hop"]
    sit = beats["sit"]
    bunny = cast["bunny"]["root"]
    head = cast["bunny"]["head"]
    mouth = cast["bunny"]["mouth"]
    bunny_ears = cast["bunny"]["ears"]
    pip = cast["pip"]["root"]
    momo = cast["momo"]["root"]
    paw = cast["momo"]["paw"]
    lulu = cast["lulu"]["root"]
    ears = cast["lulu"]["ears"]
    wake_mid = frame_of((float(wake["start"]) + float(wake["end"])) / 2, fps, total)
    sit_start = frame_of(sit["start"], fps, total)
    sit_down = frame_of(float(sit["start"]) + 1.2, fps, total)
    key_location(bunny, 1, (0.0, 0.0, 0.0))
    key_location(bunny, wake_mid, (0.0, 0.0, 0.045))
    key_location(bunny, frame_of(wake["end"], fps, total), (0.0, 0.02, 0.0))
    key_location(bunny, sit_start, (0.0, 0.08, 0.0))
    key_location(bunny, sit_down, (0.0, 0.08, -0.22))
    key_location(bunny, total, (0.0, 0.08, -0.22))
    key_rotation(head, 1, (0.08, 0.0, 0.0))
    key_rotation(head, frame_of(arrive["start"], fps, total), (0.02, 0.0, 0.0))
    key_rotation(head, frame_of((float(arrive["start"]) + float(arrive["end"])) / 2, fps, total), (0.0, 0.0, 0.38))
    key_rotation(head, frame_of((float(wave["start"]) + float(wave["end"])) / 2, fps, total), (-0.02, 0.0, -0.32))
    key_rotation(head, frame_of((float(hop["start"]) + float(hop["end"])) / 2, fps, total), (0.02, 0.0, 0.28))
    key_rotation(head, total, (0.0, 0.0, 0.0))
    key_rotation(bunny_ears, 1, (0.25, 0.0, 0.0))
    key_rotation(bunny_ears, frame_of(arrive["start"], fps, total), (-0.4, 0.0, 0.0))
    key_rotation(bunny_ears, frame_of(wave["end"], fps, total), (0.1, 0.0, 0.0))
    key_rotation(bunny_ears, total, (0.4, 0.0, 0.0))
    ease(bunny_ears)
    blink_lids(cast["bunny"]["lids"], total)
    if visemes:
        key_scale(mouth, 1, MOUTH["rest"])
        for item in visemes:
            frame = min(total, max(1, int(item["frame"])))
            key_scale(mouth, frame, MOUTH.get(str(item["shape"]), MOUTH["rest"]))
    else:
        key_scale(mouth, 1, MOUTH["rest"])
        key_scale(mouth, min(40, total), MOUTH["ah"])
        key_scale(mouth, min(70, total), MOUTH["rest"])
    pip_land = (-0.5, 0.4, 0.72)
    arrive_start = frame_of(arrive["start"], fps, total)
    arrive_end = frame_of(arrive["end"], fps, total)
    key_location(pip, 1, PIP_START)
    key_location(pip, arrive_start, PIP_START)
    key_location(pip, arrive_end, pip_land)
    key_location(pip, frame_of(float(sit["start"]) + 1.2, fps, total), (pip_land[0], pip_land[1], 0.92))
    key_location(pip, total, (pip_land[0], pip_land[1], 0.9))
    for wing in cast["pip"]["wings"]:
        key_rotation(wing, 1, (0.0, 0.15, 0.0))
        key_rotation(wing, arrive_start, (0.0, 0.15, 0.0))
    for frame in range(arrive_start, min(total, arrive_end) + 1, 6):
        flap = 0.45 if ((frame - arrive_start) // 6) % 2 == 0 else -0.2
        for wing in cast["pip"]["wings"]:
            key_rotation(wing, frame, (0.0, flap, 0.0))
    for wing in cast["pip"]["wings"]:
        key_rotation(wing, arrive_end, (0.0, 0.1, 0.0))
    momo_end = (1.45, 0.32, 0.0)
    wave_start = frame_of(wave["start"], fps, total)
    wave_end = frame_of(wave["end"], fps, total)
    key_location(momo, 1, MOMO_START)
    key_location(momo, wave_start, MOMO_START)
    key_location(momo, wave_end, momo_end)
    key_location(momo, sit_down, (momo_end[0], momo_end[1], -0.08))
    key_location(momo, total, (momo_end[0], momo_end[1], -0.08))
    key_rotation(paw, wave_start, (0.0, 0.0, 0.0))
    key_rotation(paw, frame_of((float(wave["start"]) + float(wave["end"])) / 2, fps, total), (-0.95, 0.05, 0.2))
    key_rotation(paw, wave_end, (0.0, 0.0, 0.0))
    hop_start = frame_of(hop["start"], fps, total)
    hop_end = frame_of(hop["end"], fps, total)
    lulu_end = (-1.7, 0.7, 0.0)
    key_location(lulu, 1, LULU_START)
    key_location(lulu, hop_start, LULU_START)
    span = max(1, hop_end - hop_start)
    step_index = 0
    for frame in range(hop_start, hop_end + 1, 12):
        blend = (frame - hop_start) / span
        height = 0.18 if step_index % 2 else 0.0
        key_location(
            lulu,
            frame,
            (
                LULU_START[0] + (lulu_end[0] - LULU_START[0]) * blend,
                LULU_START[1] + (lulu_end[1] - LULU_START[1]) * blend,
                height,
            ),
        )
        step_index += 1
    key_location(lulu, hop_end, lulu_end)
    key_location(lulu, sit_down, (lulu_end[0], lulu_end[1], -0.05))
    key_location(lulu, total, (lulu_end[0], lulu_end[1], -0.05))
    key_rotation(ears, hop_start, (0.0, 0.0, 0.0))
    key_rotation(ears, frame_of((float(hop["start"]) + float(hop["end"])) / 2, fps, total), (0.12, 0.0, 0.0))
    key_rotation(ears, hop_end, (0.0, 0.0, 0.0))
    for obj in (bunny, head, mouth, pip, momo, paw, lulu, ears):
        ease(obj)


def load_visemes(path: Path | None) -> list[dict]:
    if path is None:
        return []
    payload = json.loads(path.read_text(encoding="utf-8"))
    return list(payload.get("keys") or [])


def build(frames_dir: Path, start: int, end: int, plan: dict, visemes_file: Path | None) -> None:
    if bpy is None or Vector is None:
        raise SystemExit("The friends scene runs inside Blender. No picture was rendered.")
    kept = protected_frames(frames_dir, start, end)
    if kept:
        raise SystemExit(f"Finished frames are already in {start}-{end}. They were not replaced.")
    total = int(plan["frames"])
    episode = frames_dir.parent
    done = len(completed_frames(frames_dir, total))
    write_progress(episode, done, total, "rendering")

    def remember(_scene, *_rest) -> None:
        current = int(getattr(bpy.context.scene, "frame_current", done))
        write_progress(episode, max(done, current), total, "rendering")

    if remember not in bpy.app.handlers.render_write:
        bpy.app.handlers.render_write.append(remember)
    say("Friends episode: building Bunny, Pip, Momo, Lulu, and the garden")
    clear_scene()
    scene = bpy.context.scene
    engine = use_eevee(scene)
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.render.fps_base = 1
    scene.frame_start = start
    scene.frame_end = end
    try:
        scene.view_settings.view_transform = "AgX"
    except (TypeError, AttributeError):
        pass
    eevee = getattr(scene, "eevee", None)
    if eevee is not None and hasattr(eevee, "taa_render_samples"):
        eevee.taa_render_samples = 8
    if eevee is not None and hasattr(eevee, "use_shadows"):
        eevee.use_shadows = True
    if eevee is not None and hasattr(eevee, "use_raytracing"):
        eevee.use_raytracing = False
    world = bpy.data.worlds.new("GardenSky")
    scene.world = world
    background = world.node_tree.nodes.get("Background") if world.node_tree else None
    if background is not None:
        background.inputs[0].default_value = (0.55, 0.78, 0.95, 1.0)
        background.inputs[1].default_value = 0.55
    build_garden()
    cast = {"bunny": build_bunny(), "pip": build_pip(), "momo": build_momo(), "lulu": build_lulu()}
    animate(cast, load_visemes(visemes_file), plan)
    bpy.ops.object.light_add(type="SUN", location=(4.5, -3.5, 8))
    sun = bpy.context.active_object
    sun.data.energy = 4.0
    sun.data.color = (1.0, 0.95, 0.86)
    sun.rotation_euler = (0.8, 0.1, 0.4)
    if hasattr(sun.data, "angle"):
        sun.data.angle = 0.25
    bpy.ops.object.light_add(type="AREA", location=(0.4, 5.5, 3.2))
    fill = bpy.context.active_object
    fill.data.energy = 160
    fill.data.size = 6
    bpy.ops.object.camera_add()
    camera = bpy.context.active_object
    camera.data.lens = 32
    camera.data.sensor_fit = "HORIZONTAL"
    scene.camera = camera
    if plan.get("shots"):
        fps = int(plan["fps"])
        for shot in plan["shots"]:
            frame = frame_of(shot["start"], fps, total)
            scene.frame_set(frame)
            camera.location = tuple(shot["camera"])
            aim(camera, tuple(shot["target"]))
            camera.data.lens = float(shot.get("lens") or 32)
            camera.data.keyframe_insert(data_path="lens", frame=frame)
            camera.keyframe_insert("location", frame=frame)
            camera.keyframe_insert("rotation_euler", frame=frame)
        force_interpolation(camera, "CONSTANT")
        force_interpolation(camera.data, "CONSTANT")
    else:
        beats = beat_map(plan)
        fps = int(plan["fps"])
        shots = (
        (1, (0.05, 7.5, 2.05), (0.0, 0.2, 0.95)),
        (frame_of((float(beats["arrive"]["start"]) + float(beats["arrive"]["end"])) / 2, fps, total), (-0.35, 7.2, 1.95), (-0.35, 0.35, 1.0)),
        (frame_of((float(beats["wave"]["start"]) + float(beats["wave"]["end"])) / 2, fps, total), (0.45, 7.15, 1.9), (0.35, 0.3, 0.9)),
        (frame_of((float(beats["hop"]["start"]) + float(beats["hop"]["end"])) / 2, fps, total), (-0.2, 7.25, 1.9), (-0.25, 0.4, 0.85)),
        (total, (0.05, 7.7, 2.1), (0.0, 0.3, 0.72)),
        )
        for frame, location, target in shots:
            scene.frame_set(min(frame, total))
            camera.location = location
            aim(camera, target)
            camera.keyframe_insert("location", frame=min(frame, total))
            camera.keyframe_insert("rotation_euler", frame=min(frame, total))
        ease(camera)
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(frames_dir / "frame_####")
    scene.render.use_file_extension = True
    scene.render.image_settings.color_mode = "RGB"
    say(f"Kids friends: {engine}, frames {start}-{end} at 1920x1080")
    bpy.ops.render.render(animation=True)
    missing = [index for index in range(start, end + 1) if not (frames_dir / f"frame_{index:04d}.png").is_file()]
    if missing:
        write_progress(episode, len(completed_frames(frames_dir, total)), total, "interrupted")
        raise SystemExit(f"Blender did not write every frame in {start}-{end}.")
    write_progress(episode, len(completed_frames(frames_dir, total)), total, "frames-ready")
    say("KIDS_RANGE_JSON:" + json.dumps({"ok": True, "engine": engine, "start": start, "end": end, "upload": False}))


if __name__ == "__main__":
    build(*parse_arguments(sys.argv))
    sys.exit(0)
