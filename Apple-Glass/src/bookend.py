"""The glasses do double duty as the two central letters in LOOK."""

import bpy

from assembly import SCALE, collection, place
from finish import put, surface
from longform import letters
from motion import soft
from studio import COOL, WHITE, area, keyed, panel, turn

# Drawn to match the height and optical weight of the physical rims.
LEFT = ((0, 1), (0.096, 1), (0.096, 0.09), (0.734, 0.09), (0.734, 0), (0, 0))
RIGHT = (
    (0, 0),
    (0, 1),
    (0.098, 1),
    (0.098, 0.495),
    (0.699, 1),
    (0.837, 1),
    (0.372, 0.579),
    (0.867, 0),
    (0.737, 0),
    (0.288, 0.494),
    (0.098, 0.345),
    (0.098, 0),
)
H = 44.0


def letter(group: object, name: str, points: tuple, ink: object, side: int) -> object:
    data = bpy.data.meshes.new(name)
    width = max(x for x, _ in points)
    n = len(points)
    vertices = [
        (H * (0.5 - y) * SCALE, d * SCALE, H * (x - (width if side < 0 else 0)) * SCALE)
        for d in (0, 1.7)
        for x, y in points
    ]
    edges = [(k, (k + 1) % n, (k + 1) % n + n, k + n) for k in range(n)]
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n)), *edges]
    data.from_pydata(vertices, [], faces)
    data.update()
    data.materials.append(ink)
    obj = place(group, name, data)
    bevel = obj.modifiers.new("Satin edge", "BEVEL")
    bevel.width = 0.172 * SCALE
    bevel.segments = 6
    bevel.harden_normals = True
    obj.modifiers.new("Flat face", "WEIGHTED_NORMAL")
    return obj


def final_lights(mats: dict) -> tuple:
    group = collection("06   LOOK")
    ink, _, shader, _ = surface("Smoke    /    bead-blasted titanium")
    put(
        shader,
        Base_Color=(0.063, 0.077, 0.102, 1.0),
        Metallic=0.49,
        Roughness=0.474,
        Coat_Weight=0.085,
    )
    left = letter(group, "L", LEFT, ink, -1)
    right = letter(group, "K", RIGHT, ink, 1)
    rim = area(
        group, "Edge light", (-54, -201, -161), (0, -70, 3), 22, 297, 2.4, COOL, 16
    )
    line = area(group, "Return", (46, -135, 192), (0, -70, 3), 84, 251, 1.1, WHITE, -13)
    for light in [rim, line]:
        light.visible_transmission = False
    flag = panel(
        group,
        "Optical scrim",
        [
            (0, (0.03, 0.04, 0.055)),
            (0.33, (0.032, 0.041, 0.053)),
            (0.48, (0.08, 0.20, 0.50)),
            (0.65, (0.025, 0.037, 0.074)),
            (1, (0.018, 0.028, 0.064)),
        ],
        0.51,
        30,
        24,
    )
    flag.rotation_mode = "QUATERNION"
    flag.rotation_quaternion = turn((0, 1, 0), -22)
    return left, right, rim, line, flag, mats[8]


def finish_look(prop: tuple, f: int, key: float) -> None:
    a, b, light, return_light, flag, lens = prop
    inset = letters(f)
    keyed(a, "location", (0, -68 * SCALE, -inset * SCALE), key)
    keyed(b, "location", (0, -68 * SCALE, (inset - 0.8) * SCALE), key)
    sweep = soft(f, 1486, 1584)
    strength = soft(f, 1440, 1488)
    keyed(
        flag,
        "location",
        (-15.4 * SCALE, -109 * SCALE, (69 + 26 * soft(f, 1440, 1496)) * SCALE),
        key,
    )
    keyed(
        light,
        "location",
        (-54 * SCALE, -201 * SCALE, (-161 + 316 * sweep) * SCALE),
        key,
    )
    keyed(light.data, "energy", 4.8 * strength, key)
    keyed(return_light.data, "energy", 0.98 * strength, key)

    tone = soft(f, 1480, 1539)
    for name in ("Porcelain rim", "Satin arm", "Obsidian acetate"):
        nodes = bpy.data.materials[name].node_tree.nodes
        color = nodes["Principled BSDF"].inputs["Base Color"]
        rgb = tuple(
            a * 0.79 * (1 - tone) + b * tone
            for a, b in zip((0.945, 0.953, 0.98), (0.068, 0.083, 0.116))
        )
        keyed(color, "default_value", (*rgb, 1.0), key)
    clear = soft(f, 1440, 1466)
    transmission = lens.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    keyed(
        transmission,
        "default_value",
        (0.884 + 0.098 * clear, 0.935 + 0.055 * clear, 1.0, 1.0),
        key,
    )
