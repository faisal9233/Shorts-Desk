"""Benny in the garden, 30 seconds, 1920x1080, one PNG range at a time.

The story is Benny and the Yellow Flower: he wakes, walks the path, waves,
looks at the flower, and sits beside it. Finished PNGs outside the requested
range are left in place. This file does not upload.
"""

from __future__ import annotations

import json
import math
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


def _smoothstep(value: float) -> float:
    value = max(0.0, min(1.0, value))
    return value * value * (3.0 - 2.0 * value)


def _story_poses() -> tuple[tuple, ...]:
    rows: dict[int, tuple] = {}

    def add(frame: int, y: float, z: float, head: tuple[float, float, float]) -> None:
        rows[int(frame)] = (int(frame), (0.0, round(y, 4), round(z, 4)), (0.0, 0.0, 0.0), head)

    add(1, 0.0, 0.0, (0.04, 0.0, 0.0))
    add(24, 0.0, 0.055, (-0.06, 0.0, 0.2))
    add(48, 0.0, 0.02, (0.05, 0.0, -0.16))
    add(72, 0.0, 0.05, (-0.03, 0.0, 0.1))
    add(96, 0.0, 0.02, (0.02, 0.0, 0.0))
    add(120, 0.0, 0.0, (0.0, 0.0, 0.0))
    for frame in range(132, 360, 12):
        walked = _smoothstep((frame - 120) / 240.0)
        phase = (frame - 120) / 12.0
        bob = 0.05 * abs(math.sin(phase * math.pi))
        sway = 0.08 if int(phase) % 2 == 0 else -0.08
        add(frame, 2.05 * walked, bob, (0.02, 0.0, sway * 0.35))
    add(240, 1.05, 0.04, (0.0, 0.0, 0.04))
    add(360, 2.05, 0.0, (-0.02, 0.0, 0.0))
    add(400, 2.05, 0.03, (-0.08, 0.0, 0.16))
    add(440, 2.05, 0.015, (-0.04, 0.0, -0.1))
    add(480, 2.08, 0.0, (0.12, 0.0, 0.05))
    add(540, 2.16, 0.02, (0.22, 0.0, 0.08))
    add(600, 2.2, 0.0, (0.26, 0.0, 0.04))
    add(660, 2.2, -0.16, (0.05, 0.0, -0.03))
    add(720, 2.2, -0.2, (-0.02, 0.0, -0.05))
    return tuple(rows[frame] for frame in sorted(rows))


# frame, body location, trunk rotation, head rotation
POSES = _story_poses()

# frame, curl (down the trunk), side swing
TRUNK_CURL = (
    (1, 0.12, 0.0),
    (36, 0.02, 0.22),
    (72, 0.16, -0.16),
    (120, 0.08, 0.0),
    (168, 0.1, 0.2),
    (216, 0.08, -0.18),
    (264, 0.1, 0.18),
    (312, 0.08, -0.16),
    (360, 0.02, 0.0),
    (400, -0.28, 0.26),
    (440, -0.12, -0.28),
    (480, 0.04, 0.06),
    (540, 0.2, 0.1),
    (600, 0.22, 0.04),
    (660, 0.1, 0.0),
    (720, 0.06, -0.04),
)

CAMERA_SHOTS = (
    (1, (0.25, 5.55, 1.68), (0.0, 0.15, 0.95)),
    (48, (0.05, 5.25, 1.55), (0.0, 0.2, 1.02)),
    (120, (0.3, 5.5, 1.66), (0.0, 0.2, 0.95)),
    (240, (0.4, 6.2, 1.62), (0.0, 1.05, 0.95)),
    (360, (0.35, 7.2, 1.62), (0.0, 2.05, 0.95)),
    (420, (0.55, 6.75, 1.55), (0.12, 2.05, 1.05)),
    (540, (0.85, 6.95, 1.52), (0.45, 2.35, 0.82)),
    (660, (0.2, 7.35, 1.72), (0.05, 2.1, 0.75)),
    (720, (0.15, 7.5, 1.84), (0.0, 2.05, 0.7)),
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


def principled(name: str, color: tuple[float, float, float, float], roughness: float, subsurface: float = 0.0) -> bpy.types.Material:
    material = bpy.data.materials.new(name)
    enable_nodes(material)
    shader = material.node_tree.nodes.get("Principled BSDF")
    if shader is None:
        raise SystemExit(f"Material {name} has no surface shader. No picture was rendered.")
    set_input(shader, "Base Color", color)
    set_input(shader, "Roughness", roughness)
    set_input(shader, "Specular IOR Level", 0.28)
    set_input(shader, "Specular", 0.28)
    if subsurface > 0:
        set_input(shader, "Subsurface Weight", subsurface)
        set_input(shader, "Subsurface Radius", (1.0, 0.45, 0.35))
    return material


def soften(material: bpy.types.Material, scale: float, amount: float) -> None:
    tree = material.node_tree
    shader = None if tree is None else tree.nodes.get("Principled BSDF")
    if shader is None:
        return
    try:
        color = tuple(shader.inputs["Base Color"].default_value)
        noise = tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = scale
        noise.inputs["Detail"].default_value = 3.0
        mix = tree.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        darker = (color[0] * 0.84, color[1] * 0.84, color[2] * 0.84, 1.0)
        mix.inputs[6].default_value = color
        mix.inputs[7].default_value = darker
        tree.links.new(noise.outputs["Fac"], mix.inputs["Factor"])
        tree.links.new(mix.outputs[2], shader.inputs["Base Color"])
        mix.inputs["Factor"].default_value = amount
    except (TypeError, AttributeError, KeyError, IndexError):
        return


def smooth(obj: bpy.types.Object) -> None:
    mesh = obj.data
    if mesh is not None and hasattr(mesh, "polygons"):
        for polygon in mesh.polygons:
            polygon.use_smooth = True


def new_object(kind: str, name: str, **kwargs) -> bpy.types.Object:
    getattr(bpy.ops.mesh, kind)(**kwargs)
    obj = bpy.context.active_object
    obj.name = name
    smooth(obj)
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
            point.handle_left_type = "AUTO_CLAMPED"
            point.handle_right_type = "AUTO_CLAMPED"


def color_of(plan: dict, group: str, name: str) -> tuple[float, float, float, float]:
    value = ((plan.get(group) or {}).get("colors") or {}).get(name)
    if not isinstance(value, (list, tuple)) or len(value) != 4:
        raise SystemExit(f"The {group} {name} color is missing. Nothing was rendered.")
    return tuple(float(channel) for channel in value)


def _basis(direction: Vector) -> tuple[Vector, Vector]:
    up = Vector((0.0, 0.0, 1.0))
    if abs(direction.dot(up)) > 0.92:
        up = Vector((1.0, 0.0, 0.0))
    side = direction.cross(up).normalized()
    return side, side.cross(direction).normalized()


def build_trunk(material: bpy.types.Material, parent: bpy.types.Object) -> bpy.types.Object:
    import bmesh

    count = 7
    points: list[Vector] = []
    radii: list[float] = []
    for index in range(count):
        blend = index / (count - 1)
        points.append(Vector((0.0, 0.56 + math.sin(blend * 1.05) * 0.2, 1.18 - blend * 0.62)))
        radii.append(0.13 * (1.0 - blend) + 0.04 * blend)
    mesh = bpy.data.meshes.new("BennyTrunkMesh")
    bm = bmesh.new()
    rings: list[list] = []
    segments = 16
    for point, radius, index in zip(points, radii, range(count)):
        if index == 0:
            direction = (points[1] - points[0]).normalized()
        elif index == count - 1:
            direction = (points[-1] - points[-2]).normalized()
        else:
            direction = (points[index + 1] - points[index - 1]).normalized()
        side, up = _basis(direction)
        ring = []
        for segment in range(segments):
            angle = (segment / segments) * math.tau
            ring.append(bm.verts.new(point + side * (math.cos(angle) * radius) + up * (math.sin(angle) * radius)))
        rings.append(ring)
    bm.verts.ensure_lookup_table()
    for earlier, later in zip(rings, rings[1:]):
        for segment in range(segments):
            nxt = (segment + 1) % segments
            bm.faces.new((earlier[segment], earlier[nxt], later[nxt], later[segment]))
    bm.faces.new(rings[0])
    tip = list(reversed(rings[-1]))
    bm.faces.new(tip)
    bm.to_mesh(mesh)
    ring_indexes = [[vertex.index for vertex in ring] for ring in rings]
    bm.free()
    mesh.materials.append(material)
    obj = bpy.data.objects.new("BennyTrunk", mesh)
    bpy.context.scene.collection.objects.link(obj)
    smooth(obj)

    armature = bpy.data.armatures.new("BennyTrunkRig")
    arm = bpy.data.objects.new("BennyTrunkRig", armature)
    bpy.context.scene.collection.objects.link(arm)
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    previous = None
    for index in range(count - 1):
        bone = armature.edit_bones.new(f"Trunk{index}")
        bone.head = points[index]
        bone.tail = points[index + 1]
        bone.use_connect = previous is not None
        if previous is not None:
            bone.parent = previous
        previous = bone
    bpy.ops.object.mode_set(mode="OBJECT")
    groups = [obj.vertex_groups.new(name=f"Trunk{index}") for index in range(count - 1)]
    for ring_index, indexes in enumerate(ring_indexes):
        if ring_index <= 0:
            groups[0].add(indexes, 1.0, "REPLACE")
        elif ring_index >= count - 1:
            groups[-1].add(indexes, 1.0, "REPLACE")
        else:
            groups[ring_index - 1].add(indexes, 0.5, "REPLACE")
            groups[ring_index].add(indexes, 0.5, "REPLACE")
    modifier = obj.modifiers.new("TrunkBend", "ARMATURE")
    modifier.object = arm
    parent_keep(arm, parent)
    parent_keep(obj, arm)
    return arm


def smile(material: bpy.types.Material, parent: bpy.types.Object) -> None:
    import bmesh

    mesh = bpy.data.meshes.new("BennySmileMesh")
    bm = bmesh.new()
    left = []
    right = []
    for index in range(10):
        blend = index / 9
        x = (blend - 0.5) * 0.18
        z = -0.028 * math.sin(blend * math.pi)
        left.append(bm.verts.new((x, 0.0, z)))
        right.append(bm.verts.new((x, 0.012, z)))
    for index in range(9):
        bm.faces.new((left[index], left[index + 1], right[index + 1], right[index]))
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material)
    obj = bpy.data.objects.new("BennySmile", mesh)
    obj.location = (0.0, 0.5, 1.3)
    bpy.context.scene.collection.objects.link(obj)
    smooth(obj)
    parent_keep(obj, parent)


def build_benny(plan: dict) -> tuple[bpy.types.Object, bpy.types.Object, bpy.types.Object, list[dict]]:
    skin = principled("BennySkin", color_of(plan, "character", "skin"), 0.58, 0.14)
    inner = principled("BennyInnerEar", color_of(plan, "character", "inner_ear"), 0.48, 0.08)
    white = principled("BennyEyeWhite", color_of(plan, "character", "eye_white"), 0.22)
    pupil = principled("BennyPupil", color_of(plan, "character", "eye"), 0.18)
    catch = principled("BennyCatch", (1.0, 1.0, 1.0, 1.0), 0.12)
    mouth = principled("BennyMouth", (0.38, 0.3, 0.34, 1.0), 0.55)
    blush = principled("BennyBlush", color_of(plan, "character", "inner_ear"), 0.7)
    soften(skin, 6.0, 0.12)
    root = empty("Benny", (0.0, 0.0, 0.0))
    head = empty("BennyHead", (0.0, 0.08, 1.42))

    def part(kind: str, name: str, material: bpy.types.Material, owner: bpy.types.Object, **kwargs) -> bpy.types.Object:
        obj = new_object(kind, name, **kwargs)
        obj.data.materials.append(material)
        parent_keep(obj, owner)
        return obj

    body = part("primitive_uv_sphere_add", "BennyBody", skin, root, segments=48, ring_count=24, radius=0.6, location=(0.0, 0.0, 0.78))
    body.scale = (1.08, 0.92, 0.9)
    part("primitive_uv_sphere_add", "BennyHead", skin, head, segments=48, ring_count=24, radius=0.42, location=(0.0, 0.16, 1.5))
    part("primitive_uv_sphere_add", "BennyNose", skin, head, segments=24, ring_count=12, radius=0.075, location=(0.0, 0.5, 1.4))
    for side, x in (("L", -1.0), ("R", 1.0)):
        ear = part("primitive_uv_sphere_add", f"BennyEar{side}", skin, head, segments=32, ring_count=16, radius=0.32, location=(x * 0.58, 0.05, 1.58))
        ear.scale = (1.02, 0.16, 1.28)
        inner_ear = part(
            "primitive_uv_sphere_add",
            f"BennyInnerEar{side}",
            inner,
            head,
            segments=24,
            ring_count=12,
            radius=0.2,
            location=(x * 0.52, 0.12, 1.56),
        )
        inner_ear.scale = (0.9, 0.16, 1.05)
        part("primitive_uv_sphere_add", f"BennyEye{side}", white, head, segments=24, ring_count=12, radius=0.095, location=(x * 0.16, 0.5, 1.58))
        part("primitive_uv_sphere_add", f"BennyPupil{side}", pupil, head, segments=20, ring_count=10, radius=0.048, location=(x * 0.155, 0.575, 1.59))
        part("primitive_uv_sphere_add", f"BennyCatch{side}", catch, head, segments=12, ring_count=8, radius=0.018, location=(x * 0.13, 0.61, 1.62))
        part("primitive_uv_sphere_add", f"BennyBlush{side}", blush, head, segments=16, ring_count=8, radius=0.055, location=(x * 0.24, 0.46, 1.42))
    hips: list[dict] = []
    for side, x in (("L", -1.0), ("R", 1.0)):
        for name, y, phase in (("Front", 0.22, 0.0), ("Back", -0.22, math.pi)):
            hip = empty(f"BennyHip{side}{name}", (x * 0.28, y, 0.5))
            parent_keep(hip, root)
            leg = part(
                "primitive_uv_sphere_add",
                f"BennyLeg{side}{name}",
                skin,
                hip,
                segments=24,
                ring_count=12,
                radius=0.13,
                location=(x * 0.28, y, 0.34),
            )
            leg.scale = (0.85, 0.85, 1.35)
            part(
                "primitive_uv_sphere_add",
                f"BennyFoot{side}{name}",
                skin,
                hip,
                segments=20,
                ring_count=10,
                radius=0.12,
                location=(x * 0.28, y + 0.04, 0.12),
            )
            hips.append({"obj": hip, "phase": phase if side == "L" else phase + math.pi})
    tail = part("primitive_uv_sphere_add", "BennyTail", skin, root, segments=16, ring_count=8, radius=0.05, location=(0.0, -0.5, 0.82))
    tail.scale = (0.7, 1.6, 0.7)
    part("primitive_uv_sphere_add", "BennyTuft", skin, root, segments=12, ring_count=8, radius=0.06, location=(0.0, -0.58, 0.86))
    smile(mouth, head)
    trunk = build_trunk(skin, head)
    parent_keep(head, root)
    return root, trunk, head, hips


def build_garden(plan: dict) -> None:
    ground_color = principled("GardenGround", color_of(plan, "environment", "ground"), 0.92)
    path_color = principled("GardenPath", color_of(plan, "environment", "path"), 0.88)
    bark = principled("GardenBark", color_of(plan, "environment", "bark"), 0.78)
    leaf = principled("GardenLeaf", color_of(plan, "environment", "leaf"), 0.62)
    flower = principled("GardenFlower", color_of(plan, "environment", "flower"), 0.42)
    center = principled("GardenFlowerCenter", (0.9, 0.62, 0.16, 1.0), 0.5)
    soften(ground_color, 3.5, 0.22)
    soften(leaf, 2.4, 0.16)
    soften(path_color, 8.0, 0.12)
    ground = new_object("primitive_plane_add", "GardenGround", size=36, location=(0, 1.2, 0))
    ground.data.materials.append(ground_color)
    path = new_object("primitive_cube_add", "GardenPath", size=1, location=(0, 1.15, 0.025))
    path.scale = (1.15, 4.4, 0.03)
    path.data.materials.append(path_color)
    for index, (x, y) in enumerate(((-1.45, -2.05), (1.55, -1.55), (-0.05, -3.55))):
        tree = new_object("primitive_cylinder_add", f"GardenTrunk{index + 1}", radius=0.15, depth=1.55, location=(x, y, 0.78))
        tree.data.materials.append(bark)
        canopy = new_object("primitive_uv_sphere_add", f"GardenCanopy{index + 1}", segments=32, ring_count=16, radius=0.7, location=(x, y, 1.72))
        canopy.scale = (1.15, 1.1, 0.75)
        canopy.data.materials.append(leaf)
        puff = new_object("primitive_uv_sphere_add", f"GardenPuff{index + 1}", segments=24, ring_count=12, radius=0.4, location=(x + 0.22, y + 0.04, 1.92))
        puff.data.materials.append(leaf)
    for index, (x, y) in enumerate(((-1.45, 0.55), (1.55, 1.25))):
        bush = new_object("primitive_uv_sphere_add", f"GardenBush{index + 1}", segments=28, ring_count=14, radius=0.36, location=(x, y, 0.28))
        bush.scale = (1.25, 1.15, 0.72)
        bush.data.materials.append(leaf)
    stem = new_object("primitive_cylinder_add", "GardenStem", radius=0.025, depth=0.34, location=(0.92, 2.58, 0.17))
    stem.data.materials.append(leaf)
    for index in range(5):
        angle = (index / 5) * math.tau
        petal = new_object(
            "primitive_uv_sphere_add",
            f"GardenPetal{index + 1}",
            segments=16,
            ring_count=8,
            radius=0.07,
            location=(0.92 + math.cos(angle) * 0.09, 2.58 + math.sin(angle) * 0.09, 0.38),
        )
        petal.scale = (1.25, 1.25, 0.45)
        petal.data.materials.append(flower)
    heart = new_object("primitive_uv_sphere_add", "GardenFlower", segments=16, ring_count=8, radius=0.045, location=(0.92, 2.58, 0.4))
    heart.data.materials.append(center)


def key_pose(obj: bpy.types.Object, frame: int, location=None, rotation=None) -> None:
    bpy.context.scene.frame_set(frame)
    if location is not None:
        obj.location = location
        obj.keyframe_insert("location", frame=frame)
    if rotation is not None:
        obj.rotation_euler = rotation
        obj.keyframe_insert("rotation_euler", frame=frame)


def key_trunk(arm: bpy.types.Object, frame: int, curl: float, side: float) -> None:
    bpy.context.scene.frame_set(frame)
    bones = list(arm.pose.bones)
    for index, bone in enumerate(bones):
        amount = (index + 1) / len(bones)
        bone.rotation_mode = "XYZ"
        bone.rotation_euler = (curl * amount, 0.0, side * amount)
        bone.keyframe_insert("rotation_euler", frame=frame)


def animate(root: bpy.types.Object, trunk: bpy.types.Object, head: bpy.types.Object, hips: list[dict]) -> None:
    for frame, location, _trunk_rotation, head_rotation in POSES:
        key_pose(root, frame, location=location)
        key_pose(head, frame, rotation=head_rotation)
    for frame, curl, side in TRUNK_CURL:
        key_trunk(trunk, frame, curl, side)
    for frame in range(1, 721, 6):
        walking = 120 <= frame <= 360
        bpy.context.scene.frame_set(frame)
        for hip in hips:
            swing = 0.36 * math.sin((frame - 120) / 12.0 * math.pi + hip["phase"]) if walking else 0.0
            hip["obj"].rotation_euler = (swing, 0.0, 0.0)
            hip["obj"].keyframe_insert("rotation_euler", frame=frame)
    ease(root)
    ease(head)
    ease(trunk)
    for hip in hips:
        ease(hip["obj"])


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
        scene.view_settings.look = "AgX - Medium High Contrast"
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
    enable_nodes(world)
    background = world.node_tree.nodes.get("Background")
    if background is not None:
        background.inputs[0].default_value = color_of(plan, "environment", "sky")
        background.inputs[1].default_value = 0.55

    build_garden(plan)
    root, trunk, head, hips = build_benny(plan)
    animate(root, trunk, head, hips)

    bpy.ops.object.light_add(type="SUN", location=(5.5, -4.5, 9))
    sun = bpy.context.active_object
    sun.name = "GardenSun"
    sun.data.energy = 4.2
    sun.data.color = (1.0, 0.95, 0.84)
    sun.rotation_euler = (0.85, 0.12, 0.55)
    if hasattr(sun.data, "angle"):
        sun.data.angle = 0.28
    if hasattr(sun.data, "use_shadow"):
        sun.data.use_shadow = True
    bpy.ops.object.light_add(type="AREA", location=(1.4, 4.8, 3.2))
    fill = bpy.context.active_object
    fill.data.energy = 180
    fill.data.size = 6
    fill.data.color = (0.85, 0.91, 1.0)
    bpy.ops.object.light_add(type="AREA", location=(-2.4, -2.2, 2.6))
    rim = bpy.context.active_object
    rim.data.energy = 70
    rim.data.size = 2.5
    rim.data.color = (1.0, 0.9, 0.75)

    bpy.ops.object.camera_add()
    camera = bpy.context.active_object
    camera.name = "EpisodeCamera"
    camera.data.lens = 40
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
        scene.render.use_persistent_data = True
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
