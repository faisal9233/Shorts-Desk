"""Reusable character rigs for the kids studio (Blender only).

Bunny, Pip, Momo, and Lulu keep the colours of the original garden library
(python/shorts_worker/kids/assets.py) and the kids desk library, so the friends
look the same in every episode. Each rig is a set of pivots (body, head, eyes,
brows, mouth, ears, arms, feet, tail, wings) that `apply_pose` drives from the
numbers in motion.py.

Fixed outfits, so the friends are recognisable in every shot:
- Bunny: peach fur, cream belly, blue scarf.
- Lulu: cream fur, pink bow between her ears.
- Momo: panda black and white, orange bandana.
- Pip: yellow bird, white belly, orange beak.
"""

from __future__ import annotations

import math

try:
    import bmesh
    import bpy
except ImportError:  # imported by tests outside Blender
    bpy = None
    bmesh = None

from shorts_worker.kids.assets import BUNNY, LULU, MOMO, PIP

PALETTE = {
    "bunny": {**{k: v for k, v in BUNNY.items()}, "scarf": (0.16, 0.42, 0.9, 1.0), "brow": (0.62, 0.28, 0.2, 1.0)},
    "lulu": {**{k: v for k, v in LULU.items()}, "belly": (1.0, 0.95, 0.88, 1.0), "inner": BUNNY["inner"], "bow": (0.95, 0.35, 0.6, 1.0), "brow": (0.6, 0.48, 0.38, 1.0)},
    "momo": {**{k: v for k, v in MOMO.items()}, "scarf": (0.98, 0.5, 0.12, 1.0)},
    "pip": {**{k: v for k, v in PIP.items()}, "belly": (1.0, 0.97, 0.85, 1.0)},
}
SCALE = {"bunny": 1.0, "lulu": 0.82, "momo": 1.18, "pip": 1.0}

_MESHES: dict = {}
_MATERIALS: dict = {}


def reset_caches() -> None:
    _MESHES.clear()
    _MATERIALS.clear()


def _set(shader, names, value) -> None:
    """Set the first input that exists (socket names differ between Blender versions)."""
    for socket in names:
        if socket in shader.inputs:
            shader.inputs[socket].default_value = value
            return


def _fur(made, shader, color) -> None:
    """Soft, velvety cartoon fur: fine fuzz bump, gentle colour variation, sheen and a little subsurface."""
    tree = made.node_tree
    coords = tree.nodes.new("ShaderNodeTexCoord")
    fuzz = tree.nodes.new("ShaderNodeTexNoise")
    fuzz.inputs["Scale"].default_value = 160.0
    fuzz.inputs["Detail"].default_value = 4.0
    tree.links.new(coords.outputs["Object"], fuzz.inputs["Vector"])
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.01
    tree.links.new(fuzz.outputs["Fac"], bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    patches = tree.nodes.new("ShaderNodeTexNoise")
    patches.inputs["Scale"].default_value = 5.0
    tree.links.new(coords.outputs["Object"], patches.inputs["Vector"])
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    r, g, b, a = color
    ramp.color_ramp.elements[0].color = (r * 0.9, g * 0.9, b * 0.9, a)
    ramp.color_ramp.elements[1].color = (min(1.0, r * 1.04), min(1.0, g * 1.04), min(1.0, b * 1.04), a)
    tree.links.new(patches.outputs["Fac"], ramp.inputs["Fac"])
    tree.links.new(ramp.outputs["Color"], shader.inputs["Base Color"])
    _set(shader, ("Sheen Weight", "Sheen"), 0.8)
    _set(shader, ("Sheen Roughness",), 0.35)
    _set(shader, ("Sheen Tint",), (1.0, 1.0, 1.0, 1.0))
    _set(shader, ("Subsurface Weight", "Subsurface"), 0.08)
    _set(shader, ("Subsurface Radius",), (0.06, 0.03, 0.02))
    _set(shader, ("Subsurface Scale",), 0.05)


def material(name: str, color, roughness: float = 0.5, emission: float = 0.0, sheen: float = 0.0, kind: str = "plain"):
    """kind: plain, fur (velvety fuzz), gloss (wet eye / shiny nose with a clear coat), cloth (soft fabric)."""
    key = (name, tuple(color), roughness, emission, kind)
    if key in _MATERIALS:
        return _MATERIALS[key]
    made = bpy.data.materials.new(name)
    made.use_nodes = True
    shader = made.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = color
    shader.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in shader.inputs:
        shader.inputs["Specular IOR Level"].default_value = 0.3
    if emission > 0:
        for socket in ("Emission Color", "Emission"):
            if socket in shader.inputs:
                shader.inputs[socket].default_value = color
                break
        if "Emission Strength" in shader.inputs:
            shader.inputs["Emission Strength"].default_value = emission
    if sheen > 0:
        for socket in ("Sheen Weight", "Sheen"):
            if socket in shader.inputs:
                shader.inputs[socket].default_value = sheen * 0.35
                break
    if kind == "fur":
        _fur(made, shader, color)
    elif kind == "gloss":
        _set(shader, ("Coat Weight", "Clearcoat"), 1.0)
        _set(shader, ("Coat Roughness", "Clearcoat Roughness"), 0.03)
        _set(shader, ("Specular IOR Level",), 0.6)
    elif kind == "cloth":
        _set(shader, ("Sheen Weight", "Sheen"), 0.6)
        _set(shader, ("Sheen Roughness",), 0.5)
    _MATERIALS[key] = made
    return made


def _smooth(mesh) -> None:
    for polygon in mesh.polygons:
        polygon.use_smooth = True


def mesh_sphere(segments: int = 24, rings: int = 12):
    key = ("sphere", segments, rings)
    if key not in _MESHES:
        mesh = bpy.data.meshes.new(f"Sphere{segments}")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=rings, radius=1.0)
        bm.to_mesh(mesh)
        bm.free()
        _smooth(mesh)
        _MESHES[key] = mesh
    return _MESHES[key]


def mesh_cone(r1: float, r2: float, segments: int = 20):
    key = ("cone", r1, r2, segments)
    if key not in _MESHES:
        mesh = bpy.data.meshes.new("Cone")
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments, radius1=r1, radius2=r2, depth=1.0)
        bm.to_mesh(mesh)
        bm.free()
        _smooth(mesh)
        _MESHES[key] = mesh
    return _MESHES[key]


def mesh_cube():
    key = ("cube",)
    if key not in _MESHES:
        mesh = bpy.data.meshes.new("Cube")
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bm.to_mesh(mesh)
        bm.free()
        _MESHES[key] = mesh
    return _MESHES[key]


def mesh_arc(major: float = 1.0, minor: float = 0.18, segments: int = 16):
    """The lower half of a torus: a U-shaped smile line."""
    key = ("arc", major, minor, segments)
    if key not in _MESHES:
        mesh = bpy.data.meshes.new("Arc")
        bm = bmesh.new()
        rings = []
        for index in range(segments + 1):
            angle = math.pi + math.pi * index / segments
            ring = []
            for step in range(8):
                around = 2 * math.pi * step / 8
                radius = major + minor * math.cos(around)
                ring.append(bm.verts.new((radius * math.cos(angle), minor * math.sin(around), radius * math.sin(angle))))
            rings.append(ring)
        for a, b in zip(rings, rings[1:]):
            for step in range(8):
                bm.faces.new((a[step], a[(step + 1) % 8], b[(step + 1) % 8], b[step]))
        bm.to_mesh(mesh)
        bm.free()
        _smooth(mesh)
        _MESHES[key] = mesh
    return _MESHES[key]


def obj(name: str, mesh, surface, location=(0, 0, 0), scale=(1, 1, 1), rotation=(0, 0, 0), parent=None):
    """An object that shares `mesh`, with its own material in an object-linked slot."""
    made = bpy.data.objects.new(name, mesh)
    if surface is not None and mesh is not None:
        if not mesh.materials:
            mesh.materials.append(surface)
        slot = made.material_slots[0]
        slot.link = "OBJECT"
        slot.material = surface
    made.location = location
    made.scale = scale
    made.rotation_euler = rotation
    bpy.context.scene.collection.objects.link(made)
    if parent is not None:
        made.parent = parent
    return made


def empty(name: str, location=(0, 0, 0), parent=None):
    made = bpy.data.objects.new(name, None)
    made.empty_display_type = "PLAIN_AXES"
    made.location = location
    bpy.context.scene.collection.objects.link(made)
    if parent is not None:
        made.parent = parent
    return made


def ball(name, radius, location, surface, parent, scale=(1, 1, 1), segments=24, rotation=(0, 0, 0)):
    segments = max(segments, 16) if segments < 24 else 48  # smooth silhouettes; tiny parts stay light
    rings = max(8, segments // 2)
    return obj(name, mesh_sphere(segments, rings), surface, location, tuple(radius * value for value in scale), rotation, parent)


def _eye(prefix: str, x: float, y: float, z: float, radius: float, parent, mats) -> object:
    pivot = empty(f"{prefix}Eye", (x, y, z), parent)
    ball(f"{prefix}EyeWhite", radius, (0, 0, 0), mats["white"], pivot, (0.92, 0.62, 1.12), segments=32)
    ball(f"{prefix}IrisRing", radius * 0.66, (0, radius * 0.47, 0.0), mats["ring"], pivot, (1.0, 0.5, 1.12), segments=32)
    ball(f"{prefix}Iris", radius * 0.6, (0, radius * 0.52, 0.0), mats["iris"], pivot, (1.0, 0.5, 1.12), segments=32)
    pupil = ball(f"{prefix}Pupil", radius * 0.34, (0, radius * 0.6, 0.0), mats["pupil"], pivot, (1.0, 0.5, 1.12), segments=32)
    ball(f"{prefix}Shine", radius * 0.2, (radius * 0.2, radius * 0.7, radius * 0.3), mats["shine"], pivot, (1.0, 0.5, 1.0), segments=16)
    ball(f"{prefix}Shine2", radius * 0.09, (-radius * 0.2, radius * 0.7, -radius * 0.22), mats["shine"], pivot, (1.0, 0.5, 1.0), segments=12)
    pivot["pupil"] = pupil.name
    return pivot


IRIS = {
    # each friend's own eye colour, the same in every episode
    "Bunny": (0.36, 0.2, 0.08, 1.0),
    "Lulu": (0.16, 0.42, 0.78, 1.0),
    "Momo": (0.3, 0.17, 0.07, 1.0),
    "Pip": (0.12, 0.08, 0.05, 1.0),
}


def _shared(name_prefix: str, colors: dict) -> dict:
    iris = IRIS.get(name_prefix, (0.3, 0.2, 0.1, 1.0))
    return {
        "white": material(f"{name_prefix}White", (0.97, 0.97, 0.96, 1.0), 0.08, kind="gloss"),
        "ring": material(f"{name_prefix}IrisRing", tuple(c * 0.35 for c in iris[:3]) + (1.0,), 0.2, kind="gloss"),
        "iris": material(f"{name_prefix}Iris", iris, 0.15, kind="gloss"),
        "pupil": material(f"{name_prefix}Pupil", (0.01, 0.01, 0.012, 1.0), 0.05, kind="gloss"),
        "shine": material(f"{name_prefix}Shine", (1.0, 1.0, 1.0, 1.0), 0.1, emission=4.0),
        "mouth": material(f"{name_prefix}Mouth", (0.2, 0.035, 0.05, 1.0), 0.35),
        "blush": material(f"{name_prefix}Blush", (1.0, 0.55, 0.6, 1.0), 0.6),
    }


def build_rabbit(who: str) -> dict:
    """Bunny and Lulu share one rabbit rig. Lulu is smaller and wears a pink bow."""
    colors = PALETTE[who]
    s = SCALE[who]
    prefix = who.capitalize()
    fur = material(f"{prefix}Fur", colors["fur"], 0.7, kind="fur")
    belly = material(f"{prefix}Belly", colors.get("belly", (1.0, 0.92, 0.85, 1.0)), 0.7, kind="fur")
    inner = material(f"{prefix}Inner", colors.get("inner", BUNNY["inner"]), 0.5)
    nose = material(f"{prefix}Nose", colors.get("nose", BUNNY["nose"]), 0.2, kind="gloss")
    brow_mat = material(f"{prefix}Brow", colors.get("brow", (0.5, 0.3, 0.25, 1.0)), 0.6)
    mats = _shared(prefix, colors)
    root = empty(prefix)
    root.scale = (s, s, s)
    body = empty(f"{prefix}Body", (0, 0, 0), root)
    ball(f"{prefix}Torso", 0.4, (0, 0, 0.46), fur, body, (1.0, 0.9, 1.05))
    ball(f"{prefix}TummyPatch", 0.27, (0, 0.2, 0.42), belly, body, (1.0, 0.55, 1.1))
    if who == "bunny":
        scarf = material("BunnyScarf", colors["scarf"], 0.75, kind="cloth")
        obj("BunnyScarfRing", mesh_arc(1.0, 0.22, 20), scarf, (0, 0.0, 0.78), (0.27, 0.27, 0.27), (0, 0, 0), body).rotation_euler = (math.pi / 2, 0, 0)
        obj("BunnyScarfBand", mesh_arc(1.0, 0.22, 20), scarf, (0, 0.0, 0.78), (0.27, 0.27, 0.27), (-math.pi / 2, 0, 0), body)
        ball("BunnyScarfKnot", 0.07, (0.08, 0.27, 0.74), scarf, body, (1.0, 0.7, 0.9))
        ball("BunnyScarfTail", 0.06, (0.13, 0.27, 0.62), scarf, body, (0.8, 0.5, 1.6))
    head = empty(f"{prefix}Head", (0, 0.03, 0.82), body)
    ball(f"{prefix}HeadMesh", 0.34, (0, 0.03, 0.27), fur, head, (1.06, 0.95, 0.95))
    ball(f"{prefix}Muzzle", 0.14, (0, 0.25, 0.17), belly, head, (1.25, 0.8, 0.78))
    ball(f"{prefix}Nose", 0.048, (0, 0.36, 0.23), nose, head, (1.2, 0.9, 0.85))
    for side, sign in (("L", -1), ("R", 1)):
        ball(f"{prefix}Cheek{side}", 0.06, (sign * 0.2, 0.25, 0.17), mats["blush"], head, (1.0, 0.5, 0.7))
    eyes = [_eye(f"{prefix}{side}", sign * 0.125, 0.25, 0.33, 0.09, head, mats) for side, sign in (("L", -1), ("R", 1))]
    brows = []
    for side, sign in (("L", -1), ("R", 1)):
        brow = empty(f"{prefix}Brow{side}", (sign * 0.125, 0.3, 0.46), head)
        ball(f"{prefix}BrowMesh{side}", 0.04, (0, 0, 0), brow_mat, brow, (1.8, 0.5, 0.45))
        brows.append(brow)
    mouth = empty(f"{prefix}Mouth", (0, 0.33, 0.09), head)
    mouth_open = ball(f"{prefix}MouthOpen", 0.06, (0, 0, 0), mats["mouth"], mouth, (1.0, 0.5, 0.18))
    smile = obj(f"{prefix}Smile", mesh_arc(1.0, 0.2, 16), mats["mouth"], (0, 0.345, 0.13), (0.07, 0.07, 0.07), (0, 0, 0), head)
    ears = []
    for side, sign in (("L", -1), ("R", 1)):
        ear = empty(f"{prefix}Ear{side}", (sign * 0.13, -0.02, 0.52), head)
        ball(f"{prefix}EarMesh{side}", 0.078, (0, 0, 0.27), fur, ear, (0.75, 0.38, 3.6))
        ball(f"{prefix}EarInner{side}", 0.05, (0, 0.03, 0.26), inner, ear, (0.55, 0.22, 3.0))
        ears.append(ear)
    if who == "lulu":
        bow = material("LuluBow", colors["bow"], 0.45, kind="cloth")
        for side, sign in (("L", -1), ("R", 1)):
            ball(f"LuluBow{side}", 0.08, (sign * 0.08, 0.02, 0.6), bow, head, (1.3, 0.55, 0.9), rotation=(0, sign * 0.4, 0))
        ball("LuluBowKnot", 0.045, (0, 0.04, 0.6), bow, head)
    arms = []
    for side, sign in (("L", -1), ("R", 1)):
        arm = empty(f"{prefix}Arm{side}", (sign * 0.31, 0.05, 0.64), body)
        ball(f"{prefix}ArmMesh{side}", 0.085, (sign * 0.04, 0.03, -0.17), fur, arm, (0.8, 0.8, 1.9))
        ball(f"{prefix}Paw{side}", 0.07, (sign * 0.05, 0.05, -0.31), belly, arm, (0.9, 0.9, 0.8))
        arms.append(arm)
    feet = []
    for side, sign in (("L", -1), ("R", 1)):
        foot = empty(f"{prefix}Foot{side}", (sign * 0.17, 0.02, 0.2), root)
        ball(f"{prefix}FootMesh{side}", 0.1, (0.0, 0.08, -0.13), fur, foot, (0.85, 1.35, 0.6))
        ball(f"{prefix}FootPad{side}", 0.05, (0.0, 0.19, -0.15), belly, foot, (0.9, 0.5, 0.6))
        feet.append(foot)
    tail = empty(f"{prefix}Tail", (0, -0.38, 0.35), body)
    ball(f"{prefix}TailMesh", 0.12, (0, -0.03, 0), belly, tail, (1.0, 0.9, 0.95))
    return {"who": who, "root": root, "body": body, "head": head, "eyes": eyes, "brows": brows, "mouth": mouth_open, "smile": smile, "ears": ears, "arms": arms, "feet": feet, "tail": tail, "scale": s}


def build_momo() -> dict:
    colors = PALETTE["momo"]
    s = SCALE["momo"]
    fur = material("MomoFurV2", colors["fur"], 0.7, kind="fur")
    patch = material("MomoPatchV2", colors["patch"], 0.7, kind="fur")
    scarf = material("MomoScarf", colors["scarf"], 0.75, kind="cloth")
    mats = _shared("Momo", colors)
    root = empty("Momo")
    root.scale = (s, s, s)
    body = empty("MomoBody", (0, 0, 0), root)
    ball("MomoTorso", 0.44, (0, 0, 0.5), fur, body, (1.05, 0.95, 1.05))
    ball("MomoShoulders", 0.38, (0, -0.02, 0.62), patch, body, (1.12, 0.88, 0.45))
    obj("MomoBandana", mesh_arc(1.0, 0.24, 20), scarf, (0, 0.0, 0.8), (0.27, 0.27, 0.27), (math.pi / 2, 0, 0), body)
    obj("MomoBandanaBack", mesh_arc(1.0, 0.24, 20), scarf, (0, 0.0, 0.8), (0.27, 0.27, 0.27), (-math.pi / 2, 0, 0), body)
    ball("MomoBandanaTip", 0.1, (0, 0.27, 0.72), scarf, body, (1.0, 0.4, 0.9))
    head = empty("MomoHead", (0, 0.04, 0.86), body)
    ball("MomoHeadMesh", 0.33, (0, 0.03, 0.25), fur, head, (1.1, 0.98, 0.95))
    ball("MomoMuzzle", 0.13, (0, 0.27, 0.15), fur, head, (1.3, 0.8, 0.75))
    ball("MomoNose", 0.05, (0, 0.38, 0.2), material("MomoNoseGloss", (0.03, 0.03, 0.035, 1.0), 0.2, kind="gloss"), head, (1.3, 0.9, 0.8))
    for side, sign in (("L", -1), ("R", 1)):
        ball(f"MomoEarV2{side}", 0.11, (sign * 0.25, 0.0, 0.5), patch, head, (1.0, 0.7, 1.0))
        ball(f"MomoPatchV2{side}", 0.1, (sign * 0.13, 0.285, 0.3), patch, head, (0.95, 0.45, 1.2), rotation=(0, sign * -0.5, 0))
        ball(f"MomoCheek{side}", 0.05, (sign * 0.21, 0.27, 0.13), mats["blush"], head, (1.0, 0.5, 0.7))
    eyes = [_eye(f"Momo{side}", sign * 0.13, 0.315, 0.31, 0.06, head, mats) for side, sign in (("L", -1), ("R", 1))]
    brows = []
    for side, sign in (("L", -1), ("R", 1)):
        brow = empty(f"MomoBrow{side}", (sign * 0.14, 0.3, 0.44), head)
        ball(f"MomoBrowMesh{side}", 0.035, (0, 0, 0), patch, brow, (1.8, 0.5, 0.45))
        brows.append(brow)
    mouth = empty("MomoMouth", (0, 0.34, 0.07), head)
    mouth_open = ball("MomoMouthOpen", 0.06, (0, 0, 0), mats["mouth"], mouth, (1.0, 0.5, 0.18))
    smile = obj("MomoSmile", mesh_arc(1.0, 0.2, 16), mats["mouth"], (0, 0.355, 0.11), (0.065, 0.065, 0.065), (0, 0, 0), head)
    arms = []
    for side, sign in (("L", -1), ("R", 1)):
        arm = empty(f"MomoArmV2{side}", (sign * 0.37, 0.04, 0.68), body)
        ball(f"MomoArmMesh{side}", 0.11, (sign * 0.04, 0.03, -0.2), patch, arm, (0.85, 0.85, 1.8))
        arms.append(arm)
    feet = []
    for side, sign in (("L", -1), ("R", 1)):
        foot = empty(f"MomoFoot{side}", (sign * 0.2, 0.02, 0.22), root)
        ball(f"MomoFootMesh{side}", 0.13, (0, 0.06, -0.12), patch, foot, (0.9, 1.15, 0.75))
        feet.append(foot)
    tail = empty("MomoTail", (0, -0.42, 0.35), body)
    ball("MomoTailMesh", 0.07, (0, 0, 0), patch, tail)
    return {"who": "momo", "root": root, "body": body, "head": head, "eyes": eyes, "brows": brows, "mouth": mouth_open, "smile": smile, "ears": [], "arms": arms, "feet": feet, "tail": tail, "scale": s}


def build_pip() -> dict:
    colors = PALETTE["pip"]
    body_mat = material("PipBodyV2", colors["body"], 0.6, kind="fur")
    belly = material("PipBelly", colors["belly"], 0.65, kind="fur")
    beak = material("PipBeakV2", colors["beak"], 0.3, kind="gloss")
    mats = _shared("Pip", colors)
    root = empty("Pip")
    body = empty("PipBody", (0, 0, 0), root)
    ball("PipTorso", 0.2, (0, 0, 0), body_mat, body, (1.0, 1.05, 0.95))
    ball("PipTummy", 0.14, (0, 0.1, -0.03), belly, body, (1.0, 0.6, 1.0))
    head = empty("PipHead", (0, 0.06, 0.14), body)
    ball("PipHeadMesh", 0.16, (0, 0.02, 0.08), body_mat, head)
    obj("PipBeakMesh", mesh_cone(0.06, 0.0, 16), beak, (0, 0.2, 0.05), (1.0, 1.0, 0.13), (-math.pi / 2, 0, 0), head)
    obj("PipCrest", mesh_cone(0.035, 0.0, 12), body_mat, (0, -0.02, 0.26), (1.0, 1.0, 0.12), (-0.3, 0, 0), head)
    eyes = [_eye(f"Pip{side}", sign * 0.075, 0.13, 0.12, 0.045, head, mats) for side, sign in (("L", -1), ("R", 1))]
    brows = []
    for side, sign in (("L", -1), ("R", 1)):
        brow = empty(f"PipBrow{side}", (sign * 0.075, 0.15, 0.19), head)
        ball(f"PipBrowMesh{side}", 0.022, (0, 0, 0), beak, brow, (1.8, 0.5, 0.45))
        brows.append(brow)
    mouth = empty("PipMouth", (0, 0.2, 0.02), head)
    mouth_open = ball("PipMouthOpen", 0.03, (0, 0, 0), mats["mouth"], mouth, (1.0, 0.5, 0.18))
    smile = obj("PipSmile", mesh_arc(1.0, 0.2, 12), beak, (0, 0.17, 0.0), (0.0, 0.0, 0.0), (0, 0, 0), head)
    wings = []
    for side, sign in (("L", -1), ("R", 1)):
        wing = empty(f"PipWingV2{side}", (sign * 0.17, 0.0, 0.03), body)
        ball(f"PipWingMeshV2{side}", 0.12, (sign * 0.11, -0.02, 0), body_mat, wing, (1.5, 0.75, 0.3))
        wings.append(wing)
    tail = empty("PipTail", (0, -0.2, 0.02), body)
    obj("PipTailMesh", mesh_cone(0.07, 0.0, 12), body_mat, (0, -0.07, 0.02), (1.0, 0.4, 0.16), (math.pi / 2 + 0.3, 0, 0), tail)
    feet = []
    for side, sign in (("L", -1), ("R", 1)):
        foot = empty(f"PipFoot{side}", (sign * 0.06, 0.02, -0.17), body)
        obj(f"PipLeg{side}", mesh_cone(0.012, 0.012, 8), beak, (0, 0, -0.04), (1, 1, 0.09), (0, 0, 0), foot)
        feet.append(foot)
    return {"who": "pip", "root": root, "body": body, "head": head, "eyes": eyes, "brows": brows, "mouth": mouth_open, "smile": smile, "ears": [], "arms": [], "wings": wings, "feet": feet, "tail": tail, "scale": 1.0}


def build_character(who: str) -> dict:
    if who in ("bunny", "lulu"):
        return build_rabbit(who)
    if who == "momo":
        return build_momo()
    if who == "pip":
        return build_pip()
    raise RuntimeError(f"Unknown character {who}.")


def set_visible(rig: dict, visible: bool) -> None:
    stack = [rig["root"]]
    while stack:
        item = stack.pop()
        item.hide_render = not visible
        item.hide_viewport = not visible
        stack.extend(item.children)


def apply_pose(rig: dict, pose: dict) -> None:
    root = rig["root"]
    visible = bool(pose["present"])
    if root.get("visible") != visible:
        set_visible(rig, visible)
        root["visible"] = visible
    if not visible:
        return
    x, y, z = pose["location"]
    root.location = (x, y, z)
    root.rotation_euler = (0.0, 0.0, pose["yaw"])
    body = rig["body"]
    body.scale = pose["squash"]
    body.rotation_euler = (-pose["lean"], pose["roll"], 0.0)
    pitch, tilt, turn = pose["head"]
    rig["head"].rotation_euler = (-pitch, tilt, turn)
    eye_scale = pose["eyeScale"]
    closed = 1.0 - 0.9 * pose["blink"]
    for eye in rig["eyes"]:
        eye.scale = (eye_scale, eye_scale, eye_scale * closed)
    raise_ = pose["browRaise"]
    tilt_amount = pose["browTilt"]
    for index, brow in enumerate(rig["brows"]):
        base = brow.get("baseZ")
        if base is None:
            brow["baseZ"] = brow.location[2]
            base = brow.location[2]
        brow.location[2] = base + raise_ * 0.35
        sign = -1 if index == 0 else 1
        brow.rotation_euler = (0.0, sign * tilt_amount * 0.55, 0.0)
    mouth = rig["mouth"]
    base_mouth = mouth.get("base")
    if base_mouth is None:
        base_mouth = tuple(mouth.scale)
        mouth["base"] = base_mouth
    mx, _my, mz = pose["mouth"]
    mouth.scale = (base_mouth[0] * mx, base_mouth[1], base_mouth[0] * 0.95 * mz)
    smile = rig["smile"]
    if rig["who"] != "pip":
        amount = pose["smile"]
        base_smile = smile.get("base")
        if base_smile is None:
            base_smile = smile.scale[0]
            smile["base"] = base_smile
        depth = 0.25 + 0.9 * abs(amount)
        smile.scale = (base_smile, base_smile, base_smile * depth)
        smile.rotation_euler = (0.0, 0.0 if amount >= 0 else math.pi, 0.0)
        smile.hide_render = mz > 0.6
    droop = pose["ears"]
    for index, ear in enumerate(rig["ears"]):
        sign = -1 if index == 0 else 1
        ear.rotation_euler = (droop * 0.9, sign * droop * 0.45, 0.0)
    for index, arm in enumerate(rig["arms"]):
        ax, ay, az = pose["armL"] if index == 0 else pose["armR"]
        arm.rotation_euler = (-ax, ay, az)
    swing = pose["legSwing"]
    sit = pose["sit"]
    for index, foot in enumerate(rig["feet"]):
        sign = 1 if index == 0 else -1
        foot.rotation_euler = (sign * swing * 0.6 + 1.25 * sit, 0.0, 0.0)
    rig["tail"].rotation_euler = (0.1, 0.0, pose["tail"])
    for index, wing in enumerate(rig.get("wings") or []):
        flap = pose["wing"]
        wing.rotation_euler = (0.0, (flap + 0.15) if index == 0 else -(flap + 0.15), 0.0)
