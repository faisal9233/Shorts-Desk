"""Reusable garden characters. Colors match the kids desk library."""

from __future__ import annotations

import math

try:
    import bpy
except ImportError:
    bpy = None

BUNNY = {
    "fur": (0.96, 0.50, 0.38, 1.0),
    "belly": (0.99, 0.84, 0.74, 1.0),
    "inner": (0.92, 0.34, 0.42, 1.0),
    "nose": (0.82, 0.28, 0.34, 1.0),
    "white": (0.97, 0.97, 0.95, 1.0),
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


def build_bunny() -> dict:
    """Peach garden bunny. Long ears, a round nose, short paws, and a fluffy tail."""
    fur = material("BunnyFur", BUNNY["fur"], 0.55)
    belly_color = material("BunnyBelly", BUNNY["belly"], 0.5)
    inner = material("BunnyInner", BUNNY["inner"], 0.45)
    nose_color = material("BunnyNose", BUNNY["nose"], 0.4)
    white = material("BunnyWhite", BUNNY["white"], 0.22)
    pupil = material("BunnyPupil", BUNNY["eye"], 0.18)
    mouth_color = material("BunnyMouth", (0.55, 0.22, 0.28, 1.0), 0.45)
    root = empty("Bunny", (0.0, 0.0, 0.0))
    head = empty("BunnyHead", (0.0, 0.08, 0.92))
    parent_keep(head, root)
    body = part("primitive_uv_sphere_add", "BunnyBody", fur, root, segments=28, ring_count=14, radius=0.42, location=(0.0, 0.0, 0.5))
    body.scale = (1.02, 0.92, 0.96)
    part("primitive_uv_sphere_add", "BunnyBelly", belly_color, root, segments=20, ring_count=10, radius=0.24, location=(0.0, 0.22, 0.46))
    part("primitive_uv_sphere_add", "BunnyHeadMesh", fur, head, segments=28, ring_count=14, radius=0.3, location=(0.0, 0.1, 0.98))
    ears = empty("BunnyEars", (0.0, 0.02, 1.22))
    parent_keep(ears, head)
    lids = []
    paws = []
    for side, sign in (("L", -1.0), ("R", 1.0)):
        ear = part("primitive_uv_sphere_add", f"BunnyEar{side}", fur, ears, segments=16, ring_count=8, radius=0.07, location=(sign * 0.12, 0.0, 1.52))
        ear.scale = (0.7, 0.36, 3.8)
        inner_ear = part("primitive_uv_sphere_add", f"BunnyInner{side}", inner, ears, segments=12, ring_count=6, radius=0.04, location=(sign * 0.12, 0.03, 1.5))
        inner_ear.scale = (0.48, 0.2, 3.0)
        part("primitive_uv_sphere_add", f"BunnyEye{side}", white, head, segments=16, ring_count=8, radius=0.075, location=(sign * 0.11, 0.32, 1.04))
        part("primitive_uv_sphere_add", f"BunnyPupil{side}", pupil, head, segments=12, ring_count=6, radius=0.038, location=(sign * 0.11, 0.36, 1.045))
        lid = part("primitive_uv_sphere_add", f"BunnyLid{side}", fur, head, segments=12, ring_count=6, radius=0.09, location=(sign * 0.11, 0.46, 1.18))
        lid.scale = (1.15, 0.22, 0.2)
        lids.append(lid)
        hip = empty(f"BunnyHip{side}", (sign * 0.16, 0.04, 0.22))
        parent_keep(hip, root)
        foot = part("primitive_uv_sphere_add", f"BunnyFoot{side}", fur, hip, segments=12, ring_count=8, radius=0.09, location=(sign * 0.16, 0.08, 0.1))
        foot.scale = (0.85, 1.15, 0.55)
        paw = empty(f"BunnyPaw{side}", (sign * 0.32, 0.08, 0.48))
        parent_keep(paw, root)
        arm = part("primitive_uv_sphere_add", f"BunnyPawMesh{side}", fur, paw, segments=12, ring_count=8, radius=0.07, location=(sign * 0.32, 0.08, 0.48))
        arm.scale = (0.8, 0.7, 0.85)
        paws.append(paw)
    part("primitive_uv_sphere_add", "BunnyNose", nose_color, head, segments=12, ring_count=6, radius=0.045, location=(0.0, 0.38, 0.92))
    smile = part("primitive_uv_sphere_add", "BunnySmile", mouth_color, head, segments=14, ring_count=8, radius=0.07, location=(0.0, 0.36, 0.82))
    smile.scale = MOUTH["rest"]
    tail_empty = empty("BunnyTail", (-0.5, -0.02, 0.36))
    parent_keep(tail_empty, root)
    tail = part("primitive_uv_sphere_add", "BunnyTailMesh", belly_color, tail_empty, segments=14, ring_count=8, radius=0.12, location=(-0.5, -0.02, 0.36))
    tail.scale = (1.05, 0.85, 0.9)
    return {"root": root, "head": head, "mouth": smile, "ears": ears, "lids": tuple(lids), "paws": tuple(paws), "tail": tail_empty}


def _shift(origin: tuple[float, float, float], offset: tuple[float, float, float]) -> tuple[float, float, float]:
    return (origin[0] + offset[0], origin[1] + offset[1], origin[2] + offset[2])


def build_pip() -> dict:
    origin = PIP_START
    body = material("PipBody", PIP["body"], 0.45)
    beak_color = material("PipBeak", PIP["beak"], 0.4)
    eye = material("PipEye", PIP["eye"], 0.2)
    white = material("PipWhite", BUNNY["white"], 0.2)
    root = empty("Pip", origin)
    part("primitive_uv_sphere_add", "PipBody", body, root, segments=24, ring_count=12, radius=0.22, location=origin)
    part("primitive_uv_sphere_add", "PipHead", body, root, segments=20, ring_count=10, radius=0.16, location=_shift(origin, (0.0, 0.18, 0.18)))
    beak = part("primitive_cone_add", "PipBeak", beak_color, root, radius1=0.05, radius2=0.0, depth=0.16, location=_shift(origin, (0.0, 0.4, 0.16)))
    beak.rotation_euler = (1.57, 0.0, 0.0)
    part("primitive_uv_sphere_add", "PipEyeL", white, root, segments=12, ring_count=6, radius=0.04, location=_shift(origin, (-0.1, 0.28, 0.24)))
    part("primitive_uv_sphere_add", "PipEyeR", white, root, segments=12, ring_count=6, radius=0.04, location=_shift(origin, (0.1, 0.28, 0.24)))
    part("primitive_uv_sphere_add", "PipPupilL", eye, root, segments=8, ring_count=6, radius=0.02, location=_shift(origin, (-0.1, 0.32, 0.25)))
    part("primitive_uv_sphere_add", "PipPupilR", eye, root, segments=8, ring_count=6, radius=0.02, location=_shift(origin, (0.1, 0.32, 0.25)))
    left_at = _shift(origin, (-0.22, 0.04, 0.04))
    right_at = _shift(origin, (0.22, 0.04, 0.04))
    wing_l = empty("PipWingL", left_at)
    wing_r = empty("PipWingR", right_at)
    parent_keep(wing_l, root)
    parent_keep(wing_r, root)
    left = part("primitive_uv_sphere_add", "PipWingMeshL", body, wing_l, segments=12, ring_count=8, radius=0.13, location=left_at)
    right = part("primitive_uv_sphere_add", "PipWingMeshR", body, wing_r, segments=12, ring_count=8, radius=0.13, location=right_at)
    left.scale = (0.55, 1.65, 0.32)
    right.scale = (0.55, 1.65, 0.32)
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
    white = material("LuluWhite", BUNNY["white"], 0.2)
    inner = material("LuluInner", BUNNY["inner"], 0.45)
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
        tree = primitive("primitive_cylinder_add", f"GardenTree{index + 1}", radius=0.13, depth=1.15, location=(x, y, 0.58))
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
