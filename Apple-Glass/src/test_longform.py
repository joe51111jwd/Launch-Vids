import itertools
from pathlib import Path

import numpy as np
import pytest

from chroma import color_camera
from insertion import approach, installation
from longform import (
    BEAT,
    CARRIER,
    CONTROL,
    END,
    HINGE_PT,
    LOCK,
    RATE,
    TAKES,
    TINT_END,
    TINT_FRAME,
    arm_camera,
    descent,
    fan_time,
    letters,
    look,
    negative,
    optic_motion,
    palette,
    release,
    source_frame,
    temple,
)
from motion import evaluate, opal, rotation, sound

ROOT = Path(__file__).resolve().parents[1]
HULL = np.load(ROOT / "build/stand.npy")


def test_every_frame_has_a_source_and_handles() -> None:
    assert (END, RATE, BEAT) == (1728, 50, 24)
    assert source_frame(LOCK) == 185
    assert source_frame(1632) == 1008
    for f in range(END):
        original = source_frame(f)
        footage = [take for take in TAKES if take.contains(negative(f))]
        assert len(footage) + int(original is not None) == 1
        if original is not None:
            assert 0 <= original < 1104
    assert source_frame(791) is None and source_frame(792) is None
    assert source_frame(935) is None and source_frame(936) == 408
    for edge in (-1, END):
        with pytest.raises(ValueError):
            source_frame(edge)


def test_descent_opens_and_clears_the_frame_without_clipping_the_hold() -> None:
    for f in [65, 213, *range(95, 187, 4)]:
        cam, body = descent(f, HULL)
        points = cam.project(body.apply(HULL)) * [1, 16 / 9]
        if f == 65:
            assert points[:, 1].min() > 0.52
        elif f == 213:
            assert points[:, 1].max() < -0.52
        else:
            assert np.max(np.abs(points)) < 0.46


def test_crystal_travels_into_unbroken_original_stack() -> None:
    for i in [397, 398, 399, 400]:
        cam, actors = optic_motion(i)
        reference = (i - 295) / 2
        matched, old = installation(reference)
        assert np.allclose(cam.position, matched.position)
        assert cam.width == pytest.approx(approach(reference).width)
        for k, p in actors.items():
            assert np.allclose(p.shift, old[k].shift)
            assert np.allclose(p.rotate, old[k].rotate)


def test_track_orders_outside_control_and_inside_without_any_cut() -> None:
    first, last = opal(140.5), sound(168)
    assert np.allclose(temple(576).position, first.position)
    assert np.allclose(temple(720).position, last.position)
    assert np.allclose(temple(643).aim, CONTROL)
    assert (
        temple(576).position[0]
        > 100
        > temple(643).position[0]
        > 60
        > temple(720).position[0]
    )
    assert sum(take.contains(600) for take in TAKES) == 1
    for f in range(576, 720):
        assert source_frame(f) is None
        cam = temple(f)
        assert cam.width > 23
        assert cam.distance >= 90
        assert abs(cam.az - temple(f + 1).az) < 4


def test_tracking_is_one_exposure_per_frame_with_no_picture_mix() -> None:
    for f in range(576, 936):
        assert source_frame(f) is None and TAKES[2].contains(f)
    assert not TAKES[2].contains(936)


def test_release_keeps_driver_registered_over_the_entire_fold() -> None:
    from longform import driver

    points = np.array([[66.5, 73, 12.37], [66.1, 80.96, 14.55], [66.1, 80.96, 9.96]])
    for f in [750, 756, 768, 778, 785, 789, 932, 935, 936]:
        cam, body, angle = release(f, HULL)
        arm = (points - HINGE_PT) @ rotation((0, 0, angle)).T + HINGE_PT
        actual = cam.project(body.apply(arm))
        if f <= 789:
            macro = driver(f)
            expected = macro.project(points)
            assert np.allclose(arm_camera(macro, angle).project(arm), expected)
        else:
            last, actors = evaluate(5, (f - 528) / 2, HULL)
            expected = last.project(actors[0].apply(arm))
        assert np.max(np.abs(actual - expected)) < 1e-7


def test_driver_can_be_followed_across_the_detail_pass() -> None:
    from longform import driver

    samples = [driver(f) for f in range(704, 790)]
    assert (
        max(abs(b.aim[1] - a.aim[1]) / a.width for a, b in itertools.pairwise(samples))
        < 0.035
    )
    assert max(c.pupil for c in samples) < 0.39
    assert all(release(f, HULL)[0].pupil < 0.27 for f in range(608, 904))


def test_color_pause_advances_smoothly_and_rejoins_the_fan() -> None:
    t = np.array([fan_time(f) for f in range(TINT_FRAME, TINT_END + 1)])
    assert np.all(np.diff(t) > 0)
    assert np.max(np.abs(np.diff(t, 2))) < 0.05
    for f, u in [(TINT_FRAME, 372), (TINT_END, 390)]:
        a, _ = palette(f)
        b = color_camera(u)
        assert a.width == pytest.approx(b.width)
        assert np.allclose(a.position, b.position)


def test_sapphire_stays_inside_safe_area_through_the_roll() -> None:
    from longform import optic_clock

    points = np.linspace(0, 2 * np.pi, 129)
    rim = np.stack(
        [9.9 * np.cos(points), np.zeros_like(points), 9.9 * np.sin(points)], axis=1
    )
    times = [optic_clock(f) for f in range(252, 401)]
    assert np.min(np.diff(times)) > 0
    for f in range(273, 400):
        cam, parts = optic_motion(f)
        edge = cam.project(parts[10].apply(rim)) * [1, 16 / 9]
        assert np.max(abs(edge)) < 0.431


def test_look_reveals_letters_on_axis_after_the_fan() -> None:
    start, angle = look(1440)
    previous, rigs = evaluate(9, 408, HULL)
    assert angle == 0
    assert np.allclose(
        start.project(CARRIER.apply(HULL)), previous.project(rigs[0].apply(HULL))
    )
    for f in range(1440, 1585):
        cam, angle = look(f)
        assert cam.roll == pytest.approx(90, abs=1e-7) and cam.az == cam.el == 0
        assert -0.17 <= angle <= 0
        assert letters(f) >= 82 and letters(f + 1) <= letters(f)
    last, _ = look(1584)
    assert letters(1480) > start.width / 2
    assert 0.36 < (letters(1536) + 38) / last.width < 0.42
    assert (last.width - start.width) > 112
    assert negative(1631) == 1584


def test_only_stationary_hero_and_empty_backgrounds_are_held() -> None:
    for f in range(END):
        if f != negative(f):
            assert f < 65 or 214 <= f < 252 or 1585 <= f < 1632
