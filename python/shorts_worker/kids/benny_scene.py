"""Benny in the garden, 30 seconds, 1920x1080, one PNG range at a time.

Run on the Windows laptop after the plan is written:

blender.exe --background --python python/shorts_worker/kids/benny_scene.py -- --spec benny-garden-test.json --frames-dir frames --start 1 --end 24

Finished PNGs outside that range are left in place. This file does not upload
and it does not call the Shorts renderer.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

_PACKAGE_ROOT = Path(__file__).resolve().parents[2]
if str(_PACKAGE_ROOT) not in sys.path:
    sys.path.insert(0, str(_PACKAGE_ROOT))

from shorts_worker.kids.resume import protected_frames

try:
    import bpy
    from mathutils import Vector
except ImportError:  # The argument and motion checks run without Blender.
    bpy = None
    Vector = None

# frame, body location, trunk rotation, head rotation
POSES = (
    (1, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.05, 0.0, 0.0)),
    (24, (0.0, 0.0, 0.08), (0.45, 0.0, 0.25), (-0.12, 0.0, 0.2)),
    (48, (0.0, 0.06, 0.0), (-0.28, 0.0, -0.22), (0.1, 0.0, -0.18)),
    (120, (0.0, 0.0, 0.03), (0.15, 0.0, 0.0), (-0.05, 0.0, 0.0)),
    (240, (0.0, 1.0, 0.04), (0.2, 0.0, 0.0), (0.0, 0.0, 0.0)),
    (360, (0.0, 2.2, 0.0), (0.05, 0.0, 0.0), (0.0, 0.0, 0.0)),
    (480, (0.0, 2.2, 0.0), (0.7, 0.0, 0.0), (0.0, 0.0, 0.35)),
    (600, (0.0, 2.2, 0.0), (0.15, 0.0, 0.0), (0.0, 0.0, 0.0)),
    (720, (0.0, 2.2, -0.16), (0.1, 0.0, 0.0), (0.0, 0.0, -0.05)),
)

CAMERA_SHOTS = (
    (1, (2.3, 6.1, 1.9), (0.0, 0.15, 0.95)),
    (48, (1.55, 5.05, 1.55), (0.0, 0.2, 1.05)),
    (240, (1.7, 5.4, 1.55), (0.0, 1.1, 0.95)),
    (480, (0.9, 5.15, 1.3), (0.0, 2.2, 1.15)),
    (720, (2.2, 6.2, 1.85), (0.0, 2.2, 0.75)),
)


def say(message: str) -> None:
    print(message, flush=True)


def sample_vector(keys: tuple[tuple[int, tuple[float, float, float]], ...], frame: int) -> tuple[float, float, float]:
    if frame <= keys[0][0]:
        return keys[0][1]
    if frame >= keys[-1][0]:
        return keys[-1][1]
    for earlier, later in zip(keys, keys[1:]):
        if earlier[0] <= frame <= later[0]:
            span = later[0] - earlier[0]
            blend = 0.0 if span == 0 else (frame - earlier[0]) / span
            return tuple(earlier[1][index] + (later[1][index] - earlier[1][index]) * blend for index in range(3))
    raise RuntimeError("That frame is outside Benny's animation.")


def root_motion() -> tuple[tuple[int, tuple[float, float, float]], ...]:
    return tuple((frame, location) for frame, location, _trunk, _head in POSES)


def camera_motion() -> tuple[tuple[int, tuple[float, float, float]], ...]:
    return tuple((frame, location) for frame, location, _target in CAMERA_SHOTS)


def parse_arguments(argv: list[str]) -> tuple[Path, int, int, dict]:
    raw = argv[argv.index("--") + 1 :] if "--" in argv else []
    values: dict[str, str] = {}
    cursor = 0
    while cursor < len(raw):
        key = raw[cursor]
        if cursor + 1 >= len(raw) or not key.startswith("--"):
            raise SystemExit("Blender needs --spec, --frames-dir, --start, and --end. No picture was rendered.")
        values[key] = raw[cursor + 1]
        cursor += 2
    if not {"--spec", "--frames-dir", "--start", "--end"} <= set(values):
        raise SystemExit("Blender needs --spec, --frames-dir, --start, and --end. No picture was rendered.")
    frames_dir = Path(values["--frames-dir"])
    start = int(values["--start"])
    end = int(values["--end"])
    if start < 1 or end > 720 or end < start:
        raise SystemExit(f"Refusing frames {start} to {end}. The range must stay inside 1 to 720. No picture was rendered.")
    plan = json.loads(Path(values["--spec"]).read_text(encoding="utf-8"))
    if plan.get("format") != "landscape" or plan.get("width") != 1920 or plan.get("height") != 1080:
        raise SystemExit("This test is 1920x1080 landscape. A vertical Short was not rendered.")
    if plan.get("frames") != 720 or plan.get("fps") != 24 or plan.get("seconds") != 30:
        raise SystemExit("This test is 30 seconds at 24 fps. Nothing was rendered.")
    if (plan.get("character") or {}).get("id") != "benny" or (plan.get("environment") or {}).get("id") != "garden":
        raise SystemExit("This test is Benny in the garden. Nothing else was rendered.")
    if plan.get("upload") is True:
        raise SystemExit("This test does not upload. Nothing was rendered.")
    frames_dir.mkdir(parents=True, exist_ok=True)
    return frames_dir, start, end, plan


def arguments() -> tuple[Path, int, int, dict]:
    return parse_arguments(sys.argv)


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


def set_input(shader: bpy.types.Node, name: str, value) -> None:
    socket = shader.inputs.get(name)
    if socket is not None:
        socket.default_value = value


def enable_nodes(owner) -> None:
    if getattr(owner, "node_tree", None) is not None:
        return
    if not hasattr(owner, "use_nodes"):
        return
    try:
        owner.use_nodes = True
    except (TypeError, AttributeError):
        pass


def principled(name: str, color: tuple[float, float, float, float], roughness: float) -> bpy.types.Material:
    material = bpy.data.materials.new(name)
    enable_nodes(material)
    shader = material.node_tree.nodes.get("Principled BSDF")
    if shader is None:
        raise SystemExit(f"Material {name} has no surface shader. No picture was rendered.")
    set_input(shader, "Base Color", color)
    set_input(shader, "Roughness", roughness)
    return material


def new_object(kind: str, name: str, **kwargs) -> bpy.types.Object:
    getattr(bpy.ops.mesh, kind)(**kwargs)
    obj = bpy.context.active_object
    obj.name = name
    mesh = obj.data
    if mesh is not None and hasattr(mesh, "polygons"):
        for polygon in mesh.polygons:
            polygon.use_smooth = True
    return obj


def empty(name: str, location: tuple[float, float, float]) -> bpy.types.Object:
    obj = bpy.data.objects.new(name, None)
    obj.empty_display_type = "PLAIN_AXES"
    obj.location = location
    bpy.context.scene.collection.objects.link(obj)
    return obj


def parent_keep(child: bpy.types.Object, parent: bpy.types.Object) -> None:
    world = child.matrix_world.copy()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()
    child.matrix_world = world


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


def color_of(plan: dict, group: str, name: str) -> tuple[float, float, float, float]:
    value = ((plan.get(group) or {}).get("colors") or {}).get(name)
    if not isinstance(value, (list, tuple)) or len(value) != 4:
        raise SystemExit(f"The {group} {name} color is missing. Nothing was rendered.")
    return tuple(float(channel) for channel in value)


def build_benny(plan: dict) -> tuple[bpy.types.Object, bpy.types.Object, bpy.types.Object]:
    skin = principled("BennySkin", color_of(plan, "character", "skin"), 0.55)
    inner = principled("BennyInnerEar", color_of(plan, "character", "inner_ear"), 0.45)
    white = principled("BennyEyeWhite", color_of(plan, "character", "eye_white"), 0.3)
    pupil = principled("BennyPupil", color_of(plan, "character", "eye"), 0.2)
    root = empty("Benny", (0.0, 0.0, 0.0))
    trunk = empty("BennyTrunk", (0.0, 0.38, 1.18))
    head = empty("BennyHead", (0.0, 0.12, 1.35))

    def part(kind: str, name: str, material: bpy.types.Material, parent: bpy.types.Object, **kwargs) -> bpy.types.Object:
        obj = new_object(kind, name, **kwargs)
        obj.data.materials.append(material)
        parent_keep(obj, parent)
        return obj

    part("primitive_uv_sphere_add", "BennyBody", skin, root, radius=0.55, location=(0.0, 0.0, 0.72))
    part("primitive_uv_sphere_add", "BennyHead", skin, head, radius=0.38, location=(0.0, 0.15, 1.38))
    for side, x in (("L", -0.46), ("R", 0.46)):
        ear = part("primitive_uv_sphere_add", f"BennyEar{side}", skin, head, radius=0.28, location=(x, 0.02, 1.46))
        ear.scale = (1.0, 0.22, 1.15)
        inner_ear = part("primitive_uv_sphere_add", f"BennyInnerEar{side}", inner, head, radius=0.18, location=(x * 0.92, 0.08, 1.44))
        inner_ear.scale = (0.85, 0.18, 0.95)
        part("primitive_uv_sphere_add", f"BennyEye{side}", white, head, radius=0.07, location=(x * 0.38, 0.42, 1.46))
        part("primitive_uv_sphere_add", f"BennyPupil{side}", pupil, head, radius=0.035, location=(x * 0.38, 0.48, 1.47))
        part("primitive_cylinder_add", f"BennyLeg{side}Front", skin, root, radius=0.11, depth=0.46, location=(x * 0.48, 0.22, 0.28))
        part("primitive_cylinder_add", f"BennyLeg{side}Back", skin, root, radius=0.12, depth=0.46, location=(x * 0.48, -0.24, 0.28))
    radii = (0.12, 0.10, 0.08, 0.06)
    for index, radius in enumerate(radii):
        part(
            "primitive_uv_sphere_add",
            f"BennyTrunk{index + 1}",
            skin,
            trunk,
            radius=radius,
            location=(0.0, 0.52 + index * 0.08, 1.08 - index * 0.08),
        )
    part("primitive_cylinder_add", "BennyTail", skin, root, radius=0.035, depth=0.28, location=(0.0, -0.48, 0.78))
    parent_keep(trunk, root)
    parent_keep(head, root)
    return root, trunk, head


def build_garden(plan: dict) -> None:
    ground_color = principled("GardenGround", color_of(plan, "environment", "ground"), 0.9)
    path_color = principled("GardenPath", color_of(plan, "environment", "path"), 0.85)
    bark = principled("GardenBark", color_of(plan, "environment", "bark"), 0.75)
    leaf = principled("GardenLeaf", color_of(plan, "environment", "leaf"), 0.6)
    flower = principled("GardenFlower", color_of(plan, "environment", "flower"), 0.4)
    ground = new_object("primitive_plane_add", "GardenGround", size=30, location=(0, 2, 0))
    ground.data.materials.append(ground_color)
    path = new_object("primitive_cube_add", "GardenPath", size=1, location=(0, 2.2, 0.02))
    path.scale = (1.3, 7.5, 0.03)
    path.data.materials.append(path_color)
    for index, (x, y) in enumerate(((-3.6, -2.4), (3.5, -1.2), (0.4, -4.2))):
        trunk = new_object("primitive_cylinder_add", f"GardenTrunk{index + 1}", radius=0.16, depth=1.6, location=(x, y, 0.8))
        trunk.data.materials.append(bark)
        canopy = new_object("primitive_uv_sphere_add", f"GardenCanopy{index + 1}", radius=0.85, location=(x, y, 1.85))
        canopy.scale = (1.15, 1.15, 0.85)
        canopy.data.materials.append(leaf)
    for index, (x, y) in enumerate(((2.5, 0.2), (-2.3, 0.5))):
        bush = new_object("primitive_uv_sphere_add", f"GardenBush{index + 1}", radius=0.38, location=(x, y, 0.28))
        bush.scale = (1.2, 1.2, 0.75)
        bush.data.materials.append(leaf)
    stem = new_object("primitive_cylinder_add", "GardenStem", radius=0.03, depth=0.32, location=(1.15, 1.35, 0.16))
    stem.data.materials.append(leaf)
    bloom = new_object("primitive_uv_sphere_add", "GardenFlower", radius=0.1, location=(1.15, 1.35, 0.38))
    bloom.data.materials.append(flower)


def key_pose(obj: bpy.types.Object, frame: int, location=None, rotation=None) -> None:
    bpy.context.scene.frame_set(frame)
    if location is not None:
        obj.location = location
        obj.keyframe_insert("location", frame=frame)
    if rotation is not None:
        obj.rotation_euler = rotation
        obj.keyframe_insert("rotation_euler", frame=frame)


def animate(root: bpy.types.Object, trunk: bpy.types.Object, head: bpy.types.Object) -> None:
    for frame, location, trunk_rotation, head_rotation in POSES:
        key_pose(root, frame, location=location)
        key_pose(trunk, frame, rotation=trunk_rotation)
        key_pose(head, frame, rotation=head_rotation)
    ease(root)
    ease(trunk)
    ease(head)


def build(frames_dir: Path, start: int, end: int, plan: dict) -> None:
    if bpy is None or Vector is None:
        raise SystemExit("Benny's scene runs inside Blender. No picture was rendered.")
    kept = protected_frames(frames_dir, start, end)
    if kept:
        raise SystemExit(f"Finished frames {kept} are already in {start}-{end}. They were not replaced.")
    say("Episode test: building Benny and the garden")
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
    scene.render.film_transparent = False
    try:
        scene.view_settings.view_transform = "AgX"
    except (TypeError, AttributeError):
        pass
    eevee = getattr(scene, "eevee", None)
    if eevee is not None and hasattr(eevee, "taa_render_samples"):
        eevee.taa_render_samples = 8
    if eevee is not None and hasattr(eevee, "use_shadows"):
        eevee.use_shadows = True

    world = bpy.data.worlds.new("GardenSky")
    scene.world = world
    enable_nodes(world)
    background = world.node_tree.nodes.get("Background")
    if background is not None:
        background.inputs[0].default_value = color_of(plan, "environment", "sky")
        background.inputs[1].default_value = 0.35

    build_garden(plan)
    root, trunk, head = build_benny(plan)
    animate(root, trunk, head)

    bpy.ops.object.light_add(type="SUN", location=(4, -3, 8))
    sun = bpy.context.active_object
    sun.name = "GardenSun"
    sun.data.energy = 3.5
    sun.data.color = (1.0, 0.96, 0.88)
    sun.rotation_euler = (0.7, 0.15, 0.4)
    if hasattr(sun.data, "use_shadow"):
        sun.data.use_shadow = True
    bpy.ops.object.light_add(type="AREA", location=(-3.2, -2.4, 3.0))
    fill = bpy.context.active_object
    fill.data.energy = 30
    fill.data.size = 4

    bpy.ops.object.camera_add()
    camera = bpy.context.active_object
    camera.name = "EpisodeCamera"
    camera.data.lens = 35
    camera.data.sensor_fit = "HORIZONTAL"
    scene.camera = camera
    for frame, location, target in CAMERA_SHOTS:
        scene.frame_set(frame)
        camera.location = location
        aim(camera, target)
        camera.keyframe_insert("location", frame=frame)
        camera.keyframe_insert("rotation_euler", frame=frame)
    ease(camera)

    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(frames_dir / "frame_####")
    scene.render.use_file_extension = True
    scene.render.image_settings.color_mode = "RGB"
    try:
        scene.render.ffmpeg.format = "PNG"
    except (TypeError, AttributeError):
        pass
    say(f"Kids test: {engine}, frames {start}-{end} at 1920x1080")
    bpy.ops.render.render(animation=True)
    missing = [index for index in range(start, end + 1) if not (frames_dir / f"frame_{index:04d}.png").is_file()]
    if missing:
        raise SystemExit(f"Blender did not write every frame in {start}-{end}.")
    say("KIDS_RANGE_JSON:" + json.dumps({"ok": True, "engine": engine, "start": start, "end": end, "upload": False}))


if __name__ == "__main__":
    build(*arguments())
    sys.exit(0)
