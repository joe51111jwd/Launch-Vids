"""Pearl sweep, shaped lights and travelling spectral reflections."""

import math

import bpy
import numpy as np
from mathutils import Quaternion, Vector

from assembly import BASE, SCALE, SCENE, collection, place
from finish import new, put, spectral_panel, surface
from motion import CUTS, FPS, Camera, orbit, ramp, soft

WHITE = (1.0, 0.982, 0.957)
COOL = (0.913, 0.955, 1.0)
PEARL = [
    (0, (0.55, 0.61, 0.7)),
    (0.21, (0.75, 0.81, 0.905)),
    (0.45, (1.12, 1.136, 1.165)),
    (0.7, (1.4, 1.39, 1.38)),
    (0.91, (0.84, 0.87, 0.925)),
    (1, (0.69, 0.73, 0.81)),
]
SPECTRUM = [
    (0, (0.43, 0.52, 1.0)),
    (0.07, (0.015, 0.026, 0.156)),
    (0.156, (0.06, 0.021, 0.74)),
    (0.256, (0.024, 0.2, 0.997)),
    (0.333, (0.026, 0.975, 0.991)),
    (0.437, (0.615, 1.0, 0.791)),
    (0.49, (0.963, 1.0, 0.976)),
    (0.54, (1.0, 0.961, 0.19)),
    (0.594, (1.0, 0.404, 0.032)),
    (0.665, (1.0, 0.061, 0.009)),
    (0.76, (0.82, 0.024, 0.714)),
    (0.871, (0.157, 0.043, 0.801)),
    (0.98, (0.009, 0.087, 0.533)),
    (1, (0.58, 0.63, 0.99)),
]
ALLOY = [
    (0, (0.024, 0.033, 0.042)),
    (0.21, (0.136, 0.168, 0.28)),
    (0.27, (0.91, 0.947, 1)),
    (0.5, (0.971, 0.974, 0.986)),
    (0.78, (0.486, 0.501, 0.522)),
    (0.84, (0.025, 0.026, 0.041)),
    (1, (0.006, 0.008, 0.012)),
]


def keyed(obj: object, path: str, value: object, f: float) -> None:
    setattr(obj, path, value)
    obj.keyframe_insert(data_path=path, frame=f * (SCENE.render.fps // FPS) + 1)


def transform(
    obj: object, point: object, rotation: Quaternion, f: float | None = None
) -> None:
    obj.rotation_mode = "QUATERNION"
    if rotation.dot(obj.rotation_quaternion) < 0:
        rotation.negate()
    loc = Vector(point) * SCALE
    if f is not None:
        keyed(obj, "rotation_quaternion", rotation, f)
        keyed(obj, "location", loc, f)
    else:
        obj.rotation_quaternion = rotation
        obj.location = loc


def turn(direction: object, twist: float = 0.0) -> Quaternion:
    return Vector(direction).to_track_quat("-Z", "Y") @ Quaternion(
        (0, 0, 1), math.radians(twist)
    )


def quad(group: object, name: str, w: float, h: float, mat: object) -> object:
    data = bpy.data.meshes.new(name)
    x = w * SCALE * 0.5
    y = h * SCALE * 0.5
    data.from_pydata(
        [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0)], [], [(0, 1, 2, 3)]
    )
    data.update()
    data.materials.append(mat)
    return place(group, name, data)


def panel(
    group: object,
    name: str,
    style: list,
    gain: float,
    w: float,
    h: float,
    axis: str = "X",
) -> object:
    item = quad(group, name, w, h, spectral_panel(name, style, gain, axis))
    item.visible_camera = False
    item.visible_shadow = False
    item.visible_diffuse = False
    item.visible_volume_scatter = False
    item.visible_transmission = False
    return item


def camera(group: object) -> object:
    data = bpy.data.cameras.new("Prime")
    data.sensor_width = 36.0
    data.clip_start = 0.0001
    data.clip_end = 200
    data.dof.aperture_blades = 0
    data.dof.use_dof = True
    data.passepartout_alpha = 1.0
    cam = place(group, "Camera", data)
    SCENE.camera = cam
    return cam


def photograph(
    obj: object,
    cam: Camera,
    f: float,
    backdrop: object | None,
    backdrop_time: float | None = None,
) -> None:
    lens = cam.distance * 36 / cam.width
    rot = turn(np.array(cam.aim) - cam.position, cam.roll)
    transform(obj, cam.position, rot, f)
    keyed(obj.data, "lens", lens, f)
    dof = obj.data.dof
    dof.use_dof = cam.pupil > 0.0
    keyed(dof, "focus_distance", (cam.distance + cam.focus) * SCALE, f)
    keyed(dof, "aperture_fstop", lens / (2000 * SCALE * max(0.01, cam.pupil)), f)
    if backdrop is not None:
        local = f if backdrop_time is None else backdrop_time
        offset = 1330.0 if 287 <= local <= 410 else 920.0
        point = np.array(cam.aim) - orbit(cam.az, cam.el) * offset
        scale = cam.width * (cam.distance + offset) / cam.distance / 320.0
        tilt = -0.11 + 0.085 * math.sin(local * 0.074)
        tilt += (0.18 - tilt) * soft(local, 66, 102)
        transform(backdrop, point, rot @ Quaternion((0, 0, 1), tilt), f)
        keyed(backdrop, "scale", (scale, scale, scale), f)


def area(
    group: object,
    name: str,
    position: tuple,
    aim: tuple,
    w: float,
    h: float,
    power: float,
    color: tuple,
    twist: float = 0.0,
) -> object:
    data = bpy.data.lights.new(name, "AREA")
    data.shape = "RECTANGLE"
    data.size = w * SCALE
    data.size_y = h * SCALE
    data.energy = power
    data.color = color
    item = place(group, name, data)
    transform(item, position, turn(np.array(aim) - position, twist))
    return item


STAGE = (0, 1, 1, 3, 4, 8, 8, 8, 8, 8, 9)


def gallery(group: object) -> None:
    aim = (0, 333, 0)
    area(group, "Porcelain silk", (-324, -197, 492), aim, 429, 760, 421.0, WHITE, 38)
    area(group, "Cool return", (274, 715, 590), aim, 230, 914, 277.0, COOL, -11)
    area(group, "Lateral softbox", (550, 278, -182), aim, 197, 992, 204.0, COOL, 7)
    area(group, "Low bounce", (-211, 201, -414), aim, 711, 372, 99.0, WHITE, 21)
    area(group, "White strip", (72, -411, 32), aim, 61, 525, 78, WHITE, 14)
    for side in (-1, 1):
        capture = panel(group, "Black edge", ALLOY, 0.072, 146, 808)
        pos = np.array((side * 406, 332, 28))
        transform(capture, pos, turn(aim - pos, 4))
        fill = panel(group, "Shape", ALLOY, 1.58, 89, 619)
        pos = np.array((side * 266, -202, 160))
        transform(fill, pos, turn(aim - pos, 27))


def flags(group: object) -> None:
    for az, el, w, h, roll, energy in [
        (0, 14, 285, 154, 0, 0.081),
        (45, 6, 226, 270, 17, 0.046),
        (-64, 13, 188, 194, 0, 0.071),
        (114, 9, 222, 225, 19, 0.057),
        (-132, 6, 120, 284, 17, 0.042),
    ]:
        pos = orbit(az, el) * 264
        card = panel(group, "Flag", ALLOY, energy, w, h)
        transform(card, pos, turn(-pos, roll))


def balance(rig: int) -> None:
    if rig in (5, 7, 8):
        for lamp in (item for item in bpy.data.objects if item.type == "LIGHT"):
            lamp.visible_transmission = False
    if rig not in (7, 8):
        return
    if rig == 7:
        for lamp in bpy.data.lights:
            lamp.energy *= 0.85
    for name in ("Porcelain rim", "Satin arm", "Obsidian acetate"):
        tree = bpy.data.materials[name].node_tree.nodes
        tint = 0.827 if rig == 7 else 0.79
        put(
            tree["Principled BSDF"],
            Base_Color=(0.945 * tint, 0.953 * tint, 0.98 * tint, 1.0),
        )
        trans = tree.get("Transparent BSDF")
        if trans and rig == 7:
            trans.inputs[0].default_value = (0.325, 0.327, 0.33, 1)


def lighting(group: object, shot: int) -> None:
    if shot == 8:
        gallery(group)
        return
    aim = (0, 8, 28) if shot == 7 else (12, 23, 8)
    area(group, "Silk    4200 K", (-169, -181, 198), aim, 282, 172, 44.9, WHITE, 13)
    area(group, "Top ribbon", (14, 119, 241), aim, 380, 36, 24.3, COOL, 24)
    area(group, "Grazing edge", (187, 156, 94), aim, 44, 209, 24.3, COOL, -26)
    area(group, "Bounce", (180, -187, 17), aim, 68, 235, 7.07, WHITE, 28)
    if shot != 7:
        area(group, "Underside", (-93, 99, -147), aim, 257, 45, 7.6, COOL, 16)
    if shot == 5:
        key = area(group, "Porcelain", (-34, -132, 18), aim, 175, 151, 12.1, WHITE, 9)
        key.visible_glossy = False
        lamp = area(
            group, "Match left", (-153, 23, 66), (-71, 26, 12), 118, 145, 1.0, COOL, 18
        )
        lamp.visible_glossy = False
        for f, power in ((204, 0.0), (270, 0.0), (280, 1.75), (286, 5.97), (289, 7.56)):
            keyed(lamp.data, "energy", power, f)
    if shot == 4:
        shade = panel(group, "Broken silk", ALLOY, 0.054, 78.0, 130.0)
        transform(shade, (-64, 28, -15), turn((132, 46, 27), 41))
        area(
            group,
            "Edge reflection",
            (-108, 115, -43),
            (66, 74, 12),
            21,
            141,
            2.37,
            WHITE,
            42,
        )
        area(group, "Head", (-89, 51, 113), (66, 74, 12), 158, 75, 10.5, WHITE)
    if shot == 7:
        area(group, "Ceiling", (-178, -24, 487), (0, 130, 0), 682, 610, 132.0, COOL, 8)
        area(group, "Dorsal glow", (-124, 310, 275), aim, 418, 268, 54.0, WHITE, -18)
        area(
            group, "Rim   •   Pearl", (293, -219, 161), aim, 31, 272, 18.13, WHITE, -14
        )
        for angle, height, spin in ((63.0, -4.0, 3), (-41.0, -8.0, 35)):
            pos = orbit(angle, height) * 278
            flag = panel(group, "Side seam", ALLOY, 0.031, 112, 213)
            transform(flag, pos, turn(-pos, spin))
        return
    if shot == 3:
        area(group, "Door", (145, 84, 61), (69, 34, 14), 26, 137, 3.82, WHITE, 20)
    for name, w, h, yaw, hgt, twist, bright, style in [
        ("Flag", 105, 330, 31, 0, -15, 0.081, ALLOY),
        ("Strip", 24, 390, -58, 8, 22, 2.16, ALLOY),
        ("Silk", 303, 108, -96, 55, 18, 2.78, ALLOY),
        ("Wing", 300, 50, 158, 25, 8, 3.1, ALLOY),
        ("Negative fill", 350, 161, -139, -18, 33, 0.07, ALLOY),
        ("Horizon", 302, 83, 6, -39, -10, 0.36, ALLOY),
    ]:
        pos = orbit(yaw, hgt) * 294
        item = panel(group, name, style, bright, w, h)
        transform(item, pos, turn(-pos, twist))


def scrims(group: object, shot: int) -> tuple:
    primary = shot < 2
    gain = [12.4, 8.1, 4.21, 0.948, 1.64, 0.388, 1.22, 0.629, 0.81][shot]
    strip = panel(
        group, "Prism", SPECTRUM, gain, 332 if primary else 162, 82 if primary else 47
    )
    white = panel(group, "Blade", ALLOY, 3.56 if shot == 3 else 5.01, 61, 287)
    if shot == 5:
        shield = panel(group, "Camera flag", ALLOY, 0.047, 107, 58)
        pos = orbit(23, -1.3) * 183
        transform(shield, np.array((67, 6, 15)) + pos, turn(-pos, 21))
        strip.scale.y = 0.267
        white.scale.y = 0.61
    if shot == 8:
        strip.scale.x = 2.8
        strip.scale.y = 2.04
        white.scale.y = 2.32
    if shot == 7:
        strip.scale.y = 0.624
        pos = orbit(24, 4.6) * 173
        rim = panel(group, "Eye ribbon", ALLOY, 3.44, 72, 16)
        transform(rim, np.array((67, -45, 38)) + pos, turn(-pos, -36))
    if shot == 3:
        strip.scale.x = 0.712
        strip.scale.y = 0.483
    if primary:
        for i, (a, e, r) in enumerate([(104, -36, -51), (-46, 18, 29), (140, 68, 58)]):
            pos = orbit(a, e) * 241
            flag = panel(
                group, f"Coating {i + 1}", SPECTRUM, 6.3 if i == 1 else 3.7, 352, 123
            )
            transform(flag, pos, turn(-pos, r))
            flag.visible_transmission = True
    if shot in (1, 2):
        anchor = np.array((0, -8.0, 0.0) if shot == 1 else (67.2, 6.5, 15.4))
        for j, (azimuth, wide, tilt, pitch) in enumerate(
            [
                (-31.0, 7.0, 28.0, 23.0),
                (42.0, 15.0, 19.0, -21.0),
                (-48.0, 4.0, 27.0, 19.0),
            ]
        ):
            light = panel(group, f"Eye light {j}", ALLOY, 3.73, wide, 120.0)
            pos = orbit(azimuth, pitch) * 173.0
            transform(light, anchor + pos, turn(-pos, tilt))
    return strip, white


def dim_prisms(mats: dict, f: float) -> None:
    # A travelling flag closes across the gelled softboxes as the barrel seats.
    shade = soft(f, 79, 97.75)
    for name, level in (
        ("Prism", 8.1),
        ("Coating 1", 3.7),
        ("Coating 2", 6.3),
        ("Coating 3", 3.7),
    ):
        material = bpy.data.objects[name].active_material
        strength = material.node_tree.nodes["Emission"].inputs["Strength"]
        keyed(strength, "default_value", level * (1 - 0.89 * shade), f)
    factor = soft(f, 80, 96.5)
    tint = (1.0 - factor * 0.51, 1.0 - factor * 0.409, 1.0, 1.0)
    for idx in (29, 23):
        surface_node = mats[idx].node_tree.nodes["Principled BSDF"]
        keyed(surface_node.inputs["Specular Tint"], "default_value", tint, f)
    base_color = (
        0.992 - factor * 0.504,
        0.998 - factor * 0.480,
        1.0 - factor * 0.416,
        1.0,
    )
    lens = mats[29].node_tree.nodes["Principled BSDF"].inputs
    keyed(lens["Base Color"], "default_value", base_color, f)
    keyed(lens["Thin Film Thickness"], "default_value", 212.0 - factor * 47.0, f)
    keyed(lens["Specular IOR Level"], "default_value", 0.5 - factor * 0.262, f)


def sweep(cards: tuple, shot: int, f: float, *, key_time: float | None = None) -> None:
    at = f if key_time is None else key_time
    a, b = CUTS[shot : shot + 2]
    shot = STAGE[shot]
    if shot == 1:
        a, b = 36, 84
    if shot == 5:
        a, b = 204, 288
    if shot == 8:
        a, b = 288, 408
    t = ramp(f, a - 1, b)
    start, finish, el, el2, roll, roll2 = [
        (27, 137, 3, -10, 88, 22),
        (-29, 82, 13, 47, 8, 49),
        (-30, 86, 16, -29, 21, -17),
        (136, 27, -4, -15, 40, 2),
        (-134, -48, 14, -21, 4, -16),
        (-62, 46, 23, 8, 19, -18),
        (84, 173, 43, 23, 18, 92),
        (121, -31, 32, 23, -29, -16),
        (-89, 112, 4, -25, 39, -55),
    ][shot]

    def tween(x: float, y: float) -> float:
        return x + (y - x) * t

    center = np.array(
        [
            (0, 0, 0),
            (0, 0, 0),
            (67, 8, 15),
            (69, 31, 12),
            (66, 73, 12),
            (0, 0, 0),
            (68, 19, 13),
            (0, 0, 65),
            (0, 85, 5),
        ][shot]
    )
    offs = orbit(tween(start, finish), tween(el, el2)) * 224
    transform(cards[0], center + offs, turn(-offs, tween(roll, roll2)), at)
    a, b = [
        (-129, 53),
        (40, 149),
        (61, -35),
        (45, 148),
        (-139, -42),
        (-78, 64),
        (179, 15),
        (-66, -76),
        (87, -38),
    ][shot]
    offset = orbit(tween(a, b), 12 + 29 * math.sin(t * math.pi)) * 247
    if shot == 3:
        offset = orbit(tween(a, b), -9) * 245
    elif shot == 4:
        offset = orbit(-139.0 + 97.0 * t, -6.75) * 206
    transform(cards[1], center + offset, turn(-offset, -34 + t * 49), at)


def wall(tree: object, surface_node: object) -> None:
    point = new(tree, "NewGeometry", -1120, 267)
    split = new(tree, "SeparateXYZ", -850, 211)
    slope = new(tree, "MapRange", -618, 254)
    slope.interpolation_type = "SMOOTHSTEP"
    put(slope, From_Min=0.22, From_Max=1.42, To_Min=0.226, To_Max=0.792)
    tree.links.new(point.outputs["Position"], split.inputs[0])
    tree.links.new(split.outputs[2], slope.inputs[0])
    tree.links.new(slope.outputs[0], surface_node.inputs["Emission Strength"])


def floor(group: object) -> None:
    m, _tree, p, _ = surface("Porcelain   /   seamless white")
    put(
        p,
        Base_Color=(0.528, 0.533, 0.55, 1),
        Roughness=0.692,
        Specular_IOR_Level=0.239,
        Emission_Color=(0.968, 0.978, 1.0, 1),
        Emission_Strength=0.226,
    )
    wall(_tree, p)
    path = [(-3200, 0), (180, 0)]
    for a in np.linspace(0, np.pi * 0.5, 97)[1:]:
        path.append((180 + 359 * np.sin(a), 359 * (1 - np.cos(a))))
    path.append((539, 3600))
    pts = [(x * SCALE, y * SCALE, z * SCALE) for (y, z) in path for x in (-3300, 3300)]
    faces = [(a, a + 1, a + 3, a + 2) for a in range(0, len(pts) - 2, 2)]
    plane = bpy.data.meshes.new("Seamless")
    plane.from_pydata(pts, [], faces)
    for poly in plane.polygons:
        poly.use_smooth = True
    plane.materials.append(m)
    place(group, "Sweep", plane)


def title(group: object) -> None:
    m, tree, p, out_node = surface("Wordmark")
    tree.nodes.remove(p)
    img = bpy.data.images.load(str(BASE / "assets/wordmark.png"))
    img.colorspace_settings.name = "Non-Color"
    img.pack()
    uv = new(tree, "TexCoord", -857, 247)
    tex = new(tree, "TexImage", -618, 201)
    tex.image = img
    tex.extension = "CLIP"
    scale = new(tree, "VectorMath", -963, -160)
    scale.operation = "MULTIPLY_ADD"
    sy = 120.0 / (35.7 * img.size[1] / img.size[0])
    scale.inputs[1].default_value = (6.0, sy, 0.0)
    scale.inputs[2].default_value = (-2.5, 0.5 - 0.5 * sy, 0.0)
    tree.links.new(uv.outputs["Generated"], scale.inputs[0])
    tree.links.new(scale.outputs[0], tex.inputs["Vector"])
    mix = new(tree, "MixRGB", -172, 141)
    mix.inputs[1].default_value = (1.63, 1.641, 1.659, 1.0)
    mix.inputs[2].default_value = (0.0325, 0.0325, 0.0335, 1.0)
    tree.links.new(tex.outputs[0], mix.inputs[0])
    emit = new(tree, "Emission", 158, 171)
    tree.links.new(mix.outputs[0], emit.inputs[0])
    tree.links.new(emit.outputs[0], out_node.inputs[0])
    letters = quad(group, "Glass", 35.7 * 6.0, 120.0, m)
    letters.rotation_euler.x = math.pi / 2


def setup(shot: int) -> tuple:
    shot = STAGE[shot]
    group = collection("04   Photography")
    lights = collection("05   Light stage")
    cam = camera(group)
    main = None
    world = bpy.data.worlds.new("Pewter")
    world.use_nodes = True
    SCENE.world = world
    put(
        world.node_tree.nodes.get("Background"),
        Color=(0.83, 0.857, 0.91, 1.0),
        Strength=0.297 if shot < 2 else {7: 0.298, 8: 0.383}.get(shot, 0.33),
    )
    if shot == 9:
        title(group)
        return cam, None, None
    lighting(lights, shot)
    balance(shot)
    cards = scrims(lights, shot)
    if shot == 7:
        flags(lights)
        floor(group)
    else:
        stock = (
            PEARL
            if shot > 1
            else [
                (0.0, (0.49, 0.538, 0.611)),
                (0.18, (0.947, 0.967, 0.986)),
                (0.303, (0.953, 0.966, 1.0)),
                (0.34, (0.624, 0.689, 0.786)),
                (0.405, (0.998, 0.979, 0.969)),
                (0.577, (0.946, 0.941, 0.942)),
                (0.727, (0.715, 0.769, 0.839)),
                (0.846, (0.874, 0.891, 0.94)),
                (1.0, (0.715, 0.729, 0.827)),
            ]
        )
        main = panel(lights, "Porcelain diffusion", stock, 0.989, 520, 297, "Y")
        main.visible_camera = True
        main.visible_transmission = True
        main.visible_glossy = False
    return cam, main, cards
