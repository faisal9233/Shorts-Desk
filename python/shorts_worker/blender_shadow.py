"""One Blender 5.3 scene: a post, a ground plane, and a sun that sinks.

Run only through blender.exe --background. This file does not draw flat frames.
"""

import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector


FRAMES = 24 * 24
SUN_HIGH = 0.28
SUN_MID = 0.72
SUN_LOW = 1.22


def say(message: str) -> None:
    print(message, flush=True)


def arguments() -> Path:
    raw = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    if len(raw) != 2 or raw[0] != "--out":
        raise SystemExit("Blender needs --out for the silent movie. No picture was rendered.")
    destination = Path(raw[1])
    if destination.name != "silent.mp4" or destination.parent.name != "shadow-3d":
        raise SystemExit("Blender can write only data/samples/shadow-3d/silent.mp4. No picture was rendered.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    return destination


def clear_scene() -> None:
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)


def use_eevee(scene: bpy.types.Scene) -> str:
    choices = [item.identifier for item in scene.render.bl_rna.properties["engine"].enum_items]
    for name in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        if name in choices:
            scene.render.engine = name
            return name
    raise SystemExit("Blender 5.3 has no real-time 3D engine. No flat picture was made.")


def principled(name: str, color: tuple[float, float, float, float], roughness: float) -> bpy.types.Material:
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    if shader is None:
        raise SystemExit(f"Material {name} has no surface shader. No picture was rendered.")
    shader.inputs["Base Color"].default_value = color
    shader.inputs["Roughness"].default_value = roughness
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


def report_frame(scene, *_args) -> None:
    say(f"Blender scene: frame {scene.frame_current} of {FRAMES}")


def build(destination: Path) -> None:
    say(f"Blender scene: building {destination}")
    clear_scene()
    scene = bpy.context.scene
    engine = use_eevee(scene)
    say(f"Blender scene: engine {engine}, {FRAMES} frames at 1080x1920")
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.render.fps_base = 1
    scene.frame_start = 1
    scene.frame_end = FRAMES
    scene.render.film_transparent = False
    try:
        scene.view_settings.view_transform = "AgX"
    except TypeError:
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
    post = new_object("primitive_cylinder_add", "Post", radius=0.26, depth=2.3, location=(0, 0, 1.15))
    post.data.materials.append(principled("Post", (0.72, 0.24, 0.12, 1), 0.48))
    cap = new_object("primitive_uv_sphere_add", "Cap", radius=0.36, location=(0, 0, 2.48))
    cap.data.materials.append(post.data.materials[0])

    bpy.ops.object.light_add(type="SUN", location=(0, -1, 8))
    sun = bpy.context.active_object
    sun.name = "MovingSun"
    sun.data.energy = 4.5
    sun.data.color = (1.0, 0.94, 0.82)
    if hasattr(sun.data, "angle"):
        sun.data.angle = 0.015
    if hasattr(sun.data, "use_shadow"):
        sun.data.use_shadow = True
    for frame, tilt in ((1, SUN_HIGH), (FRAMES // 2, SUN_MID), (FRAMES, SUN_LOW)):
        sun.rotation_euler = (tilt, 0.0, 0.0)
        sun.keyframe_insert("rotation_euler", frame=frame)
    ease(sun)

    bpy.ops.object.camera_add()
    camera = bpy.context.active_object
    camera.name = "Camera"
    camera.data.lens = 32
    camera.data.sensor_fit = "VERTICAL"
    scene.camera = camera
    shots = (
        (1, (4.8, -7.2, 5.4), (0.0, 0.2, 1.15)),
        (FRAMES // 2, (6.0, -1.4, 2.5), (0.0, 1.4, 0.55)),
        (FRAMES, (7.4, 3.2, 1.35), (0.0, 3.6, 0.12)),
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
        except TypeError:
            pass
    scene.render.filepath = str(destination)
    scene.render.use_file_extension = False
    handlers = getattr(bpy.app, "handlers", None)
    if handlers is not None and hasattr(handlers, "render_pre"):
        handlers.render_pre.append(report_frame)
    say("Blender scene: rendering the animation")
    bpy.ops.render.render(animation=True)
    if not destination.is_file() or destination.stat().st_size < 100_000:
        raise SystemExit("Blender finished without a 3D movie. No flat picture was made.")
    say("SHADOW_SAMPLE_JSON:" + json.dumps({"ok": True, "engine": engine, "frames": FRAMES, "silent": str(destination)}))


if __name__ == "__main__":
    build(arguments())
    sys.exit(0)
