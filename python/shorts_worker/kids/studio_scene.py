"""Kids studio renderer: one frame range of a narrated episode. Nothing is uploaded.

Run inside Blender:
  blender --background --python studio_scene.py -- --spec timeline.json \
      --frames-dir frames --start 1 --end 240 --quality final

Every frame is posed from motion.py and framed by camera.py, so any range can be
rendered on its own and an interrupted render resumes where it stopped. A frame
is written to a temporary file first and renamed only when it is complete.
Finished frames are never replaced. The set is rebuilt at every scene change.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

_PACKAGE_ROOT = Path(__file__).resolve().parents[2]
if str(_PACKAGE_ROOT) not in sys.path:
    sys.path.insert(0, str(_PACKAGE_ROOT))

from shorts_worker.kids.camera import CameraRig, aim_rotation
from shorts_worker.kids.jobs import write_progress
from shorts_worker.kids.motion import Motion
from shorts_worker.kids.resume import MIN_FRAME_BYTES, completed_frames, frame_path

try:
    import bpy
except ImportError:
    bpy = None

CAST = ("bunny", "pip", "momo", "lulu")
QUALITY = {
    # resolution percentage, EEVEE samples
    "preview": (25, 1),  # pipeline checks on machines without a GPU: no shadows or AO
    "draft": (50, 4),
    "studio": (75, 6),  # cloud CPU renders that still look finished: shadows, AO, depth of field
    "final": (100, 16),
}
QUALITY_FILE = "quality.txt"
APERTURE = {"close": 2.0, "medium": 2.8, "two": 3.5, "tree": 4.0, "wide": 5.6, "end": 5.6}


def say(message: str) -> None:
    print(message, flush=True)


def parse_arguments(argv: list[str]) -> dict:
    raw = argv[argv.index("--") + 1 :] if "--" in argv else []
    values: dict[str, str] = {}
    cursor = 0
    while cursor < len(raw):
        key = raw[cursor]
        if cursor + 1 >= len(raw) or not key.startswith("--"):
            raise SystemExit("The studio needs --spec, --frames-dir, --start, and --end.")
        values[key] = raw[cursor + 1]
        cursor += 2
    if not {"--spec", "--frames-dir", "--start", "--end"} <= set(values):
        raise SystemExit("The studio needs --spec, --frames-dir, --start, and --end.")
    quality = values.get("--quality", "final")
    if quality not in QUALITY:
        raise SystemExit(f"Unknown quality {quality}. Use preview, draft, studio, or final.")
    timeline = json.loads(Path(values["--spec"]).read_text(encoding="utf-8"))
    if timeline.get("engine") != "studio":
        raise SystemExit("This file is not a studio timeline.")
    start, end = int(values["--start"]), int(values["--end"])
    total = int(timeline["frames"])
    if start < 1 or end > total or end < start:
        raise SystemExit(f"Refusing frames {start} to {end}. The range must stay inside 1 to {total}.")
    return {"timeline": timeline, "frames_dir": Path(values["--frames-dir"]), "start": start, "end": end, "quality": quality}


def check_quality(frames_dir: Path, quality: str) -> None:
    """A frame folder holds one quality only, so draft and final frames never mix."""
    frames_dir.mkdir(parents=True, exist_ok=True)
    marker = frames_dir / QUALITY_FILE
    if marker.is_file():
        found = marker.read_text(encoding="utf-8").strip()
        if found != quality:
            raise SystemExit(f"The frame folder already holds {found} frames. Use a new folder for {quality} frames.")
        return
    marker.write_text(quality, encoding="utf-8")


def frame_seconds(frame: int, fps: int) -> float:
    return (frame - 1) / fps


def scene_index_at(timeline: dict, frame: int) -> int:
    for scene in timeline["scenes"]:
        if scene["startFrame"] <= frame <= scene["endFrame"]:
            return int(scene["index"])
    return int(timeline["scenes"][-1]["index"])


def plan_batches(timeline: dict, frames: list[int]) -> list[tuple[int, list[int]]]:
    """Group frames by scene, so each set is built once per batch."""
    batches: list[tuple[int, list[int]]] = []
    for frame in sorted(frames):
        index = scene_index_at(timeline, frame)
        if batches and batches[-1][0] == index:
            batches[-1][1].append(frame)
        else:
            batches.append((index, [frame]))
    return batches


def use_eevee(scene) -> str:
    choices = [item.identifier for item in scene.render.bl_rna.properties["engine"].enum_items]
    for name in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        if name in choices:
            scene.render.engine = name
            return name
    raise SystemExit("Blender has no real-time 3D engine. No picture was rendered.")


def configure(scene, timeline: dict, quality: str) -> str:
    engine = use_eevee(scene)
    percent, samples = QUALITY[quality]
    scene.render.resolution_x = int(timeline.get("width") or 1920)
    scene.render.resolution_y = int(timeline.get("height") or 1080)
    scene.render.resolution_percentage = percent
    scene.render.fps = int(timeline["fps"])
    scene.render.fps_base = 1
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 30
    try:
        # Khronos PBR Neutral: soft highlight roll-off like a film, but the friends keep their
        # true, bright colours (AgX looked grey and Standard clips). KIDS_VIEW="name|look" to compare.
        view, _, look = os.environ.get("KIDS_VIEW", "Khronos PBR Neutral|None").partition("|")
        scene.view_settings.view_transform = view
        scene.view_settings.look = look or "None"
    except (TypeError, AttributeError):
        pass
    scene.view_settings.exposure = 0.0
    eevee = getattr(scene, "eevee", None)
    if eevee is not None:
        if hasattr(eevee, "taa_render_samples"):
            eevee.taa_render_samples = samples
        if hasattr(eevee, "use_shadows"):
            eevee.use_shadows = quality != "preview"
        if hasattr(eevee, "use_raytracing"):
            eevee.use_raytracing = False
        if hasattr(eevee, "use_gtao"):
            eevee.use_gtao = quality != "preview"
        if hasattr(eevee, "use_bloom"):
            eevee.use_bloom = True
    return engine


def build_scene(timeline: dict, scene_info: dict, quality: str) -> dict:
    from shorts_worker.kids import studio_assets, studio_sets

    bpy.ops.wm.read_factory_settings(use_empty=True)
    studio_assets.reset_caches()
    scene = bpy.context.scene
    engine = configure(scene, timeline, quality)
    extras = studio_sets.build_set(scene_info["place"], scene_info["time"], scene_info.get("weather") or "clear")
    rigs = {who: studio_assets.build_character(who) for who in CAST if who in scene_info["cast"] or timeline["tracks"].get(who, {}).get("present")}
    camera_data = bpy.data.cameras.new("StudioCamera")
    camera_data.sensor_fit = "HORIZONTAL"
    camera_data.sensor_width = 36
    camera_data.clip_start = 0.05
    camera_data.clip_end = 300
    camera = bpy.data.objects.new("StudioCamera", camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    return {"engine": engine, "extras": extras, "rigs": rigs, "camera": camera}


def pose_frame(built: dict, motion: Motion, rig: CameraRig, t: float) -> str:
    from shorts_worker.kids import studio_assets, studio_sets

    for who, character in built["rigs"].items():
        studio_assets.apply_pose(character, motion.pose(who, t))
    studio_sets.animate_set(built["extras"], t, motion.tree_glow(t), motion.tree_pose(t))
    view = rig.frame(t)
    camera = built["camera"]
    camera.location = view["location"]
    camera.rotation_euler = aim_rotation(view["location"], view["target"])
    camera.data.lens = view["lens"]
    # Cinema-style depth of field: the friends stay sharp, the background softens.
    dof = camera.data.dof
    dof.use_dof = True
    lx, ly, lz = view["location"]
    tx, ty, tz = view["target"]
    dof.focus_distance = max(0.5, ((lx - tx) ** 2 + (ly - ty) ** 2 + (lz - tz) ** 2) ** 0.5)
    dof.aperture_fstop = APERTURE.get(view["shot"], 5.6)
    return view["shot"]


def write_frame(scene, frames_dir: Path, frame: int) -> None:
    final = frame_path(frames_dir, frame)
    partial = frames_dir / f"part_{frame:04d}.png"
    scene.render.filepath = str(partial)
    scene.render.use_file_extension = False
    bpy.ops.render.render(write_still=True)
    if not partial.is_file() or partial.stat().st_size < MIN_FRAME_BYTES:
        raise SystemExit(f"Blender did not write frame {frame}.")
    os.replace(partial, final)


def render(options: dict) -> dict:
    if bpy is None:
        raise SystemExit("The studio scene runs inside Blender. No picture was rendered.")
    timeline = options["timeline"]
    frames_dir: Path = options["frames_dir"]
    start, end, quality = options["start"], options["end"], options["quality"]
    check_quality(frames_dir, quality)
    total = int(timeline["frames"])
    fps = int(timeline["fps"])
    episode = frames_dir.parent
    done = set(completed_frames(frames_dir, total))
    wanted = [frame for frame in range(start, end + 1) if frame not in done]
    if not wanted:
        say(f"Studio: frames {start}-{end} are already finished.")
        return {"ok": True, "start": start, "end": end, "rendered": 0}
    motion = Motion(timeline)
    camera_rig = CameraRig(timeline, motion)
    finished = len(done)
    write_progress(episode, finished, total, "rendering")
    rendered = 0
    engine = ""
    began = time.monotonic()
    for index, frames in plan_batches(timeline, wanted):
        scene_info = timeline["scenes"][index]
        say(f"Studio: scene {index + 1} ({scene_info['place']}, {scene_info['time']}), frames {frames[0]}-{frames[-1]}")
        built = build_scene(timeline, scene_info, quality)
        engine = built["engine"]
        scene = bpy.context.scene
        for frame in frames:
            scene.frame_current = frame
            pose_frame(built, motion, camera_rig, frame_seconds(frame, fps))
            write_frame(scene, frames_dir, frame)
            rendered += 1
            finished += 1
            if rendered % 12 == 0 or frame == frames[-1]:
                write_progress(episode, finished, total, "rendering")
                pace = (time.monotonic() - began) / rendered
                say(f"Studio: frame {frame} done ({finished}/{total}, {pace:.1f}s a frame)")
    missing = [frame for frame in range(start, end + 1) if not frame_path(frames_dir, frame).is_file()]
    if missing:
        write_progress(episode, len(completed_frames(frames_dir, total)), total, "interrupted")
        raise SystemExit(f"Blender did not write every frame in {start}-{end}.")
    complete = len(completed_frames(frames_dir, total))
    write_progress(episode, complete, total, "frames-ready" if complete == total else "rendering")
    result = {"ok": True, "engine": engine, "start": start, "end": end, "rendered": rendered, "quality": quality, "upload": False}
    say("KIDS_RANGE_JSON:" + json.dumps(result))
    return result


if __name__ == "__main__":
    render(parse_arguments(sys.argv))
    sys.exit(0)
