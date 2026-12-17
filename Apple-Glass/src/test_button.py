import json
from pathlib import Path

import numpy as np
import pytest

from button import crown_parts, crowns

ROOT = Path(__file__).resolve().parents[1] / "build"


@pytest.mark.parametrize("piece", ["Cap", "Camera control", "Control seat"])
def test_macro_button_no_thin_faces_or_open_join(piece: str) -> None:
    data = json.loads((ROOT / "model.json").read_text())
    v = np.memmap(ROOT / "verts.bin", "<f4", "r").reshape(-1, 8)
    parts = [
        (v[start : start + count, :6], None)
        for name, _, _, start, count, _, _ in data["parts"]
        if name.split(" · ")[0] == f"R  {piece}"
    ]
    wall, front, back = crown_parts(parts)
    for ply, (vertices, faces) in zip((0, -1), (front, back), strict=True):
        edge = wall[0].reshape(25, 64, 6)[ply, :, :3]
        assert np.array_equal(edge, vertices[:-1, :3])
        assert np.allclose(np.linalg.norm(vertices[:, 3:], axis=1), 1)
        a, b, c = vertices[faces.reshape(-1, 3), :3].transpose(1, 0, 2)
        signed = np.cross(b - a, c - a) @ vertices[0, 3:]
        assert signed.min() > 0.1
        assert len(a) == 64
    assert len(wall[1]) == 24 * 64 * 6
    assert np.max(abs(wall[0][::64, :3] - parts[0][0][1::72, :3])) < 1e-5


def test_button_profile_rejects_partial_geometry() -> None:
    with pytest.raises(ValueError, match="wall"):
        crown_parts([])
    with pytest.raises(ValueError, match="72-point"):
        crowns(np.empty((24, 6)))
