"""Frosted resin and metal inlays. All color variants share the same optical geometry."""

import assembly
from finish import PORCELAIN

# Surface colors are scene linear.
PALETTE = (
    ("Frost", (0.945, 0.953, 0.98)),
    ("Sky", (0.431, 0.727, 0.99)),
    ("Lilac", (0.713, 0.572, 0.989)),
    ("Coral", (0.987, 0.301, 0.288)),
    ("Graphite", (0.154, 0.173, 0.204)),
)


def resin(mats: dict, finish: int) -> dict:
    name, color = PALETTE[finish]
    variants = {}
    for index in PORCELAIN.intersection(mats):
        base = mats[index]
        mat = base.copy()
        mat.name = f"{name}   •   {base.name}"
        p = mat.node_tree.nodes["Principled BSDF"]
        p.inputs["Base Color"].default_value = (*color, 1.0)
        mat.diffuse_color = (*color, 1)
        variants[base] = mat
    return variants


def clone_product(rigs: dict, mats: dict, finish: int) -> dict:
    group = assembly.collection(f"Finish    /    {PALETTE[finish][0]}")
    recolor = resin(mats, finish)
    controls = {}
    for i, original in rigs.items():
        part = original.copy()
        group.objects.link(part)
        part.name = f"{PALETTE[finish][0]}  •  {original.name}"
        part.parent = None if i == 0 else controls[0]
        controls[i] = part
        for child in original.children:
            if child.type != "MESH":
                continue
            obj = child.copy()
            group.objects.link(obj)
            obj.parent = part
            if obj.active_material in recolor:
                mat = recolor[obj.active_material]
                obj.material_slots[0].link = "OBJECT"
                obj.material_slots[0].material = mat
                obj.color = mat.diffuse_color
    return controls


def fleet(rigs: dict, mats: dict) -> list:
    return [rigs] + [clone_product(rigs, mats, i) for i in range(1, len(PALETTE))]
