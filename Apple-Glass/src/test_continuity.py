from pathlib import Path

import cv2
import numpy as np
import pytest

from chroma import FAN_ORDER, color_camera, variant
from insertion import CONTACT, LIGHT_FRAMES, MOUTH, PORT, approach, dock, orient, slide
from light_match import combine, exposure_mix
from motion import CUTS, evaluate, opal

ROOT = Path(__file__).resolve().parents[1]
MARK = np.array([[-72.5, 26.38, 13.2], [-72.5, 28.21, 15.1], [-72.5, 24.6, 11.62]])


def test_assembly_accelerates_seats_and_recoils_as_one() -> None:
    timeline = np.arange(78, 114, 0.125)
    poses = np.array([slide(f) for f in timeline])
    travel = poses[:, 1] - poses[:, 0]
    assert np.all(travel[timeline < CONTACT] > 0)
    assert np.max(np.abs(travel[timeline >= CONTACT])) == 0
    assert np.argmax(np.diff(poses[:, 0])) == np.searchsorted(timeline, CONTACT) - 1
    assert 4 < poses[timeline >= CONTACT, 1].max() - 52 < 5.5
    assert abs(poses[-1, 1] - 52) < 0.2
    for f in (72, 85, CONTACT, CONTACT + 2, 119):
        scale, offset = dock(f)
        hole = scale * orient() @ PORT + offset
        assert np.allclose(hole, (0, slide(f)[1] + MOUTH, 0))


def test_snap_to_logo_exposures_are_in_registration() -> None:
    points = np.vstack((MARK, PORT, [72.5, 26.38, 13.22], [49, 127, 0]))
    for f in np.arange(CUTS[3], CUTS[3] + LIGHT_FRAMES / 2, 0.5):
        scale, offset = dock(f)
        prior = approach(f).project(points @ orient().T * scale + offset)
        actual = opal(f).project(points)
        assert np.max(np.abs(prior - actual)) < 1e-9


def test_frost_keeps_registration_before_and_after_the_fan() -> None:
    hull = np.load(ROOT / "build/stand.npy")
    assert sorted(FAN_ORDER) == list(range(5)) and FAN_ORDER[2] == 0
    for shot, t in [(6, 288.0), (9, 408.0)]:
        camera, actors = evaluate(shot, t, hull)
        frost = variant(t, 2)
        a = camera.project(actors[0].apply(MARK))
        b = color_camera(t).project(MARK @ frost.basis.T * frost.scale + frost.origin)
        assert np.max(np.abs(a - b)) * 6144 < 0.05
    projected = [color_camera(375).project(variant(375, k).origin)[0] for k in range(5)]
    assert np.min(np.diff(projected)) > 0.13


def test_light_match_retains_precision_and_originals(tmp_path: Path) -> None:
    a = np.zeros((8, 16, 3), np.uint16)
    b = np.full_like(a, 65535)
    assert np.array_equal(exposure_mix(a, b, 0), a)
    assert np.array_equal(exposure_mix(a, b, 1), b)
    half = exposure_mix(a, b, 0.5)
    assert half.dtype == np.uint16 and 48190 < int(half[0, 0, 0]) < 48201
    with pytest.raises(ValueError):
        exposure_mix(a, b.astype(np.uint8), 0.4)
    with pytest.raises(FileNotFoundError):
        combine(tmp_path / "plates", 264, 0.5)
    for name, v in (("plates", b), ("plates-out", a)):
        (tmp_path / name).mkdir()
        assert cv2.imwrite(str(tmp_path / name / "AG_0264.png"), v)
    for _ in range(2):
        combine(tmp_path / "plates", 264, 0.5)
        assert np.array_equal(
            cv2.imread(str(tmp_path / "plates" / "AG_0264.png"), -1), half
        )
        assert np.array_equal(
            cv2.imread(str(tmp_path / "plates-in" / "AG_0264.png"), -1), b
        )
