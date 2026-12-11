"""Procedural 3D sets for the kids studio (Blender only).

Five places (garden, forest, river, meadow, magic_tree) and four times of day.
The stage the friends stand on is always the strip around y = 0, between x = -3
and x = 3, so props stay behind it or far to the sides.
"""

from __future__ import annotations

import math
import random

from shorts_worker.kids.studio_assets import ball, empty, material, mesh_cone, mesh_cube, mesh_sphere, obj

try:
    import bpy
except ImportError:
    bpy = None

LIGHTING = {
    # sky zenith, sky horizon, sun colour, sun energy, sun elevation, world strength
    "morning": ((0.38, 0.62, 0.95, 1), (1.0, 0.86, 0.7, 1), (1.0, 0.88, 0.72), 2.8, 0.45, 0.6),
    "day": ((0.26, 0.55, 0.98, 1), (0.78, 0.9, 1.0, 1), (1.0, 0.97, 0.9), 3.2, 0.95, 0.65),
    "evening": ((0.32, 0.3, 0.62, 1), (1.0, 0.58, 0.35, 1), (1.0, 0.62, 0.38), 2.4, 0.28, 0.5),
    # Night: a bright, only slightly blue moon so the friends keep their own colours.
    "night": ((0.03, 0.05, 0.16, 1), (0.12, 0.17, 0.38, 1), (0.8, 0.86, 1.0), 2.6, 0.75, 0.5),
}


def _rng(seed: str) -> random.Random:
    return random.Random(seed)


def _sky(time: str, weather: str) -> None:
    zenith, horizon, _sun, _energy, _elevation, strength = LIGHTING[time]
    if weather == "rain":
        zenith = (0.35, 0.38, 0.45, 1)
        horizon = (0.6, 0.63, 0.68, 1)
    world = bpy.data.worlds.new("StudioSky")
    bpy.context.scene.world = world
    world.use_nodes = True
    nodes = world.node_tree.nodes
    background = nodes.get("Background")
    background.inputs[0].default_value = tuple(0.5 * a + 0.5 * b for a, b in zip(zenith, horizon))
    background.inputs[1].default_value = strength
    dome_mat = bpy.data.materials.new("SkyDome")
    dome_mat.use_nodes = True
    tree = dome_mat.node_tree
    for node in list(tree.nodes):
        tree.nodes.remove(node)
    coords = tree.nodes.new("ShaderNodeTexCoord")
    separate = tree.nodes.new("ShaderNodeSeparateXYZ")
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    emit = tree.nodes.new("ShaderNodeEmission")
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    ramp.color_ramp.elements[0].position = 0.5
    ramp.color_ramp.elements[0].color = horizon
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = zenith
    emit.inputs["Strength"].default_value = 1.0
    tree.links.new(coords.outputs["Generated"], separate.inputs[0])
    tree.links.new(separate.outputs["Z"], ramp.inputs["Fac"])
    tree.links.new(ramp.outputs["Color"], emit.inputs["Color"])
    tree.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    obj("SkyDome", mesh_sphere(48, 24), dome_mat, (0, 0, -5), (80, 80, 50))
    if time != "night" and weather != "rain":
        cloud = material("Cloud", (1.0, 1.0, 1.0, 1.0), 0.9, emission=0.6 if time == "day" else 0.35)
        rng = _rng(f"clouds-{time}")
        for index in range(7):
            cx, cz = rng.uniform(-40, 40), rng.uniform(14, 24)
            for puff in range(4):
                ball(f"Cloud{index}-{puff}", rng.uniform(2.0, 3.4), (cx + puff * 2.2 - 3, -55 + rng.uniform(-3, 3), cz + rng.uniform(-0.6, 0.8)), cloud, None, (1.4, 0.6, 0.7), segments=16)
    if time == "night":
        star = material("Star", (1.0, 1.0, 0.95, 1.0), 0.5, emission=3.0)
        rng = _rng("stars")
        for index in range(160):
            angle = rng.uniform(-1.2, 1.2)
            height = rng.uniform(6, 40)
            ball(f"Star{index}", rng.uniform(0.06, 0.16), (math.sin(angle) * 62, -math.cos(angle) * 62, height), star, None, segments=8)
        moon = material("Moon", (1.0, 0.97, 0.85, 1.0), 0.5, emission=2.0)
        ball("Moon", 2.6, (-22, -58, 26), moon, None, segments=24)


def _lights(time: str, weather: str) -> None:
    _zenith, _horizon, colour, energy, elevation, _strength = LIGHTING[time]
    if weather == "rain":
        energy *= 0.45
    sun_data = bpy.data.lights.new("Sun", "SUN")
    sun_data.energy = energy
    sun_data.color = colour
    if hasattr(sun_data, "angle"):
        sun_data.angle = 0.12
    sun = bpy.data.objects.new("Sun", sun_data)
    bpy.context.scene.collection.objects.link(sun)
    # A sun at rest shines straight down. Tilting it by -(90 deg - elevation) about X
    # sends the light toward -Y, onto the friends' faces (the camera stands at +Y).
    sun.rotation_euler = (-(math.pi / 2 - elevation), 0.0, -0.55 if time != "evening" else 0.75)
    fill_data = bpy.data.lights.new("Fill", "AREA")
    # At night the front fill is a warm firefly-and-lantern glow: the sky stays night blue,
    # but faces, fur and scarves read in the same colours as in the day scenes.
    fill_data.energy = 900 if time != "night" else 820
    fill_data.color = {"evening": (1.0, 0.8, 0.7), "night": (1.0, 0.87, 0.72)}.get(time, (0.85, 0.9, 1.0))
    fill_data.size = 12
    fill = bpy.data.objects.new("Fill", fill_data)
    bpy.context.scene.collection.objects.link(fill)
    fill.location = (2.0, 12.0, 6.0)
    fill.rotation_euler = (math.radians(-60), 0, 0)
    rim_data = bpy.data.lights.new("Rim", "AREA")
    rim_data.energy = 300 if time != "night" else 280
    rim_data.size = 6
    rim_data.color = (1.0, 0.95, 0.85) if time != "night" else (0.6, 0.7, 1.0)
    rim = bpy.data.objects.new("Rim", rim_data)
    bpy.context.scene.collection.objects.link(rim)
    rim.location = (0.0, -5.0, 4.0)
    rim.rotation_euler = (math.radians(55), 0, 0)


def _ground(colour_a, colour_b, size: float = 140) -> None:
    surface = bpy.data.materials.new("Ground")
    surface.use_nodes = True
    tree = surface.node_tree
    shader = tree.nodes.get("Principled BSDF")
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.35
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = colour_a
    ramp.color_ramp.elements[1].color = colour_b
    tree.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    tree.links.new(ramp.outputs["Color"], shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value = 0.92
    obj("Ground", mesh_cube(), surface, (0, -20, -0.05), (size, size, 0.1))


def _hills(colour, rng: random.Random, count: int = 6, distance: float = 30) -> None:
    hill = material("Hill", colour, 0.9)
    for index in range(count):
        x = -50 + index * (100 / max(1, count - 1)) + rng.uniform(-6, 6)
        ball(f"Hill{index}", rng.uniform(9, 16), (x, -distance - rng.uniform(0, 12), -4), hill, None, (1.6, 1.0, 0.55), segments=32)


def _tree(name: str, x: float, y: float, height: float, rng: random.Random, leaf_colours, bark_colour=(0.42, 0.27, 0.16, 1)) -> None:
    bark = material("Bark", bark_colour, 0.8)
    obj(f"{name}Trunk", mesh_cone(0.22, 0.14, 12), bark, (x, y, height * 0.5), (1, 1, height), (0, 0, 0))
    leaves = [material(f"Leaf{index}", colour, 0.65) for index, colour in enumerate(leaf_colours)]
    for puff in range(4):
        ball(
            f"{name}Leaf{puff}",
            rng.uniform(0.55, 0.85) * height / 2.2,
            (x + rng.uniform(-0.45, 0.45), y + rng.uniform(-0.3, 0.3), height + rng.uniform(-0.1, 0.55)),
            leaves[puff % len(leaves)],
            None,
            (1.0, 1.0, 0.9),
            segments=18,
        )


def _flowers(rng: random.Random, count: int, area, colours) -> None:
    stem = material("Stem", (0.2, 0.55, 0.22, 1), 0.7)
    heads = [material(f"Petal{index}", colour, 0.5) for index, colour in enumerate(colours)]
    centre = material("FlowerCentre", (1.0, 0.85, 0.2, 1), 0.5)
    for index in range(count):
        x = rng.uniform(area[0], area[1])
        y = rng.uniform(area[2], area[3])
        if -3.2 < x < 3.2 and -1.0 < y < 2.0:
            continue
        height = rng.uniform(0.18, 0.38)
        obj(f"Stem{index}", mesh_cone(0.015, 0.015, 6), stem, (x, y, height / 2), (1, 1, height))
        ball(f"Bloom{index}", 0.07, (x, y, height), heads[index % len(heads)], None, (1.0, 1.0, 0.6), segments=10)
        ball(f"BloomCentre{index}", 0.03, (x, y + 0.02, height + 0.03), centre, None, segments=8)


def _bush(name: str, x: float, y: float, size: float, colour) -> None:
    leaf = material("Bush", colour, 0.7)
    for puff, (dx, dz) in enumerate(((-0.3, 0), (0.3, 0), (0, 0.22))):
        ball(f"{name}{puff}", size, (x + dx * size * 2, y, size * 0.7 + dz * size), leaf, None, (1.1, 1.0, 0.85), segments=16)


def _fireflies(rng: random.Random, count: int) -> list:
    glow = material("Firefly", (0.75, 1.0, 0.25, 1), 0.4, emission=1.3)
    flies = []
    for index in range(count):
        fly = ball(f"Firefly{index}", 0.025, (rng.uniform(-6, 6), rng.uniform(-6, -0.8), rng.uniform(0.5, 2.8)), glow, None, segments=8)
        fly["home"] = tuple(fly.location)
        fly["phase"] = rng.uniform(0, 6.28)
        flies.append(fly)
    return flies


def _rain(rng: random.Random) -> list:
    streak_mat = material("Rain", (0.8, 0.85, 0.95, 1), 0.2, emission=0.3)
    drops = []
    for index in range(220):
        drop = obj(f"Rain{index}", mesh_cone(0.0035, 0.0035, 4), streak_mat, (0, 0, 0), (1, 1, 0.22))
        drop["home"] = (rng.uniform(-7, 7), rng.uniform(-5, 4.5), rng.uniform(0, 7))
        drops.append(drop)
    return drops


def _magic_tree(rng: random.Random) -> dict:
    trunk_mat = material("MagicBark", (0.4, 0.26, 0.16, 1), 0.8)
    base_y = -3.4
    obj("MagicTrunk", mesh_cone(0.85, 0.45, 24), trunk_mat, (0, base_y, 1.6), (1, 1, 3.2))
    for index in range(6):
        angle = index / 6 * math.tau + 0.3
        root_obj = obj(f"MagicRoot{index}", mesh_cone(0.28, 0.02, 10), trunk_mat, (math.cos(angle) * 0.9, base_y + math.sin(angle) * 0.9, 0.12), (1, 1, 1.4), (math.pi / 2 - 0.15, 0, angle - math.pi / 2))
        root_obj.location[2] = 0.1
    for index, (angle, tilt) in enumerate(((-0.9, 0.6), (0.9, 0.6), (-0.3, 0.3), (0.35, 0.35), (2.6, 0.5))):
        obj(f"MagicBranch{index}", mesh_cone(0.18, 0.06, 10), trunk_mat, (math.sin(angle) * 0.5, base_y + math.cos(angle) * 0.2, 3.2), (1, 1, 1.8), (tilt, 0, angle))
    leaf = bpy.data.materials.new("MagicLeaves")
    leaf.use_nodes = True
    shader = leaf.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.6
    canopy = []
    for index in range(16):
        angle = rng.uniform(0, math.tau)
        radius = rng.uniform(0.3, 2.0)
        puff = ball(f"MagicCanopy{index}", rng.uniform(0.75, 1.25), (math.cos(angle) * radius, base_y + math.sin(angle) * radius * 0.6, 3.9 + rng.uniform(-0.4, 0.9)), leaf, None, segments=20)
        canopy.append(puff)
    face_white = material("TreeEyeWhite", (0.98, 0.97, 0.9, 1), 0.3)
    face_dark = material("TreeEyeDark", (0.12, 0.07, 0.04, 1), 0.3)
    eyes = []
    for side, sign in (("L", -1), ("R", 1)):
        pivot = empty(f"TreeEye{side}", (sign * 0.24, base_y + 0.73, 2.15))
        ball(f"TreeEyeWhite{side}", 0.13, (0, 0, 0), face_white, pivot, (1.0, 0.45, 1.15))
        ball(f"TreePupil{side}", 0.075, (0, 0.06, 0), face_dark, pivot, (1.0, 0.5, 1.1))
        eyes.append(pivot)
    mouth = ball("TreeMouth", 0.12, (0, base_y + 0.78, 1.65), face_dark, None, (1.4, 0.4, 0.3))
    fruit_mat = material("GoldenFruit", (1.0, 0.75, 0.15, 1), 0.3, emission=3.0)
    fruits = []
    for index in range(12):
        angle = rng.uniform(0, math.tau)
        radius = rng.uniform(0.6, 2.0)
        fruit = ball(f"Fruit{index}", 0.11, (math.cos(angle) * radius, base_y + 0.6 + math.sin(angle) * radius * 0.4, rng.uniform(3.0, 3.8)), fruit_mat, None, segments=12)
        fruits.append(fruit)
    sparkle_mat = material("Sparkle", (1.0, 0.85, 0.35, 1), 0.2, emission=1.5)
    sparkles = []
    for index in range(36):
        sparkle = ball(f"Sparkle{index}", 0.022, (0, 0, 0), sparkle_mat, None, segments=8)
        sparkle["orbit"] = (rng.uniform(0.6, 2.8), rng.uniform(0, math.tau), rng.uniform(0.4, 4.2), rng.uniform(0.2, 0.7))
        sparkles.append(sparkle)
    glow_light = bpy.data.lights.new("TreeGlow", "POINT")
    glow_light.color = (1.0, 0.82, 0.4)
    glow_light.energy = 0
    glow_obj = bpy.data.objects.new("TreeGlow", glow_light)
    bpy.context.scene.collection.objects.link(glow_obj)
    glow_obj.location = (0, base_y + 2.6, 2.4)
    return {"leaf": shader, "eyes": eyes, "mouth": mouth, "fruits": fruits, "sparkles": sparkles, "light": glow_light, "canopy": canopy}


def build_set(place: str, time: str, weather: str = "clear") -> dict:
    rng = _rng(f"{place}-{time}")
    _sky(time, weather)
    _lights(time, weather)
    extras: dict = {"place": place}
    green_a, green_b = (0.3, 0.6, 0.22, 1), (0.42, 0.7, 0.28, 1)
    leaf_set = [(0.2, 0.55, 0.2, 1), (0.28, 0.65, 0.24, 1), (0.16, 0.45, 0.2, 1)]
    if place == "forest":
        green_a, green_b = (0.2, 0.45, 0.18, 1), (0.3, 0.52, 0.2, 1)
    if place == "magic_tree":
        green_a, green_b = (0.22, 0.5, 0.25, 1), (0.32, 0.58, 0.3, 1)
    _ground(green_a, green_b)
    _hills((0.3, 0.55, 0.3, 1) if time != "night" else (0.1, 0.18, 0.15, 1), rng)
    if place == "garden":
        path = material("Path", (0.78, 0.64, 0.42, 1), 0.9)
        obj("Path", mesh_cube(), path, (0, -1.0, 0.005), (2.0, 14, 0.02))
        mound = material("Burrow", (0.5, 0.35, 0.2, 1), 0.9)
        ball("Burrow", 0.9, (-4.3, -1.6, -0.1), mound, None, (1.4, 1.0, 0.75))
        ball("BurrowHole", 0.35, (-4.3, -0.75, 0.3), material("Hole", (0.08, 0.05, 0.03, 1), 0.9), None, (1.0, 0.4, 0.9))
        fence = material("Fence", (0.97, 0.96, 0.92, 1), 0.6)
        for index in range(26):
            x = -13 + index
            obj(f"Fence{index}", mesh_cube(), fence, (x, -5.0, 0.45), (0.12, 0.08, 0.9))
        obj("FenceRail", mesh_cube(), fence, (0, -5.0, 0.6), (26, 0.06, 0.08))
        carrot = material("Carrot", (1.0, 0.45, 0.08, 1), 0.5)
        top = material("CarrotTop", (0.2, 0.6, 0.2, 1), 0.6)
        for index in range(8):
            x, y = 3.4 + (index % 4) * 0.45, -1.6 - (index // 4) * 0.5
            obj(f"Carrot{index}", mesh_cone(0.07, 0.0, 10), carrot, (x, y, 0.05), (1, 1, 0.2), (math.pi, 0, 0))
            ball(f"CarrotTop{index}", 0.08, (x, y, 0.2), top, None, (0.6, 0.6, 1.3), segments=8)
        _flowers(rng, 90, (-9, 9, -4.5, 3.5), [(1.0, 0.4, 0.5, 1), (1.0, 0.85, 0.2, 1), (0.6, 0.45, 1.0, 1), (1.0, 1.0, 1.0, 1)])
        for index, (x, y) in enumerate(((-6, -3.5), (6.5, -3.0), (-8, -7), (8.5, -8), (0, -9))):
            _tree(f"GardenTree{index}", x, y, rng.uniform(2.2, 3.0), rng, leaf_set)
        _bush("BushA", -3.6, 1.6, 0.35, (0.22, 0.52, 0.22, 1))
        _bush("BushB", 3.8, 1.4, 0.32, (0.25, 0.56, 0.24, 1))
    elif place in ("forest", "magic_tree"):
        dark = [(0.12, 0.38, 0.16, 1), (0.18, 0.46, 0.2, 1), (0.1, 0.32, 0.14, 1)]
        spots = []
        for index in range(46):
            x = rng.uniform(-14, 14)
            y = rng.uniform(-14, 2.5)
            if -4.6 < x < 4.6 and y > -2.4:
                continue
            if place == "magic_tree" and -3.6 < x < 3.6 and y > -6.5:
                continue
            spots.append((x, y))
        for index, (x, y) in enumerate(spots):
            _tree(f"ForestTree{index}", x, y, rng.uniform(2.6, 4.2), rng, dark)
        cap = material("MushroomCap", (0.9, 0.18, 0.15, 1), 0.5)
        stalk = material("MushroomStalk", (0.98, 0.95, 0.88, 1), 0.6)
        glow_cap = material("GlowCap", (0.4, 0.8, 1.0, 1), 0.4, emission=1.2 if time in ("evening", "night") else 0.3)
        for index in range(12):
            x = rng.choice((-1, 1)) * rng.uniform(2.6, 5.5)
            y = rng.uniform(-3.0, 1.5)
            obj(f"MushStalk{index}", mesh_cone(0.04, 0.035, 8), stalk, (x, y, 0.08), (1, 1, 0.16))
            ball(f"MushCap{index}", 0.1, (x, y, 0.17), glow_cap if place == "magic_tree" else cap, None, (1.0, 1.0, 0.55), segments=12)
        log = material("Log", (0.45, 0.3, 0.18, 1), 0.8)
        obj("Log", mesh_cone(0.22, 0.22, 14), log, (-4.2, -1.2, 0.2), (1, 1, 2.0), (0, math.pi / 2, 0.3))
        _bush("FernA", -4.5, 1.2, 0.3, (0.18, 0.5, 0.2, 1))
        _bush("FernB", 4.4, 0.9, 0.34, (0.2, 0.48, 0.18, 1))
        if place == "magic_tree":
            extras["tree"] = _magic_tree(rng)
        if time in ("evening", "night"):
            extras["fireflies"] = _fireflies(rng, 26)
    elif place == "river":
        water = bpy.data.materials.new("Water")
        water.use_nodes = True
        shader = water.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = (0.18, 0.5, 0.85, 1) if time != "night" else (0.05, 0.12, 0.3, 1)
        shader.inputs["Roughness"].default_value = 0.08
        obj("River", mesh_cube(), water, (0, -4.6, 0.0), (90, 3.6, 0.06))
        far = material("FarBank", (0.32, 0.58, 0.26, 1), 0.9)
        obj("FarBank", mesh_cube(), far, (0, -12, 0.08), (90, 11, 0.12))
        stone = material("Stone", (0.6, 0.6, 0.58, 1), 0.8)
        for index in range(18):
            x = rng.uniform(-9, 9)
            ball(f"Stone{index}", rng.uniform(0.12, 0.3), (x, rng.uniform(-2.9, -2.5), 0.02), stone, None, (1.3, 1.0, 0.55), segments=12)
        reed = material("Reed", (0.3, 0.5, 0.2, 1), 0.7)
        for index in range(40):
            x = rng.uniform(-10, 10)
            if -3.4 < x < 3.4:
                continue
            height = rng.uniform(0.5, 1.0)
            obj(f"Reed{index}", mesh_cone(0.015, 0.008, 6), reed, (x, rng.uniform(-2.6, -2.2), height / 2), (1, 1, height))
        pad = material("LilyPad", (0.25, 0.6, 0.25, 1), 0.5)
        for index in range(10):
            ball(f"Lily{index}", 0.25, (rng.uniform(-6, 6), rng.uniform(-6, -3.4), 0.035), pad, None, (1.0, 1.0, 0.05), segments=16)
        for index, x in enumerate((-8, -4.5, 4.5, 8, -11, 11)):
            _tree(f"RiverTree{index}", x, rng.uniform(-11, -8), rng.uniform(2.6, 3.4), rng, leaf_set)
        if time in ("evening", "night"):
            extras["fireflies"] = _fireflies(rng, 14)
    elif place == "meadow":
        _flowers(rng, 150, (-12, 12, -9, 4), [(1.0, 0.35, 0.45, 1), (1.0, 0.9, 0.25, 1), (0.95, 0.95, 1.0, 1), (0.7, 0.5, 1.0, 1)])
        _tree("LoneTree", 5.5, -5.5, 3.4, rng, leaf_set)
        _bush("MeadowBushA", -5.0, -3.0, 0.4, (0.25, 0.55, 0.22, 1))
        if time in ("evening", "night"):
            extras["fireflies"] = _fireflies(rng, 30)
    else:
        raise RuntimeError(f"Unknown place {place}.")
    if weather == "rain":
        extras["rain"] = _rain(rng)
    return extras


def animate_set(extras: dict, t: float, glow: float, tree_pose: dict | None = None) -> None:
    for fly in extras.get("fireflies") or []:
        hx, hy, hz = fly["home"]
        phase = fly["phase"]
        fly.location = (hx + 0.4 * math.sin(t * 0.7 + phase), hy + 0.3 * math.sin(t * 0.5 + phase * 2), hz + 0.25 * math.sin(t * 1.1 + phase))
        fly.hide_render = math.sin(t * 2.3 + phase * 3) < -0.6
    for drop in extras.get("rain") or []:
        hx, hy, hz = drop["home"]
        drop.location = (hx - 0.3 * ((t * 9 + hz) % 7) / 7, hy, 7 - ((t * 9 + hz) % 7))
    tree = extras.get("tree")
    if not tree:
        return
    dull = (0.42, 0.4, 0.18, 1.0)
    alive = (0.36, 0.78, 0.25, 1.0)
    colour = tuple(a + (b - a) * glow for a, b in zip(dull, alive))
    shader = tree["leaf"]
    shader.inputs["Base Color"].default_value = colour
    for socket in ("Emission Color", "Emission"):
        if socket in shader.inputs:
            shader.inputs[socket].default_value = (1.0, 0.82, 0.3, 1.0)
            break
    if "Emission Strength" in shader.inputs:
        shader.inputs["Emission Strength"].default_value = 0.18 * glow * glow
    tree["light"].energy = 180 * glow
    fruit_scale = max(0.0, min(1.0, (glow - 0.6) / 0.3))
    for fruit in tree["fruits"]:
        fruit.scale = (0.11 * fruit_scale + 1e-4,) * 3
        fruit.hide_render = fruit_scale <= 0.01
    for sparkle in tree["sparkles"]:
        radius, phase, height, speed = sparkle["orbit"]
        angle = phase + t * speed
        sparkle.location = (math.cos(angle) * radius, -3.4 + math.sin(angle) * radius * 0.6, height + 0.2 * math.sin(t + phase))
        sparkle.hide_render = glow < 0.3
    if tree_pose:
        closed = 1.0 - 0.9 * tree_pose["blink"]
        for eye in tree["eyes"]:
            eye.scale = (1.0, 1.0, closed)
        mx, _my, mz = tree_pose["mouth"]
        tree["mouth"].scale = (0.12 * 1.4 * mx, 0.12 * 0.4, 0.12 * (0.25 + 0.9 * mz))
