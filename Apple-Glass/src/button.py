"""Use continuous semicircles through the crowns of the macro button."""

import numpy as np


def winding(vertices: np.ndarray, faces: np.ndarray) -> tuple:
    triangles = faces.reshape(-1, 3)
    a, b, c = vertices[triangles, :3].transpose(1, 0, 2)
    normals = vertices[triangles[:, 0], 3:]
    flip = np.einsum("ij,ij->i", np.cross(b - a, c - a), normals) < 0
    triangles[flip] = triangles[flip, ::-1]
    return vertices, triangles.ravel()


def crowns(section: np.ndarray) -> np.ndarray:
    """Collapse the five sub-pixel samples at each short end to a single apex."""
    if section.ndim != 2 or section.shape[1] != 6 or len(section) not in (72, 1800):
        raise ValueError(
            "Expected a 72-point control section with positions and normals"
        )
    path = section.reshape(-1, 72, 6)
    left = np.arange(1, 33)
    keep = np.r_[left, left + 36]
    result = path[:, keep].copy()
    for start, stop in [(32, 31), (68, 63)]:
        pair = (start, (start + 4) % 72)
        result[:, stop] = np.mean(path[:, pair], axis=1)
    normals = result[:, :, 3:]
    normals /= np.linalg.norm(normals, axis=2, keepdims=True)
    return result


def crown_parts(parts: list) -> list:
    if [len(item[0]) for item in parts] != [1800, 72, 72]:
        raise ValueError("Expected the beveled wall, front and back of the control")
    boundary = crowns(parts[0][0])
    rows, count, _ = boundary.shape
    index = np.arange(count * (rows - 1)).reshape(-1, count)
    other = np.roll(index, -1, axis=1)
    wall = np.stack(
        [index, other, other + count, index, other + count, index + count], axis=-1
    )
    updated = [winding(boundary.reshape(-1, 6), wall)]
    for loop, (v, _) in zip((0, -1), parts[1:], strict=True):
        cap = boundary[loop].copy()
        cap[:, 3:] = v[0, 3:]
        vertices = np.vstack([cap, np.mean(cap, axis=0)])
        i = np.arange(count)
        triangles = np.column_stack([i, np.roll(i, -1), np.full_like(i, count)])
        updated.append(winding(vertices, triangles))
    return updated
