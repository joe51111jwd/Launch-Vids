from pathlib import Path

import numpy as np
import pytest

from motion import CUTS, SHOTS, evaluate, orbit, rotation, shot_index

ROOT = Path(__file__).resolve().parents[1]


def test_all_samples_have_valid_camera_and_rig() -> None:
    hull = np.load(ROOT / "build/stand.npy")
    for i in range(len(SHOTS)):
        for frame in range(CUTS[i] - 1, CUTS[i + 1] + 1):
            camera, poses = evaluate(i, frame, hull)
            assert camera.width > 1 and camera.distance > camera.width
            assert 1.0 < camera.distance + camera.focus < 2200.0
            assert np.isfinite(camera.position).all()
            assert len(poses) == (23 if i == 0 else 26 if i in (1, 2) else 3)
            assert np.linalg.norm(orbit(camera.az, camera.el)) == pytest.approx(1.0)


def test_shutter_handles_continuous_inside_shots() -> None:
    hull = np.load(ROOT / "build/stand.npy")
    for shot in range(len(SHOTS)):
        for f in range(CUTS[shot], CUTS[shot + 1]):
            a, _ = evaluate(shot, f - 0.001, hull)
            b, _ = evaluate(shot, f + 0.001, hull)
            assert np.linalg.norm(a.position - b.position) < 0.35


def test_airborne_orbit_leaves_the_product_still_and_the_frame_centered() -> None:
    hull = np.load(ROOT / "build/stand.npy")
    initial, pose = evaluate(9, 408, hull)
    for frame in range(408, 504):
        camera, poses = evaluate(9, frame, hull)
        assert poses[0] == pose[0]
        points = poses[0].apply(hull)
        uv = camera.project(points) * [1.0, 16 / 9]
        assert np.max(np.abs(uv)) < 0.461
    assert camera.distance < initial.distance
    assert np.allclose([camera.az, camera.el, camera.roll], [0, 0, 90], atol=1e-5)


def test_opening_is_one_continuous_azimuth_move() -> None:
    hull = np.load(ROOT / "build/stand.npy")
    headings = []
    for t in np.arange(204, 288, 0.5):
        camera, poses = evaluate(shot_index(t), t, hull)
        direction = rotation(poses[0].rotate).T @ orbit(camera.az, camera.el)
        headings.append(np.degrees(np.arctan2(direction[0], -direction[1])))
    assert np.max(np.diff(headings)) <= 1e-8
    assert np.min(np.diff(headings)) > -1.6


def test_edit_points_and_error_paths() -> None:
    assert len(SHOTS) == len(CUTS) - 1
    assert all(shot_index(t) == i for i, t in enumerate(CUTS[:-1]))
    assert shot_index(551) == 10
    for i in (-1, 552):
        with pytest.raises(ValueError):
            shot_index(i)


def test_rotation_preserves_right_handedness() -> None:
    a = rotation((49, 18, -37))
    assert np.allclose(a @ a.T, np.eye(3))
    assert np.isclose(np.linalg.det(a), 1)


def test_flex_sweep_settles_with_contacts_in_the_frame() -> None:
    from motion import sound

    times = np.arange(168, 204, 0.5)
    positions = np.array([sound(f).aim[1] for f in times])
    velocity = np.diff(positions)
    assert velocity.max() > 8 * velocity[:9].mean()
    assert 180 < times[np.argmax(velocity)] < 185
    assert np.max(np.abs(velocity[-12:])) < 0.09
    for f in np.arange(191, 204, 0.5):
        uv = sound(f).project(np.array([[66.1, 80.96, 14.55], [66.1, 80.96, 9.96]]))
        assert np.max(np.abs(uv[:, 0])) < 0.49
