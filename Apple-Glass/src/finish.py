"""Surface library for the close-ups and the studio."""

import bpy

# Internal dimensions are in mm. Blender scene units are centimetres.
SCALE = 0.01
CLEAR = {8, 22, 23, 24, 29}
PORCELAIN = {0, 20, 28, 32}
METALS = {
    1: ((0.88, 0.884, 0.90), 0.126),
    2: ((0.184, 0.19, 0.204), 0.26),
    6: ((0.539, 0.553, 0.575), 0.239),
    10: ((0.043, 0.048, 0.057), 0.201),
    11: ((0.82, 0.547, 0.256), 0.238),
    12: ((0.269, 0.27, 0.29), 0.17),
    18: ((0.392, 0.403, 0.448), 0.368),
    19: ((0.288, 0.312, 0.356), 0.31),
    25: ((0.574, 0.602, 0.627), 0.221),
    26: ((0.248, 0.257, 0.285), 0.315),
    27: ((0.869, 0.451, 0.235), 0.228),
    30: ((0.064, 0.066, 0.082), 0.36),
    31: ((0.97, 0.958, 0.912), 0.099),
    34: ((0.212, 0.226, 0.259), 0.239),
}
PLASTICS = {
    3: ((0.023, 0.023, 0.025), 0.41),
    4: ((0.018, 0.038, 0.124), 0.11),
    5: ((0.004, 0.006, 0.008), 0.26),
    7: ((0.009, 0.011, 0.014), 0.364),
    9: ((0.001, 0.002, 0.003), 0.074),
    13: ((0.007, 0.009, 0.012), 0.65),
    15: ((0.004, 0.005, 0.006), 0.127),
    16: ((0.143, 0.151, 0.159), 0.367),
    17: ((0.071, 0.079, 0.081), 0.325),
    21: ((0.622, 0.619, 0.626), 0.23),
    33: ((0.17, 0.188, 0.211), 0.248),
}


def surface(name: str) -> tuple:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    tree = m.node_tree
    p = tree.nodes["Principled BSDF"]
    p.location = (-190, 260)
    output = tree.nodes["Material Output"]
    output.location = (610, 245)
    return m, tree, p, output


def put(n: object, **params: object) -> None:
    for k, v in params.items():
        n.inputs[k.replace("_", " ")].default_value = v


def new(tree: object, kind: str, x: float, y: float) -> object:
    n = tree.nodes.new("ShaderNode" + kind)
    n.location = (x, y)
    return n


def soft_shadows(tree: object, p: object, output: object, strength: float) -> None:
    path = new(tree, "LightPath", -165, 600)
    tr = new(tree, "BsdfTransparent", -117, -392)
    tr.inputs[0].default_value = (strength, strength, strength, 1.0)
    mux = new(tree, "MixShader", 276, 296)
    tree.links.new(path.outputs["Is Shadow Ray"], mux.inputs[0])
    tree.links.new(p.outputs[0], mux.inputs[1])
    tree.links.new(tr.outputs[0], mux.inputs[2])
    tree.links.new(mux.outputs[0], output.inputs[0])


def noise(tree: object, freq: float, lo: float, hi: float) -> object:
    coords = new(tree, "TexCoord", -1310, -134)
    tex = new(tree, "TexNoise", -1090, -134)
    put(tex, Scale=freq, Detail=2.0, Roughness=0.621)
    span = new(tree, "MapRange", -824, -134)
    put(span, To_Min=lo, To_Max=hi)
    tree.links.new(coords.outputs["Object"], tex.inputs[0])
    tree.links.new(tex.outputs["Fac"], span.inputs[0])
    return span.outputs[0]


def opal(i: int, tree: object, p: object, out: object) -> None:
    transmit, roughness = {
        0: (0.64, 0.241),
        20: (0.641, 0.297),
        28: (0.754, 0.201),
        32: (0.719, 0.308),
    }[i]
    put(
        p,
        Base_Color=(0.945, 0.953, 0.98, 1.0),
        IOR=1.465,
        Transmission_Weight=transmit,
        Coat_Weight=0.275,
        Coat_Roughness=0.115,
        Coat_IOR=1.42,
    )
    tree.links.new(
        noise(tree, 2435.0, roughness - 0.022, roughness + 0.029), p.inputs["Roughness"]
    )
    soft_shadows(tree, p, out, 0.713)


def optical(i: int, tree: object, p: object, out: object) -> None:
    base, roughness, ior, thickness = {
        8: ((0.982, 0.99, 1.0), 0.009, 1.481, 111.0),
        22: ((0.546, 0.619, 0.75), 0.014, 1.58, 259.0),
        23: ((0.737, 0.84, 0.989), 0.017, 1.63, 387.0),
        24: ((0.967, 0.857, 0.843), 0.019, 1.59, 472.0),
        29: ((0.992, 0.998, 1.0), 0.01, 1.52, 212.0),
    }[i]
    put(
        p,
        Base_Color=(*base, 1.0),
        IOR=ior,
        Roughness=roughness,
        Transmission_Weight=1.0,
        Thin_Film_Thickness=thickness,
        Thin_Film_IOR={8: 1.217, 22: 1.65}.get(i, 2.05),
    )
    if i == 8:
        put(p, Specular_IOR_Level=0.278)
    soft_shadows(tree, p, out, 0.974)


def conductor(i: int, tree: object, p: object, product: bool) -> None:
    color, rough = METALS[i]
    put(p, Base_Color=(*color, 1.0), Metallic=1.0, Roughness=rough)
    if i in (25, 34, 26, 6, 2):
        tree.links.new(
            noise(tree, 2416.0, rough - 0.072, rough + 0.061), p.inputs["Roughness"]
        )
    if i == 25:
        put(p, Thin_Film_Thickness=187.0, Thin_Film_IOR=1.55, Anisotropic=0.73)
        tangent = new(tree, "Tangent", -710, -386)
        tangent.direction_type = "RADIAL"
        tangent.axis = "X"
        tree.links.new(tangent.outputs[0], p.inputs["Tangent"])
    if i == 1:
        put(p, Anisotropic=0.17)
    if i in (6, 11, 26) or (i == 1 and product):
        bump = new(tree, "Bump", -470, -300)
        put(bump, Strength=0.157, Distance=0.000066)
        if i == 1:
            put(bump, Strength=0.076, Distance=0.000032)
        if not product:
            put(bump, Strength=0.128, Distance=0.000045)
        color = noise(tree, 4480.0 if product else 3660.0, 0.02, 0.96)
        tree.links.new(color, bump.inputs["Height"])
        tree.links.new(bump.outputs[0], p.inputs["Normal"])
    if i in (10, 30):
        put(p, Coat_Weight=0.071, Coat_Roughness=0.207)


def build(name: str, i: int, product: bool = True) -> bpy.types.Material:
    m, tree, p, out = surface(name)
    if i in PORCELAIN:
        opal(i, tree, p, out)
    elif i in CLEAR:
        optical(i, tree, p, out)
    elif i in METALS:
        conductor(i, tree, p, product)
    else:
        color, rough = PLASTICS[i]
        put(p, Base_Color=(*color, 1.0), Roughness=rough)
        if i == 5:
            put(p, Emission_Color=(0.91, 0.986, 1.0, 1.0), Emission_Strength=0.0)
    m.diffuse_color = tuple(p.inputs["Base Color"].default_value)
    return m


def spectral_panel(
    name: str, colors: list, strength: float, axis: str = "X"
) -> bpy.types.Material:
    m, tree, p, out = surface(name)
    tree.nodes.remove(p)
    tc = new(tree, "TexCoord", -850, 0)
    split = new(tree, "SeparateXYZ", -635, 0)
    ramp = new(tree, "ValToRGB", -410, 0)
    palette = ramp.color_ramp
    palette.interpolation = "B_SPLINE"
    palette.elements.remove(palette.elements[1])
    for k, (pos, c) in enumerate(colors):
        elem = palette.elements.new(pos) if k else palette.elements[0]
        elem.position = pos
        elem.color = (*c, 1.0)
    emission = new(tree, "Emission", 55, 206)
    put(emission, Strength=strength)
    tree.links.new(tc.outputs["Generated"], split.inputs[0])
    tree.links.new(split.outputs[axis], ramp.inputs[0])
    tree.links.new(ramp.outputs[0], emission.inputs[0])
    tree.links.new(emission.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m
