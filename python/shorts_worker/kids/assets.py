"""Reusable garden characters. Colors match the kids desk library."""

from __future__ import annotations

import math

try:
    import bpy
except ImportError:
    bpy = None

BENNY = {
    "skin": (0.63, 0.70, 0.76, 1.0),
    "inner": (0.86, 0.62, 0.66, 1.0),
    "white": (0.95, 0.95, 0.93, 1.0),
    "eye": (0.08, 0.08, 0.09, 1.0),
}
PIP = {"body": (0.95, 0.82, 0.20, 1.0), "beak": (0.92, 0.45, 0.15, 1.0), "eye": (0.08, 0.08, 0.09, 1.0)}
MOMO = {"fur": (0.93, 0.93, 0.90, 1.0), "patch": (0.08, 0.08, 0.08, 1.0), "eye": (0.05, 0.05, 0.05, 1.0)}
LULU = {"fur": (0.94, 0.86, 0.74, 1.0), "nose": (0.90, 0.55, 0.58, 1.0), "eye": (0.08, 0.08, 0.09, 1.0)}
GARDEN = {
    "ground": (0.34, 0.58, 0.28, 1.0),
    "path": (0.72, 0.58, 0.36, 1.0),
    "bark": (0.45, 0.30, 0.18, 1.0),
    "leaf": (0.22, 0.55, 0.24, 1.0),
    "flower": (0.95, 0.78, 0.18, 1.0),
    "sky": (0.55, 0.78, 0.95, 1.0),
}

# Scale is applied on the mouth empty. Z is up, so the third value opens the mouth.
MOUTH = {
    "rest": (1.2, 0.55, 0.28),
    "small": (1.1, 0.6, 0.55),
    "ah": (0.95, 0.7, 1.15),
    "ee": (1.45, 0.5, 0.42),
    "oh": (0.8, 0.65, 0.95),
    "closed": (1.25, 0.45, 0.16),
    "teeth": (1.15, 0.5, 0.38),
}

PIP_START = (-5.4, -1.5, 3.7)
MOMO_START = (5.5, -0.8, 0.0)
LULU_START = (-5.3, 1.8, 0.0)


def _require():
    if bpy is None:
        raise SystemExit("Character assets build inside Blender. No picture was rendered.")


def material(name: str, color: tuple[float, float, float, float], roughness: float) -> bpy.types.Material:
    _require()
    made = bpy.data.materials.new(name)
    shader = made.node_tree.nodes.get("Principled BSDF") if made.node_tree else None
    if shader is None:
        raise SystemExit(f"Material {name} has no surface shader.")
    shader.inputs["Base Color"].default_value = color
    shader.inputs["Roughness"].default_value = roughness
    return made


def smooth(obj: bpy.types.Object) -> None:
    mesh = obj.data
    if mesh is not None and hasattr(mesh, "polygons"):
        for polygon in mesh.polygons:
            polygon.use_smooth = True


def primitive(kind: str, name: str, **kwargs) -> bpy.types.Object:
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
    bpy.context.view_layer.update()
    world = child.matrix_world.copy()
    child.parent = parent
    child.matrix_world = world
    bpy.context.view_layer.update()


def part(kind: str, name: str, surface: bpy.types.Material, owner: bpy.types.Object, **kwargs) -> bpy.types.Object:
    obj = primitive(kind, name, **kwargs)
    obj.data.materials.append(surface)
    parent_keep(obj, owner)
    return obj


def trunk(surface: bpy.types.Material, head: bpy.types.Object) -> bpy.types.Object:
    import bmesh
    from mathutils import Vector

    count = 6
    points = []
    radii = []
    for index in range(count):
        blend = index / (count - 1)
        points.append(Vector((0.0, 0.55 + math.sin(blend) * 0.16, 1.16 - blend * 0.55)))
        radii.append(0.12 * (1 - blend) + 0.04 * blend)
    mesh = bpy.data.meshes.new("BennyTrunkMesh")
    bm = bmesh.new()
    rings = []
    segments = 12
    for index, (point, radius) in enumerate(zip(points, radii)):
        if index == 0:
            direction = (points[1] - points[0]).normalized()
        elif index == count - 1:
            direction = (points[-1] - points[-2]).normalized()
        else:
            direction = (points[index + 1] - points[index - 1]).normalized()
        side = direction.cross(Vector((0.0, 0.0, 1.0)))
        if side.length < 0.001:
            side = direction.cross(Vector((1.0, 0.0, 0.0)))
        side.normalize()
        up = side.cross(direction).normalized()
        ring = []
        for segment in range(segments):
            angle = (segment / segments) * math.tau
            ring.append(bm.verts.new(point + side * (math.cos(angle) * radius) + up * (math.sin(angle) * radius)))
        rings.append(ring)
    for earlier, later in zip(rings, rings[1:]):
        for segment in range(segments):
            nxt = (segment + 1) % segments
            bm.faces.new((earlier[segment], earlier[nxt], later[nxt], later[segment]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))
    bm.to_mesh(mesh)
    indexes = [[vertex.index for vertex in ring] for ring in rings]
    bm.free()
    mesh.materials.append(surface)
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
        if previous is not None:
            bone.parent = previous
            bone.use_connect = True
        previous = bone
    bpy.ops.object.mode_set(mode="OBJECT")
    groups = [obj.vertex_groups.new(name=f"Trunk{index}") for index in range(count - 1)]
    for ring_index, verts in enumerate(indexes):
        if ring_index <= 0:
            groups[0].add(verts, 1.0, "REPLACE")
        elif ring_index >= count - 1:
            groups[-1].add(verts, 1.0, "REPLACE")
        else:
            groups[ring_index - 1].add(verts, 0.5, "REPLACE")
            groups[ring_index].add(verts, 0.5, "REPLACE")
    obj.modifiers.new("TrunkBend", "ARMATURE").object = arm
    parent_keep(arm, head)
    parent_keep(obj, arm)
    return arm


def build_benny() -> dict:
    skin = material("BennySkin", BENNY["skin"], 0.58)
    inner = material("BennyInner", BENNY["inner"], 0.48)
    white = material("BennyWhite", BENNY["white"], 0.22)
    pupil = material("BennyPupil", BENNY["eye"], 0.18)
    mouth_color = material("BennyMouth", (0.22, 0.08, 0.12, 1.0), 0.45)
    root = empty("Benny", (0.0, 0.0, 0.0))
    head = empty("BennyHead", (0.0, 0.08, 1.42))
    body = part("primitive_uv_sphere_add", "BennyBody", skin, root, segments=32, ring_count=16, radius=0.58, location=(0.0, 0.0, 0.76))
    body.scale = (1.06, 0.92, 0.9)
    part("primitive_uv_sphere_add", "BennyHeadMesh", skin, head, segments=32, ring_count=16, radius=0.4, location=(0.0, 0.16, 1.48))
    for side, sign in (("L", -1.0), ("R", 1.0)):
        ear = part("primitive_uv_sphere_add", f"BennyEar{side}", skin, head, segments=24, ring_count=12, radius=0.3, location=(sign * 0.55, 0.05, 1.55))
        ear.scale = (1.0, 0.16, 1.25)
        inner_ear = part("primitive_uv_sphere_add", f"BennyInner{side}", inner, head, segments=16, ring_count=8, radius=0.18, location=(sign * 0.5, 0.12, 1.53))
        inner_ear.scale = (0.9, 0.16, 1.0)
        part("primitive_uv_sphere_add", f"BennyEye{side}", white, head, segments=16, ring_count=8, radius=0.09, location=(sign * 0.15, 0.48, 1.55))
        part("primitive_uv_sphere_add", f"BennyPupil{side}", pupil, head, segments=12, ring_count=8, radius=0.045, location=(sign * 0.15, 0.55, 1.56))
        hip = empty(f"BennyHip{side}", (sign * 0.26, 0.05, 0.48))
        parent_keep(hip, root)
        leg = part("primitive_uv_sphere_add", f"BennyLeg{side}", skin, hip, segments=16, ring_count=8, radius=0.12, location=(sign * 0.26, 0.05, 0.32))
        leg.scale = (0.85, 0.85, 1.3)
        part("primitive_uv_sphere_add", f"BennyFoot{side}", skin, hip, segments=12, ring_count=8, radius=0.11, location=(sign * 0.26, 0.1, 0.12))
    smile = part("primitive_uv_sphere_add", "BennySmile", mouth_color, head, segments=16, ring_count=8, radius=0.11, location=(0.0, 0.62, 1.36))
    smile.scale = MOUTH["rest"]
    mouth = smile
    arm = trunk(skin, head)
    parent_keep(head, root)
    return {"root": root, "head": head, "mouth": mouth, "trunk": arm}


def _shift(origin: tuple[float, float, float], offset: tuple[float, float, float]) -> tuple[float, float, float]:
    return (origin[0] + offset[0], origin[1] + offset[1], origin[2] + offset[2])


def build_pip() -> dict:
    origin = PIP_START
    body = material("PipBody", PIP["body"], 0.45)
    beak_color = material("PipBeak", PIP["beak"], 0.4)
    eye = material("PipEye", PIP["eye"], 0.2)
    white = material("PipWhite", BENNY["white"], 0.2)
    root = empty("Pip", origin)
    part("primitive_uv_sphere_add", "PipBody", body, root, segments=24, ring_count=12, radius=0.22, location=origin)
    part("primitive_uv_sphere_add", "PipHead", body, root, segments=20, ring_count=10, radius=0.16, location=_shift(origin, (0.0, 0.18, 0.18)))
    beak = part("primitive_cone_add", "PipBeak", beak_color, root, radius1=0.05, radius2=0.0, depth=0.16, location=_shift(origin, (0.0, 0.4, 0.16)))
    beak.rotation_euler = (1.57, 0.0, 0.0)
    part("primitive_uv_sphere_add", "PipEyeL", white, root, segments=12, ring_count=6, radius=0.04, location=_shift(origin, (-0.1, 0.28, 0.24)))
    part("primitive_uv_sphere_add", "PipEyeR", white, root, segments=12, ring_count=6, radius=0.04, location=_shift(origin, (0.1, 0.28, 0.24)))
    part("primitive_uv_sphere_add", "PipPupilL", eye, root, segments=8, ring_count=6, radius=0.02, location=_shift(origin, (-0.1, 0.32, 0.25)))
    part("primitive_uv_sphere_add", "PipPupilR", eye, root, segments=8, ring_count=6, radius=0.02, location=_shift(origin, (0.1, 0.32, 0.25)))
    left_at = _shift(origin, (-0.32, 0.02, 0.02))
    right_at = _shift(origin, (0.32, 0.02, 0.02))
    wing_l = empty("PipWingL", left_at)
    wing_r = empty("PipWingR", right_at)
    parent_keep(wing_l, root)
    parent_keep(wing_r, root)
    left = part("primitive_uv_sphere_add", "PipWingMeshL", body, wing_l, segments=12, ring_count=8, radius=0.13, location=left_at)
    right = part("primitive_uv_sphere_add", "PipWingMeshR", body, wing_r, segments=12, ring_count=8, radius=0.13, location=right_at)
    left.scale = (0.7, 1.45, 0.42)
    right.scale = (0.7, 1.45, 0.42)
    return {"root": root, "wings": (wing_l, wing_r)}


def build_momo() -> dict:
    origin = MOMO_START
    fur = material("MomoFur", MOMO["fur"], 0.62)
    patch = material("MomoPatch", MOMO["patch"], 0.5)
    root = empty("Momo", origin)
    part("primitive_uv_sphere_add", "MomoBody", fur, root, segments=28, ring_count=14, radius=0.42, location=_shift(origin, (0.0, 0.0, 0.55)))
    part("primitive_uv_sphere_add", "MomoHead", fur, root, segments=24, ring_count=12, radius=0.28, location=_shift(origin, (0.0, 0.13, 1.05)))
    for side, sign in (("L", -1.0), ("R", 1.0)):
        ear = part("primitive_uv_sphere_add", f"MomoEar{side}", patch, root, segments=12, ring_count=8, radius=0.1, location=_shift(origin, (sign * 0.18, 0.07, 1.32)))
        ear.scale = (0.85, 0.7, 1.15)
        part("primitive_uv_sphere_add", f"MomoPatch{side}", patch, root, segments=12, ring_count=8, radius=0.08, location=_shift(origin, (sign * 0.1, 0.32, 1.1)))
        part("primitive_uv_sphere_add", f"MomoEye{side}", material(f"MomoEye{side}", MOMO["eye"], 0.2), root, segments=10, ring_count=6, radius=0.03, location=_shift(origin, (sign * 0.1, 0.38, 1.12)))
        part("primitive_uv_sphere_add", f"MomoLeg{side}", patch, root, segments=12, ring_count=8, radius=0.1, location=_shift(origin, (sign * 0.18, 0.05, 0.16)))
    paws = []
    for side, sign in (("L", -1.0), ("R", 1.0)):
        at = _shift(origin, (sign * 0.38, 0.1, 0.64))
        paw = empty(f"MomoPaw{side}", at)
        parent_keep(paw, root)
        arm = part("primitive_uv_sphere_add", f"MomoArm{side}", patch, paw, segments=12, ring_count=8, radius=0.08, location=at)
        arm.scale = (0.62, 0.5, 1.28)
        arm.location = (0.0, 0.04, -0.14)
        paws.append(paw)
    return {"root": root, "paw": paws[1], "paws": tuple(paws)}


def build_lulu() -> dict:
    origin = LULU_START
    fur = material("LuluFur", LULU["fur"], 0.55)
    nose_color = material("LuluNose", LULU["nose"], 0.4)
    eye = material("LuluEye", LULU["eye"], 0.2)
    white = material("LuluWhite", BENNY["white"], 0.2)
    inner = material("LuluInner", BENNY["inner"], 0.45)
    root = empty("Lulu", origin)
    ears = empty("LuluEars", _shift(origin, (0.0, 0.1, 1.2)))
    parent_keep(ears, root)
    part("primitive_uv_sphere_add", "LuluBody", fur, root, segments=24, ring_count=12, radius=0.28, location=_shift(origin, (0.0, 0.0, 0.4)))
    part("primitive_uv_sphere_add", "LuluHead", fur, root, segments=20, ring_count=10, radius=0.2, location=_shift(origin, (0.0, 0.13, 0.78)))
    for side, sign in (("L", -1.0), ("R", 1.0)):
        ear = part("primitive_uv_sphere_add", f"LuluEar{side}", fur, ears, segments=12, ring_count=8, radius=0.06, location=_shift(origin, (sign * 0.08, 0.16, 1.08)))
        ear.scale = (0.55, 0.4, 2.5)
        inner_ear = part("primitive_uv_sphere_add", f"LuluInner{side}", inner, ears, segments=10, ring_count=6, radius=0.035, location=_shift(origin, (sign * 0.08, 0.2, 1.05)))
        inner_ear.scale = (0.4, 0.25, 2.0)
        part("primitive_uv_sphere_add", f"LuluEye{side}", white, root, segments=10, ring_count=6, radius=0.035, location=_shift(origin, (sign * 0.07, 0.28, 0.84)))
        part("primitive_uv_sphere_add", f"LuluPupil{side}", eye, root, segments=8, ring_count=6, radius=0.016, location=_shift(origin, (sign * 0.07, 0.31, 0.85)))
    part("primitive_uv_sphere_add", "LuluNose", nose_color, root, segments=10, ring_count=6, radius=0.035, location=_shift(origin, (0.0, 0.32, 0.74)))
    return {"root": root, "ears": ears}


def build_garden() -> None:
    ground_color = material("GardenGround", GARDEN["ground"], 0.9)
    path_color = material("GardenPath", GARDEN["path"], 0.86)
    bark = material("GardenBark", GARDEN["bark"], 0.75)
    leaf = material("GardenLeaf", GARDEN["leaf"], 0.6)
    flower = material("GardenFlower", GARDEN["flower"], 0.4)
    ground = primitive("primitive_plane_add", "GardenGround", size=36, location=(0, 1.0, 0))
    ground.data.materials.append(ground_color)
    path = primitive("primitive_cube_add", "GardenPath", size=1, location=(0, 0.8, 0.02))
    path.scale = (1.2, 4.6, 0.03)
    path.data.materials.append(path_color)
    for index, (x, y) in enumerate(((-2.15, -4.6), (2.25, -4.3), (0.05, -5.5))):
        tree = primitive("primitive_cylinder_add", f"GardenTrunk{index + 1}", radius=0.13, depth=1.15, location=(x, y, 0.58))
        tree.data.materials.append(bark)
        canopy = primitive("primitive_uv_sphere_add", f"GardenCanopy{index + 1}", segments=20, ring_count=10, radius=0.52, location=(x, y, 1.22))
        canopy.data.materials.append(leaf)
    for index, (x, y) in enumerate(((-1.55, 1.7), (1.65, 1.55))):
        bush = primitive("primitive_uv_sphere_add", f"GardenBush{index + 1}", segments=16, ring_count=8, radius=0.32, location=(x, y, 0.24))
        bush.scale = (1.2, 1.1, 0.7)
        bush.data.materials.append(leaf)
    stem = primitive("primitive_cylinder_add", "GardenStem", radius=0.02, depth=0.28, location=(0.85, 1.15, 0.14))
    stem.data.materials.append(leaf)
    for index in range(5):
        angle = (index / 5) * math.tau
        petal = primitive(
            "primitive_uv_sphere_add",
            f"GardenPetal{index + 1}",
            segments=10,
            ring_count=6,
            radius=0.055,
            location=(0.85 + math.cos(angle) * 0.07, 1.15 + math.sin(angle) * 0.07, 0.32),
        )
        petal.data.materials.append(flower)
