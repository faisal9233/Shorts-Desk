"""Blender 5 scene for one Short: objects, ground, sky, shadows, and a moving camera.

Run only through blender --background --python. This file does not draw flat frames.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def say(message: str) -> None:
    print(message, flush=True)


def arguments() -> tuple[Path, Path, int]:
    raw = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    values: dict[str, str] = {}
    cursor = 0
    while cursor < len(raw):
        key = raw[cursor]
        if cursor + 1 >= len(raw) or not key.startswith("--"):
            raise SystemExit("Blender needs --out, --spec, and --frames. No picture was rendered.")
        values[key] = raw[cursor + 1]
        cursor += 2
    if not {"--out", "--spec", "--frames"} <= set(values):
        raise SystemExit("Blender needs --out, --spec, and --frames. No picture was rendered.")
    destination = Path(values["--out"])
    if destination.name != "silent.mp4":
        raise SystemExit("Blender can write only silent.mp4. No picture was rendered.")
    frames = int(values["--frames"])
    if frames < 24 or frames > 24 * 60:
        raise SystemExit("The 3D scene length is outside a Short. No picture was rendered.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    return destination, Path(values["--spec"]), frames


def clear_scene() -> None:
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)


def use_eevee(scene: bpy.types.Scene) -> str:
    choices = [item.identifier for item in scene.render.bl_rna.properties["engine"].enum_items]
    for name in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        if name in choices:
            scene.render.engine = name
            return name
    raise SystemExit("Blender has no real-time 3D engine. No flat picture was made.")


def set_input(shader: bpy.types.Node, name: str, value) -> None:
    socket = shader.inputs.get(name)
    if socket is not None:
        socket.default_value = value


def principled(name: str, color: tuple[float, float, float, float], roughness: float, metallic: float = 0.0) -> bpy.types.Material:
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    if shader is None:
        raise SystemExit(f"Material {name} has no surface shader. No picture was rendered.")
    set_input(shader, "Base Color", color)
    set_input(shader, "Roughness", roughness)
    set_input(shader, "Metallic", metallic)
    return material


def new_object(kind: str, name: str, **kwargs) -> bpy.types.Object:
    getattr(bpy.ops.mesh, kind)(**kwargs)
    obj = bpy.context.active_object
    obj.name = name
    return obj


def aim(obj: bpy.types.Object, target: tuple[float, float, float]) -> None:
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def ease(obj: bpy.types.Object) -> None:
    action = obj.animation_data.action if obj.animation_data else None
    if action is None:
        return
    curves = getattr(action, "fcurves", None)
    if curves is None:
        try:
            curves = action.layers[0].strips[0].channelbag(action.slots[0]).fcurves
        except (AttributeError, IndexError):
            return
    for curve in curves:
        for point in curve.keyframe_points:
            point.interpolation = "BEZIER"
            point.easing = "EASE_IN_OUT"


def subject(kind: str, frames: int) -> None:
    if kind == "shadow":
        post = new_object("primitive_cylinder_add", "Post", radius=0.26, depth=2.3, location=(0, 0, 1.15))
        post.data.materials.append(principled("Post", (0.72, 0.24, 0.12, 1), 0.48))
        cap = new_object("primitive_uv_sphere_add", "Cap", radius=0.36, location=(0, 0, 2.48))
        cap.data.materials.append(post.data.materials[0])
        return
    if kind == "kettle":
        clay = principled("Kettle", (0.75, 0.76, 0.78, 1), 0.28, 0.85)
        body = new_object("primitive_cylinder_add", "Kettle", radius=0.72, depth=1.15, location=(0, 0, 0.7))
        body.data.materials.append(clay)
        lid = new_object("primitive_cylinder_add", "Lid", radius=0.76, depth=0.12, location=(0, 0, 1.32))
        lid.data.materials.append(clay)
        knob = new_object("primitive_uv_sphere_add", "Knob", radius=0.12, location=(0, 0, 1.48))
        knob.data.materials.append(clay)
        for frame, height in ((1, 0.0), (frames // 2, 0.0), (int(frames * 0.72), 0.16), (frames, 0.04)):
            lid.location.z = 1.32 + height
            knob.location.z = 1.48 + height
            lid.keyframe_insert("location", frame=frame)
            knob.keyframe_insert("location", frame=frame)
        ease(lid)
        ease(knob)
        return
    if kind == "spoon":
        metal = principled("Spoon", (0.72, 0.74, 0.76, 1), 0.18, 0.9)
        handle = new_object("primitive_cylinder_add", "Spoon", radius=0.08, depth=2.4, location=(0.2, 0, 1.15))
        handle.rotation_euler = (0.4, 0.2, 0.5)
        handle.data.materials.append(metal)
        bowl = new_object("primitive_uv_sphere_add", "Bowl", radius=0.28, location=(-0.55, -0.35, 0.35))
        bowl.scale = (1.3, 0.8, 0.28)
        bowl.data.materials.append(metal)
        return
    if kind in {"ice", "glass"}:
        glass = principled("Glass", (0.75, 0.86, 0.9, 1), 0.08, 0.0)
        cup = new_object("primitive_cylinder_add", "Glass", radius=0.55, depth=1.5, location=(0, 0, 0.8))
        cup.data.materials.append(glass)
        cube = new_object("primitive_cube_add", "Cube", size=0.55, location=(0, 0, 1.15))
        cube.data.materials.append(principled("Ice", (0.85, 0.93, 0.96, 1), 0.12))
        return
    block = principled("Subject", (0.86, 0.55, 0.22, 1), 0.42)
    stone = principled("Stone", (0.45, 0.48, 0.52, 1), 0.7)
    box = new_object("primitive_cube_add", "Block", size=1.1, location=(-0.15, 0.1, 0.55))
    box.data.materials.append(block)
    ball = new_object("primitive_uv_sphere_add", "Ball", radius=0.42, location=(0.85, -0.35, 0.42))
    ball.data.materials.append(stone)
    for frame, spin in ((1, 0.0), (frames, 0.8)):
        box.rotation_euler = (0.0, 0.0, spin)
        box.keyframe_insert("rotation_euler", frame=frame)
    ease(box)


def build(destination: Path, spec_path: Path, frames: int) -> None:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    scenes = spec.get("scenes") or []
    kind = str((scenes[0] or {}).get("visual") or "object").strip().lower() if scenes else "object"
    say(f"Blender scene: building {kind} for {destination}")
    clear_scene()
    scene = bpy.context.scene
    engine = use_eevee(scene)
    say(f"Blender scene: engine {engine}, {frames} frames at 1080x1920")
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.render.fps_base = 1
    scene.frame_start = 1
    scene.frame_end = frames
    scene.render.film_transparent = False
    try:
        scene.view_settings.view_transform = "AgX"
    except (TypeError, AttributeError):
        pass
    eevee = getattr(scene, "eevee", None)
    if eevee is not None and hasattr(eevee, "taa_render_samples"):
        eevee.taa_render_samples = 16
    if eevee is not None and hasattr(eevee, "use_shadows"):
        eevee.use_shadows = True

    world = bpy.data.worlds.new("Daylight")
    scene.world = world
    world.use_nodes = True
    background = world.node_tree.nodes.get("Background")
    if background is not None:
        background.inputs[0].default_value = (0.46, 0.66, 0.88, 1)
        background.inputs[1].default_value = 0.12

    ground = new_object("primitive_plane_add", "Ground", size=40, location=(0, 0, 0))
    ground.data.materials.append(principled("Ground", (0.52, 0.49, 0.45, 1), 0.92))
    horizon = new_object("primitive_cube_add", "Horizon", size=1, location=(0, 14, 1.2))
    horizon.scale = (16, 0.4, 2.4)
    horizon.data.materials.append(principled("Horizon", (0.62, 0.66, 0.7, 1), 0.8))
    subject(kind, frames)

    bpy.ops.object.light_add(type="SUN", location=(0, -1, 8))
    sun = bpy.context.active_object
    sun.name = "MovingSun"
    sun.data.energy = 4.5
    sun.data.color = (1.0, 0.94, 0.82)
    if hasattr(sun.data, "angle"):
        sun.data.angle = 0.015
    if hasattr(sun.data, "use_shadow"):
        sun.data.use_shadow = True
    high, low = (0.28, 1.22) if kind == "shadow" else (0.45, 0.95)
    for frame, tilt in ((1, high), (frames // 2, (high + low) / 2), (frames, low)):
        sun.rotation_euler = (tilt, 0.15, 0.2)
        sun.keyframe_insert("rotation_euler", frame=frame)
    ease(sun)

    bpy.ops.object.light_add(type="AREA", location=(-3.5, -2.5, 3.2))
    fill = bpy.context.active_object
    fill.data.energy = 40
    fill.data.size = 3

    bpy.ops.object.camera_add()
    camera = bpy.context.active_object
    camera.name = "Camera"
    camera.data.lens = 32
    camera.data.sensor_fit = "VERTICAL"
    scene.camera = camera
    shots = (
        (1, (4.8, -7.2, 5.4), (0.0, 0.2, 1.15)),
        (max(frames // 2, 2), (6.0, -1.4, 2.5), (0.0, 1.4, 0.55)),
        (frames, (7.4, 3.2, 1.35), (0.0, 3.6, 0.12)),
    )
    for frame, location, target in shots:
        scene.frame_set(frame)
        camera.location = location
        aim(camera, target)
        camera.keyframe_insert("location", frame=frame)
        camera.keyframe_insert("rotation_euler", frame=frame)
    ease(camera)

    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    for name, value in (("constant_rate_factor", "MEDIUM"), ("ffmpeg_preset", "GOOD")):
        try:
            setattr(scene.render.ffmpeg, name, value)
        except (TypeError, AttributeError):
            pass
    scene.render.filepath = str(destination)
    scene.render.use_file_extension = False

    def report_frame(current, *_args) -> None:
        say(f"Blender scene: frame {current.frame_current} of {frames}")

    handlers = getattr(bpy.app, "handlers", None)
    if handlers is not None and hasattr(handlers, "render_pre"):
        handlers.render_pre.append(report_frame)
    say("Blender scene: rendering the animation")
    bpy.ops.render.render(animation=True)
    if not destination.is_file() or destination.stat().st_size < 100_000:
        raise SystemExit("Blender finished without a 3D movie. No flat picture was made.")
    say("STUDIO_SCENE_JSON:" + json.dumps({"ok": True, "engine": engine, "frames": frames, "silent": str(destination)}))


if __name__ == "__main__":
    build(*arguments())
    sys.exit(0)
