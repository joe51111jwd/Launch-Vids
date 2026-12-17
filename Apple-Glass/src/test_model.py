from pathlib import Path

import numpy as np
from shapely.geometry import Polygon

from model import (
    PORT_X,
    PORT_Z,
    assemble,
    circle,
    lens_path,
    outline,
    perimeter,
    smooth_ring,
)


def test_perimeter_closed_spacing() -> None:
    points = perimeter(outline(), 600)
    gaps = np.linalg.norm(points - np.roll(points, 1, axis=0), axis=1)
    assert gaps.min() > gaps.max() * 0.92


def test_smooth_ring_distinct_normals() -> None:
    p = smooth_ring(3, 6, 1, 64)
    assert np.isclose(np.ptp(p[:, 0]), 3)
    assert np.isclose(np.ptp(p[:, 1]), 6)


def test_product_dimensions_and_normals(tmp_path: Path) -> None:
    m = assemble()
    m.write(tmp_path)
    vs = np.fromfile(tmp_path / "verts.bin", dtype=np.float32).reshape(-1, 8)
    ix = np.fromfile(tmp_path / "indices.bin", dtype=np.uint32)
    assert np.isfinite(vs).all()
    assert (ix < len(vs)).all()
    assert np.allclose(np.linalg.norm(vs[:, 3:6], axis=1), 1, atol=1e-4)
    span = np.ptp(vs[:, :3], axis=0)
    assert 142 < span[0] < 150
    assert 138 < span[1] < 165
    assert 42 < span[2] < 58
    assert len(m.parts) >= 65


def test_circular_camera_and_hardware() -> None:
    m = assemble()
    names = [s[0] for s in m.parts]
    assert sum(x.endswith("Flush black port") for x in names) == 1
    assert sum("Protective sapphire • perimeter" in x for x in names) == 1
    assert sum(x.endswith("Optical bench") for x in names) == 4
    assert sum("Perforated steel" in x for x in names) == 2
    outlets = [
        v for part, v in zip(m.parts, m.vs) if part[0].endswith("Downward grille")
    ]
    assert len(outlets) == 2
    assert all(v[:, 5].max() < -0.99 for v in outlets)
    assert sum("Asphere • perimeter" in x for x in names) == 4
    assert sum(x.endswith("Status window") for x in names) == 1

    assert sum(x == "Round aperture" for x in names) == 1
    assert sum(x.endswith("Sensor") for x in names) == 1
    assert sum(x.endswith("Recording annulus") for x in names) == 1


def test_brow_and_wires_leave_space_for_rolled_corners() -> None:
    outer = Polygon(perimeter(outline(), 1280))
    lens = Polygon(lens_path())
    port = Polygon(circle(2.843, 184) + (PORT_X, PORT_Z))
    assert 1.98 < outer.exterior.distance(lens) < 2.2
    assert outer.buffer(-0.92).contains(lens.buffer(0.68))
    assert outer.buffer(-0.92).contains(port.buffer(0.21))
    assert port.distance(lens) > 3.5


def test_inboard_detail_is_buried_and_pivots_with_its_own_temple() -> None:
    from inboard import circuitry
    from model import Model, stem_shape

    for side, group in ((1, 1), (-1, 2)):
        board = Model()
        board.group = group
        circuitry(board, side)
        names = [part[0] for part in board.parts]
        assert names.count("Copper bridge") == 6
        assert names.count("RF shield") == 2
        assert names.count("Power gate") == 3
        assert names.count("Etched insignia") == 2
        points = np.vstack(board.vs)
        assert np.all(points[:, 7] == group)
        x, z, half, height = stem_shape(points[:, 1]).T
        distance = np.abs(points[:, 0]) - x + half
        assert distance.min() > 0.14
        assert distance.max() < 2.7
        assert np.max(np.abs(points[:, 2] - z) / height) < 0.84
