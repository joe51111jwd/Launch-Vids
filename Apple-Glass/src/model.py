"""An original P3 eyewear concept. Dimensions in millimetres, front looking towards -Y."""

import json
from pathlib import Path

import mapbox_earcut as earcut
import numpy as np
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.spatial import Delaunay
from shapely import Polygon, contains_xy

ROOT = Path(__file__).resolve().parents[1]
MATERIALS = [
    "Obsidian acetate",
    "Palladium",
    "Graphite titanium",
    "Micro mesh",
    "Sapphire",
    "Capture light",
    "Brushed steel",
    "Gasket",
    "Optical clear",
    "Iris",
    "Black PVD",
    "Gold",
    "Chamfer",
    "Recess",
    "Fluorite",
    "Polished onyx",
    "Flex",
    "Baffle",
    "Steel chassis",
    "Power cell",
    "Porcelain rim",
    "Silver ceramic",
    "Sapphire cover",
    "Dichroic blue",
    "Dichroic rose",
    "Circular brushing",
    "Pinhole mesh",
    "Warm flex",
    "Frosted return",
    "Fused quartz",
    "Iris blades",
    "Polished chamfer",
    "Satin arm",
    "Micro etch",
    "Steel collar",
]
PORT_X, PORT_Z = 67.27, 15.40
HINGE = (68.65, 15.3, 13.56)


def unit(v: np.ndarray) -> np.ndarray:
    return v / np.maximum(1e-15, np.linalg.norm(v, axis=-1, keepdims=True))


def area(p: np.ndarray) -> float:
    return float(
        np.sum(p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1)) / 2
    )


def perimeter(points: np.ndarray, n: int) -> np.ndarray:
    points = np.vstack([points, points[0]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    smooth = CubicSpline(s, points, bc_type="periodic")
    pts = smooth(np.linspace(0, s[-1], 10 * n + 1))
    dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    return smooth(
        np.interp(np.arange(n) * dist[-1] / n, dist, np.linspace(0, s[-1], len(pts)))
    )


def outline() -> np.ndarray:
    right = np.array(
        [
            (0, 16.05),
            (4.2, 15.76),
            (8.45, 15.2),
            (13.5, 17.35),
            (21.4, 20.72),
            (32.4, 22.65),
            (44.4, 22.84),
            (56, 22.05),
            (66.8, 20.96),
            (70.25, 20.15),
            (71.85, 18.8),
            (72.36, 16.6),
            (72.05, 10.8),
            (71.32, 8.2),
            (69.97, 7.1),
            (67.4, 6.3),
            (65.47, 3.6),
            (64.53, -1.8),
            (62.1, -10.4),
            (57.48, -17.12),
            (50.1, -21.5),
            (39.15, -23.08),
            (28.6, -22.32),
            (19.49, -18.81),
            (13.18, -12.61),
            (9.28, -3.1),
            (7.72, 3.3),
            (6.15, 6.97),
            (3.68, 8.66),
            (0, 9.19),
        ]
    )
    return np.vstack([right, right[-2:0:-1] * (-1, 1)])[::-1]


def lens_path() -> np.ndarray:
    path = perimeter(
        np.array(
            [
                (11.72, 5.0),
                (12.3, 0.7),
                (14.2, -5.94),
                (17.35, -11.65),
                (22.3, -16.05),
                (29.7, -18.94),
                (38.9, -19.67),
                (48.93, -18.14),
                (55.67, -14.1),
                (59.52, -8.07),
                (61.36, -0.35),
                (61.55, 5.61),
                (60.11, 11.06),
                (56.67, 14.96),
                (50.84, 17.26),
                (41.54, 18.51),
                (32.5, 18.27),
                (24.41, 16.88),
                (17.79, 14.26),
                (13.37, 10.61),
            ]
        ),
        416,
    )
    # Lighter lower eyewires with a little more material above the bridge.
    normals = outward(path)
    extra = 1.262 + 0.27 * normals[:, 1] + 0.226 * np.maximum(0, normals[:, 1])
    return path + normals * extra[:, None]


def outward(points: np.ndarray) -> np.ndarray:
    d = unit(np.roll(points, -1, 0) - np.roll(points, 1, 0))
    return d[:, ::-1] * (1, -1)


def smooth_ring(w: float, h: float, r: float, count: int) -> np.ndarray:
    r = min(r, min(w, h) * 0.5 - 0.0001)
    arc = count // 4 - 3
    paths = []
    for j in range(4):
        t = np.linspace(j * np.pi / 2, (j + 1) * np.pi / 2, arc)
        center = np.sign([np.cos(t.mean()), np.sin(t.mean())]) * (w / 2 - r, h / 2 - r)
        segment = r * np.stack((np.cos(t), np.sin(t)), axis=1) + center
        paths.append(segment)
        tip = segment[-1].copy()
        tip[j % 2] *= -1
        paths.append(np.linspace(segment[-1], tip, 5)[1:-1])
    return np.vstack(paths)


def circle(radius: float, n: int = 96) -> np.ndarray:
    t = np.arange(n) * np.pi * 2 / n
    return radius * np.array([np.cos(t), np.sin(t)]).T


def bow(x: np.ndarray, z: np.ndarray) -> np.ndarray:
    return 0.00152 * x**2 + 0.00057 * z**2 - 0.023 * z


def curved(p: np.ndarray, depth: float) -> np.ndarray:
    x, z = p.T
    return np.stack([x, bow(x, z) + depth, z], -1)


def plane(p: np.ndarray, depth: float) -> np.ndarray:
    return np.column_stack((p[:, 0], np.full(len(p), depth), p[:, 1]))


class Model:
    def __init__(self) -> None:
        self.vs, self.ix, self.parts = [], [], []
        self.v_count = self.i_count = self.group = 0
        self.basis = np.eye(3)
        self.offset = np.zeros(3)
        self.prefix = ""

    def axes(self, offset: tuple, x: tuple, y: tuple, z: tuple) -> None:
        self.basis = np.array([x, y, z])
        self.offset = np.array(offset)

    def add(
        self, name: str, mat: int, p: np.ndarray, normals: np.ndarray, tris: np.ndarray
    ) -> None:
        x = p.reshape(-1, 3) @ self.basis + self.offset
        n = unit(normals.reshape(-1, 3) @ self.basis)
        t = np.array(tris).reshape(-1, 3)
        a, b, c = x[t].transpose(1, 0, 2)
        wrong = np.einsum("ij,ij->i", np.cross(b - a, c - a), n[t[:, 0]]) < 0
        t[wrong] = t[wrong, ::-1]
        self.vs.append(
            np.column_stack([x, n, np.full(len(x), mat), np.full(len(x), self.group)])
        )
        self.ix.append(t + self.v_count)
        self.parts.append(
            [
                self.prefix + name,
                mat,
                self.group,
                self.v_count,
                len(x),
                self.i_count,
                t.size,
            ]
        )
        self.v_count += len(x)
        self.i_count += t.size

    def grid(
        self,
        name: str,
        mat: int,
        grid: np.ndarray,
        flip: bool = False,
        normals: np.ndarray | None = None,
    ) -> None:
        m, n = grid.shape[:2]
        a = np.arange((m - 1) * n)
        b = a // n * n + (a + 1) % n
        tri = np.column_stack([a, a + n, b, b, a + n, b + n])
        if normals is None:
            du = np.roll(grid, -1, 1) - np.roll(grid, 1, 1)
            dv = unit(np.diff(grid, axis=0))
            dv = np.concatenate([dv[:1], dv[1:] + dv[:-1], dv[-1:]])
            normals = unit(np.cross(dv, du))
        self.add(name, mat, grid, -normals if flip else normals, tri)

    def face(
        self,
        name: str,
        mat: int,
        paths: list,
        y: float,
        back: bool = False,
        bend: bool = False,
    ) -> None:
        points = np.vstack(paths)
        ends = np.cumsum([len(p) for p in paths]).astype(np.uint32)
        if bend:
            domain = Polygon(paths[0], paths[1:])
            a, b, c, d = domain.bounds
            design = np.mgrid[a:c:1.1, b:d:1.1].reshape(2, -1).T
            points = np.vstack(
                [points, design[contains_xy(domain.buffer(-0.23), *design.T)]]
            )
            tri = Delaunay(points).simplices
            tris = tri[contains_xy(domain, *points[tri].mean(1).T)]
        else:
            tris = earcut.triangulate_float64(points, ends)
        pos = (curved if bend else plane)(points, y)
        ns = np.zeros_like(pos)
        ns[:, 1] = -1
        if bend:
            ns[:, 0] = 0.00304 * points[:, 0]
            ns[:, 2] = 0.00114 * points[:, 1] - 0.023
        self.add(name, mat, pos, -ns if back else ns, tris)

    def write(self, target: Path) -> None:
        target.mkdir(exist_ok=True, parents=True)
        np.vstack(self.vs).astype("<f4").tofile(target / "verts.bin")
        np.vstack(self.ix).astype("<u4").tofile(target / "indices.bin")
        (target / "model.json").write_text(
            json.dumps({"materials": MATERIALS, "parts": self.parts})
        )


def rolled_edge(
    m: Model,
    name: str,
    mat: int,
    path: np.ndarray,
    y: float,
    depth: float,
    r: float,
    inner: bool = False,
    bend: bool = False,
) -> np.ndarray:
    ray = outward(path) * (-1 if inner else 1)
    a = np.linspace(0, np.pi / 2, 12)
    inset = np.r_[1 - np.sin(a), np.zeros(1), 1 - np.cos(a)] * r
    levels = y + np.r_[r * (1 - np.cos(a)), depth / 2, depth - r * (1 - np.sin(a))]
    pts = path[None] - ray[None] * inset[:, None, None]
    grid = np.array([(curved if bend else plane)(q, k) for q, k in zip(pts, levels)])
    norm = np.zeros_like(grid)
    norm[:, :, ::2] = ray * np.r_[np.sin(a), 1.0, np.cos(a)][:, None, None]
    norm[:, :, 1] = np.r_[-np.cos(a), 0, np.sin(a)][:, None]
    if bend:
        norm[:, :, 0] -= norm[:, :, 1] * 0.00304 * grid[:, :, 0]
        norm[:, :, 2] -= norm[:, :, 1] * (0.00114 * grid[:, :, 2] - 0.023)
    m.grid(name, mat, grid, normals=norm)
    return pts[0]


def solid(
    m: Model,
    name: str,
    mat: int,
    path: np.ndarray,
    y: float,
    depth: float,
    radius: float,
    inner: np.ndarray | None = None,
) -> None:
    paths = [rolled_edge(m, name + " · edge", mat, path, y, depth, radius)]
    if inner is not None:
        paths.append(
            rolled_edge(m, name + " · seat", mat, inner, y, depth, radius, True)
        )
    m.face(name, mat, paths, y)
    m.face(name + " · return", mat, paths, y + depth, True)


def frame(m: Model) -> None:
    outer = perimeter(outline(), 1280)
    holes = [lens_path(), lens_path()[::-1] * (-1, 1)]
    paths = [rolled_edge(m, "Continuous brow", 20, outer, 0, 5.1, 0.918, bend=True)]
    for index, p in enumerate(holes):
        paths.append(
            rolled_edge(m, f"Eyewire {index + 1}", 20, p, 0, 5.1, 0.679, True, True)
        )
        glass(m, p, index)
    hole = circle(2.843, 184) + (PORT_X, PORT_Z)
    paths.append(rolled_edge(m, "Round aperture", 20, hole, 0, 5.1, 0.202, True, True))
    m.face("Sculpted front", 20, paths, 0, bend=True)
    m.face("Bridge interior", 20, paths, 5.1, True, True)


def glass(m: Model, p: np.ndarray, index: int) -> None:
    center = np.array([np.sign(p[:, 0].mean()) * 36.8, -0.4])
    rel = p - center
    radius = np.linspace(0.00012, 1.0034, 55)
    q = center + rel[None] * radius[:, None, None]
    x, z = q.transpose(2, 0, 1)
    dx = x - center[0]
    for side in (1, -1):
        k = 0.00163
        j = 0.00251
        y = bow(x, z) + (1.18 if side == 1 else 2.43) + k * dx**2 + j * z**2
        norm = (
            np.stack(
                [
                    0.00304 * x + 2 * k * dx,
                    -np.ones_like(x),
                    (0.00114 + 2 * j) * z - 0.023,
                ],
                -1,
            )
            * side
        )
        points = np.stack([x, y, z], -1)
        m.grid(f"Meniscus {index + 1} / {side}", 8, points, normals=norm)
        if side == 1:
            front = points[-1]
        else:
            m.grid("Polished optical edge", 8, np.stack([front, points[-1]]))
    inset = np.array(
        [
            curved(p - outward(p) * d, y)
            for d, y in [
                (-0.12, 2.23),
                (0.002, 2.36),
                (0.059, 2.46),
                (0.052, 2.68),
                (-0.12, 2.79),
            ]
        ]
    )
    m.grid("Clear mount", 28, inset, flip=True)


def pads(m: Model, s: int) -> None:
    phi = np.linspace(-np.pi / 2 + 0.001, np.pi / 2 - 0.001, 40)[:, None]
    theta = np.arange(64) * 2 * np.pi / 64
    z = 8.8 * np.sin(phi) - 0.1 + theta * 0
    x = s * (9.26 - 0.316 * z + 1.83 * np.cos(phi) * np.cos(theta))
    y = 5.05 + (4.05 - 0.071 * z) * np.cos(phi) * np.sin(theta)
    m.grid("Saddle", 20, np.stack([x, y, z], -1), flip=s == 1)


def optic(
    m: Model,
    name: str,
    mat: int,
    r: float,
    y: float,
    thick: float,
    front: float,
    back: float,
) -> None:
    path = circle(1.0, 208)
    q = np.linspace(0.00003, 1.0, 47)
    faces = []
    for sign, base, sag in [(-1, y, front), (1, y + thick, back)]:
        xyz = np.array(
            [plane(r * w * path, base + sign * sag * (1 - w * w)) for w in q]
        )
        normals = xyz.copy()
        normals[:, :, 1] = sign
        normals[:, :, ::2] = 2 * sag * xyz[:, :, ::2] / (r * r)
        m.grid(name + " • optical face", mat, xyz, normals=normals)
        faces.append(xyz[-1])
    m.grid(name + " • perimeter", mat, np.array(faces))


def objective(m: Model, s: int) -> None:
    x, z = s * PORT_X, PORT_Z
    m.axes((x, bow(x, z), z), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    a = 0.00304 * x
    v = unit(np.array([1, a, 0]))
    w = unit(np.array([-a, 1, 0.0054]))
    m.axes(m.offset, v, w, np.cross(v, w))
    if s < 0:
        status(m)
        return
    housing(m)
    optical_bench(m)


def status(m: Model) -> None:
    solid(m, "Status backing", 18, smooth_ring(5.24, 5.23, 1.83, 80), 3.22, 1.02, 0.38)
    solid(m, "Status window", 21, smooth_ring(2.48, 0.83, 0.415, 80), 1.08, 2.21, 0.29)


def housing(m: Model) -> None:
    solid(
        m, "Ceramic gasket", 7, circle(2.855, 184), 0.05, 4.92, 0.055, circle(2.64, 184)
    )
    solid(
        m,
        "Flush black port",
        15,
        circle(2.79, 192),
        -0.155,
        1.02,
        0.101,
        circle(2.04, 192),
    )
    solid(
        m,
        "Pupil trim",
        10,
        circle(2.686, 192),
        -0.163,
        0.098,
        0.019,
        circle(2.585, 192),
    )
    solid(
        m,
        "Recording annulus",
        5,
        circle(2.491, 192),
        -0.171,
        0.091,
        0.014,
        circle(2.405, 192),
    )
    solid(m, "Camera carrier", 17, smooth_ring(6.72, 6.85, 2.72, 80), 3.7, 1.18, 0.29)
    solid(
        m, "Inner barrel", 10, circle(2.245, 152), 0.48, 3.4, 0.046, circle(1.899, 152)
    )
    solid(m, "Sensor", 9, circle(1.968, 148), 3.46, 0.24, 0.062)
    optic(m, "Protective sapphire", 22, 2.233, -0.171, 0.181, 0.064, -0.031)


def optical_bench(m: Model) -> None:
    for j in range(4):
        r = [1.847, 1.772, 1.594, 1.746][j]
        y = [0.138, 1.032, 1.937, 2.54][j]
        mat = [23, 29, 24, 23][j]
        optic(
            m,
            "Asphere",
            mat,
            r,
            y,
            0.28,
            [0.066, 0.43, 0.251, 0.24][j],
            [0.33, -0.155, 0.183, 0.278][j],
        )
        solid(
            m,
            "Optical bench",
            10,
            circle(1.952, 136),
            y - 0.04,
            0.41,
            0.021,
            circle(r - 0.014, 136),
        )
    solid(m, "Stop", 30, circle(1.93, 124), 1.594, 0.133, 0.025, circle(0.744, 124))
    for k in range(8):
        solid(
            m,
            "Anti-glare lands",
            10,
            circle(1.934, 128),
            0.026 + 0.014 * k,
            0.008,
            0.002,
            circle(1.795 + 0.018 * k, 128),
        )


def internals(m: Model, s: int) -> None:
    m.axes(
        (s * 69.0, 17.0, 13.56),
        (0.022 * s, 1.0, -0.022),
        (-s, 0.022, 0),
        (0, 0.022, 1.0),
    )

    def module(
        name: str,
        material: int,
        y: float,
        z: float,
        w: float,
        h: float,
        depth: float,
        d: float,
        radius: float,
    ) -> None:
        outline = smooth_ring(w, h, radius, 36) + (y, z)
        solid(m, name, material, outline, depth, d, min(radius * 0.67, d * 0.34))

    module("Internal ribbon", 16, 33.0, 0, 64.0, 3.1, -0.34, 0.64, 0.78)
    for i in range(5):
        module("Flex trace", 27, 32.9, 0.42 * (i - 2), 62.8, 0.097, -0.40, 0.084, 0.04)
    for i in range(6):
        module(
            "Board contact", 25, 17.6 + i * 1.18, -3.7, 0.62, 0.29, -1.51, 0.41, 0.125
        )
    for j in range(3):
        module(
            "Power management", 10, 13.2 + j * 0.81, 1.2, 0.56, 1.78, -2.17, 0.43, 0.13
        )
    module("Insulation", 12, 39.9, 0, 18.9, 5.8, -1.94, 0.48, 0.91)
    for i in range(8):
        module(
            "Connector", 11, 51.58 + i * 0.399, -0.22, 0.244, 2.99, -1.97, 0.31, 0.072
        )
    module("Logic carrier", 16, 14.0, 0.0, 27.0, 8.95, -1.26, 2.62, 1.58)
    module("End cap", 18, 1.39, 0.0, 2.28, 8.12, -1.73, 3.17, 0.72)
    module("SiP housing", 17, 11.2, 0.0, 8.86, 7.38, -2.02, 1.08, 1.06)
    module("Heat spreader", 18, 20.71, 0.33, 7.92, 6.87, -1.81, 1.01, 1.21)
    module("Cell frame", 17, 39.93, 0.0, 22.0, 7.87, -1.71, 3.49, 1.5)
    module("Power cell", 19, 39.88, 0.0, 20.27, 6.81, -1.91, 0.65, 1.02)
    module("Transducer case", 18, 57.0, 0.0, 10.99, 6.61, -1.06, 2.54, 1.07)
    module("Driver", 17, 57.0, 0.0, 9.41, 5.04, -1.52, 0.73, 2.49)
    for k in range(3):
        module(
            "Flex coupling", 18, 26.0 + k * 0.65, 0.32, 0.39, 4.49, -1.81, 0.83, 0.14
        )
    for y in (4.2, 15.97, 24.9, 52.59, 61.13):
        for z in (-2.46, 2.46):
            solid(m, "Standoff", 18, circle(0.543, 24) + (y, z), -2.16, 1.57, 0.097)
            solid(m, "Pin", 17, circle(0.269, 28) + (y, z), -2.23, 0.14, 0.043)


def groove(
    m: Model, name: str, mat: int, major: float, minor: float, y: float, n: int = 144
) -> None:
    theta = np.linspace(0, 2 * np.pi, 13)
    band = np.array(
        [
            plane(circle(major + minor * np.cos(t), n), y + minor * np.sin(t))
            for t in theta
        ]
    )
    m.grid(name, mat, band)


def screw(m: Model, x: float, z: float, y: float) -> None:
    solid(
        m, "Bushed fastening", 10, circle(0.576, 72) + (x, z), y + 0.025, 0.268, 0.061
    )
    t = np.linspace(0, 2 * np.pi, 97)[:-1]
    r = 0.184 + 0.04 * np.cos(t * 5)
    star = np.stack([np.cos(t) * r + x, np.sin(t) * r + z], -1)
    outer = rolled_edge(
        m, "Titanium fastening", 6, circle(0.486, 96) + (x, z), y, 0.25, 0.059
    )
    inner = rolled_edge(m, "Socket bevel", 2, star, y, 0.145, 0.012, True)
    m.face("Cap face", 6, [outer, inner], y)
    m.face("Socket floor", 7, [inner], y + 0.145)
    solid(
        m,
        "Seating ring",
        1,
        circle(0.491, 96) + (x, z),
        y + 0.033,
        0.06,
        0.008,
        circle(0.463, 96) + (x, z),
    )


def perforate(m: Model) -> None:
    # Separate curved bores retain the tiny specular lip at oblique angles.
    upper = [circle(2.75, 192)]
    lower = [upper[0]]
    theta = np.linspace(0, np.pi * 0.5, 6)
    ring = circle(1.0, 40)
    radii = np.r_[0.079 + 0.008 * (1 - np.sin(theta)), 0.079]
    ys = np.r_[-0.342 + 0.008 * (1 - np.cos(theta)), -0.314]
    for row in range(-11, 12):
        for col in range(-11, 12):
            q = np.array(((col + 0.5 * (row % 2)) * 0.258, row * 0.22343))
            if np.linalg.norm(q) >= 2.46:
                continue
            upper.append(q + radii[0] * ring)
            lower.append(q + radii[-1] * ring)
            band = np.array([plane(q + r * ring, y) for r, y in zip(radii, ys)])
            norms = np.zeros_like(band)
            norms[:, :, ::2] = -ring * np.r_[np.sin(theta), 1.0][:, None, None]
            norms[:, :, 1] = -np.r_[np.cos(theta), 0.0][:, None]
            m.grid("Vent wall", 26, band, normals=norms)
    m.face("Perforated steel", 26, upper, -0.342)
    m.face("Perforated return", 26, lower, -0.314, True)


def transducer(m: Model, s: int) -> None:
    x, z, w, _h = stem_shape(73.0)
    m.axes((s * (x - w), 73.0, z), (0, -s, 0.03 * s), (s, 0, 0), (0, 0.03, 1.0))
    solid(m, "Acoustic seal", 7, circle(4.09, 184), -0.246, 0.78, 0.188)
    solid(
        m, "Titanium lip", 1, circle(3.91, 192), -0.377, 0.3, 0.063, circle(3.56, 192)
    )
    solid(
        m,
        "Machined sound port",
        25,
        circle(3.639, 192),
        -0.397,
        0.293,
        0.042,
        circle(2.68, 192),
    )
    for k in range(5):
        groove(m, "Turning", 34, 3.298 + 0.054 * k, 0.008, -0.396)
    groove(m, "Inner wire", 1, 2.773, 0.046, -0.386)
    groove(m, "Screen band", 10, 2.712, 0.047, -0.368)
    for j in range(11):
        groove(m, "Polish", 25, 2.842 + 0.031 * j, 0.0034, -0.394, 192)
    solid(m, "Damping screen", 13, circle(2.744, 128), -0.273, 0.069, 0.012)
    perforate(m)
    terminals(m, s)


def terminals(m: Model, s: int) -> None:
    for sgn in (-1, 1):
        screw(m, sgn * 4.807, sgn * 1.77, -0.238)
    x, z, w, _h = stem_shape(80.15 if s > 0 else 65.85)
    m.axes(
        (s * (x - w), 73.0, z + 0.03 * 7.15), (0, -s, 0.03 * s), (s, 0, 0), (0, 0.03, 1)
    )
    for i in range(3):
        p = circle(0.658, 64) + (-7.15, 1.87 * (i - 1))
        solid(m, "Terminal well", 7, p, -0.203, 0.361, 0.065)
        solid(
            m,
            "Charge contact",
            11,
            circle(0.498, 88) + (-7.15, 1.87 * (i - 1)),
            -0.262,
            0.249,
            0.075,
        )


class LogoPen(BasePen):
    def __init__(self) -> None:
        super().__init__(None)
        self.paths = []

    def _moveTo(self, p: tuple) -> None:
        self.paths.append([np.array(p)])

    def _lineTo(self, p: tuple) -> None:
        self.paths[-1].append(np.array(p))

    def _qCurveToOne(self, p1: tuple, p2: tuple) -> None:
        p0 = self.paths[-1][-1]
        for t in np.linspace(0.125, 1, 8):
            self.paths[-1].append(
                (1 - t) ** 2 * p0
                + 2 * t * (1 - t) * np.array(p1)
                + t * t * np.array(p2)
            )


def logo(m: Model, s: int) -> None:
    source = Path("/System/Library/Fonts/SFNS.ttf")
    cached = ROOT / "build" / "mark.json"
    if not cached.exists():
        font = TTFont(source)
        pen = LogoPen()
        font.getGlyphSet()[font.getBestCmap()[0xF8FF]].draw(pen)
        pts = np.vstack(pen.paths)
        mid = (pts.max(0) + pts.min(0)) / 2
        paths = [
            ((np.array(p) - mid) * 4.35 / np.ptp(pts[:, 1])).tolist() for p in pen.paths
        ]
        cached.parent.mkdir(parents=True, exist_ok=True)
        cached.write_text(json.dumps(paths))
    for path in json.loads(cached.read_text()):
        p = np.array(path)
        if np.allclose(p[0], p[-1]):
            p = p[:-1]
        if area(p) < 0:
            p = p[::-1]
        smooth = Polygon(p).buffer(-0.052, quad_segs=14).buffer(0.052, quad_segs=14)
        p = np.asarray(smooth.exterior.coords)[:-1]
        if area(p) < 0:
            p = p[::-1]
        p = perimeter(p, 512 if len(path) > 140 else 168)
        if not Polygon(p - outward(p) * 0.024).is_valid:
            raise ValueError("Inlay bevel self-intersection")
        solid(m, "Polished inlay", 1, p, -0.102, 0.29, 0.024)


def stem_shape(y: np.ndarray) -> np.ndarray:
    nodes = [
        (12.15, 68.63, 13.73, 3.3, 5.77),
        (17.4, 68.68, 13.55, 3.36, 5.73),
        (34, 69.44, 13.12, 3.56, 5.74),
        (51, 70.08, 12.9, 3.44, 5.44),
        (74, 70.04, 12.34, 3.2, 4.94),
        (85, 69.2, 12.0, 2.89, 4.25),
        (97, 67.65, 11.55, 2.09, 2.89),
        (105, 66.13, 10.72, 1.95, 2.7),
        (112, 64.35, 8.5, 1.93, 2.72),
        (123, 61.33, 2.05, 2.02, 2.95),
        (136, 57.35, -7.99, 2.06, 3.11),
        (144.8, 54.42, -13.62, 1.87, 3.31),
        (148, 53.5, -14.8, 1.69, 2.94),
        (149.6, 53.1, -15.3, 1.35, 2.21),
        (150.6, 52.83, -15.58, 0.62, 1.09),
        (150.83, 52.77, -15.63, 0.01, 0.01),
    ]
    arr = np.array(nodes)
    return PchipInterpolator(arr[:, 0], arr[:, 1:])(y)


def arm(m: Model, s: int) -> None:
    ts = np.r_[
        16.17,
        16.22,
        16.31,
        16.43,
        16.58,
        16.75,
        np.linspace(17, 144, 152),
        np.linspace(145, 150.83, 30),
    ]
    shape = stem_shape(ts)
    shape[:6, 2:] -= np.array([0.62, 0.39, 0.25, 0.14, 0.06, 0.015])[:, None]
    loops = []
    for y, (x, z, w, h) in zip(ts, shape):
        p = smooth_ring(2 * w, 2 * h, min(1.99, w * 0.96), 88)
        p[:, 0] *= 1 - 0.048 * (p[:, 1] / h) ** 2
        loops.append(plane(p * (s, 1) + (s * x, z), y))
    m.grid("Swept temple", 32, np.array(loops), flip=s < 0)
    m.face("Joint face", 0, [loops[0][:, ::2]], ts[0])
    m.face("Arm tip", 0, [loops[-1][:, ::2]], ts[-1], back=True)
    x, z, w, h = stem_shape(26.4)
    m.axes(
        (s * (x + w), 26.4, z), (0.062, s, -0.023 * s), (-s, 0.062, 0), (0, 0.023, 1)
    )
    logo(m, s)
    for j in range(2):
        x, z, w, h = stem_shape(34.7 + j * 1.2)
        m.axes((s * (x + w), 34.7 + j * 1.2, z - 2), (0, s, 0), (-s, 0, 0), (0, 0, 1))
        solid(
            m,
            "Beam mic",
            10,
            circle(0.285, 56),
            -0.044,
            0.145,
            0.032,
            circle(0.223, 56),
        )
        solid(m, "Mic interior", 13, circle(0.24, 56), -0.026, 0.123, 0.012)
    control(m, s)
    transducer(m, s)
    outlet(m, s)


def outlet(m: Model, s: int) -> None:
    # The inward-facing diaphragm vents through a separate grille on the underside.
    y = 73.2
    near, center, far = stem_shape(np.array([y - 1, y, y + 1]))
    x, z, _, h = center
    dx, dz, _, dh = 0.5 * (far - near)
    gradient = dz - dh
    m.axes(
        (s * (x - 0.247), y, z - h),
        (s * dx, 1, gradient),
        (0, -gradient, 1),
        (s, -dx, 0),
    )
    face = smooth_ring(8.8, 1.41, 0.705, 72)
    border = smooth_ring(9.05, 1.68, 0.84, 72)
    solid(m, "Underarm acoustic gasket", 7, border, -0.112, 0.29, 0.071)
    solid(
        m,
        "Outlet bezel",
        6,
        face,
        -0.163,
        0.22,
        0.031,
        smooth_ring(8.415, 1.068, 0.534, 72),
    )
    ports = [smooth_ring(8.53, 1.14, 0.57, 72)]
    for j in range(18):
        for sign in (-1, 1):
            ports.append(circle(0.139, 24) + ((j - 8.5) * 0.439, sign * 0.202))
    m.face("Downward grille", 2, ports, -0.142)


def control(m: Model, s: int) -> None:
    x, z, _w, h = stem_shape(39.0)
    m.axes(
        (s * x, 39.0, z + h), (0.04 * s, 1, -0.035), (0, -0.035, -1), (1, -0.04 * s, 0)
    )
    solid(m, "Control seat", 7, smooth_ring(14.45, 3.56, 1.78, 72), -0.16, 0.57, 0.07)
    solid(
        m, "Camera control", 2, smooth_ring(13.95, 3.05, 1.52, 72), -0.464, 0.495, 0.221
    )
    solid(m, "Cap", 6, smooth_ring(13.36, 2.46, 1.23, 72), -0.488, 0.08, 0.031)


def hinge(m: Model, s: int) -> None:
    x, y, z = HINGE
    m.axes((s * x, y, z), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    solid(m, "End block", 20, smooth_ring(6.29, 11.23, 1.84, 72), -4.42, 3.72, 0.68)
    solid(m, "Seal", 7, smooth_ring(5.86, 10.32, 1.48, 72), -0.91, 1.89, 0.42)
    solid(m, "Hinge collar", 2, smooth_ring(6.56, 11.17, 1.75, 72), -0.49, 1.05, 0.21)
    solid(m, "Witness band", 1, smooth_ring(6.6, 11.19, 1.75, 72), -0.26, 0.194, 0.055)
    m.axes((s * x, y, z), (1, 0, 0), (0, 0, -1), (0, 1, 0))
    solid(m, "Pivot", 2, circle(1.51, 92), -5.694, 11.38, 0.077)
    for j in range(5):
        y = -5.493 + j * 2.196
        solid(m, "Knuckle", 2 if j % 2 else 34, circle(1.69, 92), y, 2.123, 0.077)
        solid(m, "Index band", 1, circle(1.688, 92), y + 0.062, 0.045, 0.01)
        groove(m, "Separation", 7, 1.607, 0.046, y - 0.034, 92)
    solid(m, "Pivot cap", 25, circle(1.03, 96), -5.77, 0.16, 0.032, circle(0.372, 6))
    groove(m, "Pivot bezel", 1, 1.142, 0.038, -5.692, 128)
    solid(m, "Hex socket", 7, circle(0.432, 6), -5.69, 0.06, 0.012)


def assemble() -> Model:
    from inboard import circuitry

    m = Model()
    frame(m)
    for s in (1, -1):
        m.prefix = "R  " if s > 0 else "L  "
        m.group = 0
        m.axes((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1))
        pads(m, s)
        objective(m, s)
        hinge(m, s)
        m.group = 1 if s > 0 else 2
        m.axes((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1))
        arm(m, s)
        internals(m, s)
        circuitry(m, s)
    return m


if __name__ == "__main__":
    assemble().write(ROOT / "build")
