import json
from collections import defaultdict
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

from button import crown_parts
from finish import SCALE, build

BASE = Path(__file__).resolve().parents[1]
SCENE = bpy.context.scene


def empty(collection: object, name: str, location: tuple = (0, 0, 0)) -> object:
    control = place(collection, name, None)
    control.empty_display_type = "PLAIN_AXES"
    control.empty_display_size = 0.048
    control.location = Vector(location) * SCALE
    return control


def collection(name: str) -> object:
    group = bpy.data.collections.new(name)
    SCENE.collection.children.link(group)
    return group


def place(group: object, name: str, data: object) -> object:
    obj = bpy.data.objects.new(name, data)
    group.objects.link(obj)
    return obj


def geometry(folder: Path) -> tuple:
    spec = json.loads((folder / "model.json").read_text())
    v = np.fromfile(folder / "verts.bin", "<f4").reshape(-1, 8)
    index = np.fromfile(folder / "indices.bin", "<u4")
    chunks = defaultdict(list)
    for name, material, g, a, n, k, count in spec["parts"]:
        section = name.split(" · ")[0].split(" • ")[0]
        if section.startswith(("R  ", "L  ")) and not g:
            section = section[3:]
        chunks[(g, material, section)].append(
            (v[a : a + n, :6], index[k : k + count] - a)
        )
    return spec["materials"], chunks


def mesh_from_parts(parts: list, name: str, mat: object, pivot: tuple) -> object:
    v = np.vstack([row[0] for row in parts])
    offsets = np.cumsum([0] + [len(vs) for vs, _ in parts[:-1]])
    i = np.concatenate([f + int(off) for off, (_, f) in zip(offsets, parts)])
    coords = np.ascontiguousarray((v[:, :3] - pivot) * SCALE, dtype="f4")
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(coords))
    mesh.vertices.foreach_set("co", coords.ravel())
    mesh.loops.add(len(i))
    mesh.loops.foreach_set("vertex_index", i.astype("i4"))
    mesh.polygons.add(len(i) // 3)
    mesh.polygons.foreach_set("loop_start", np.arange(0, len(i), 3, dtype="i4"))
    mesh.polygons.foreach_set("use_smooth", np.ones(len(i) // 3, dtype=bool))
    mesh.update(calc_edges=True)
    mesh.normals_split_custom_set_from_vertices(v[:, 3:].tolist())
    mesh.materials.append(mat)
    return mesh


REMOVABLE = {
    "Anti-glare lands",
    "Asphere",
    "Camera carrier",
    "Flush black port",
    "Inner barrel",
    "Optical bench",
    "Protective sapphire",
    "Pupil trim",
    "Recording annulus",
    "Sensor",
    "Stop",
}


def product(
    optics: bool = False, installation: bool = False, *, detail: bool = False
) -> tuple:
    root = BASE / "build"
    materials, chunks = geometry(root / "optics" if optics else root)
    if optics and not installation:
        chunks = {key: val for key, val in chunks.items() if key[0] < 33}
    if not optics and installation:
        chunks = {key: val for key, val in chunks.items() if key[2] not in REMOVABLE}
    m = {
        i: build(materials[i], i, not optics)
        for i in sorted({key[1] for key in chunks})
    }
    controls = collection("01   Motion")
    casing = collection("02   Optical assembly" if optics else "02   Opal acetate")
    core = collection("03   Mechanism")
    pivots = {0: (0.0, 0.0, 0.0), 1: (68.65, 15.3, 13.56), 2: (-68.65, 15.3, 13.56)}
    keys = sorted({key[0] for key in chunks})
    names = {0: "Face", 1: "Right hinge", 2: "Left hinge"}
    rigs = {
        i: empty(
            controls, names.get(i, f"Element {i - 9:02}"), pivots.get(i, (0, 0, 0))
        )
        for i in keys
    }
    if optics:
        for i in range(21, 33):
            rigs[i].parent = rigs[15]
    else:
        for i in (1, 2):
            rigs[i].parent = rigs[0]
    for (group, idx, name), lst in chunks.items():
        if detail and name.removeprefix("R  ").removeprefix("L  ") in {
            "Cap",
            "Camera control",
            "Control seat",
        }:
            lst = crown_parts(lst)
        geo = mesh_from_parts(lst, name, m[idx], pivots.get(group, (0, 0, 0)))
        item = place(casing if idx in (0, 8, 20, 28, 32) or optics else core, name, geo)
        item.parent = rigs[group]
        item.color = m[idx].diffuse_color
    return rigs, m
