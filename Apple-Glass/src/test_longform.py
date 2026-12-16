import json
from pathlib import Path

import numpy as np
import pytest
from shapely.geometry import Polygon, box

from chroma import color_camera
from insertion import approach, installation
from longform import (
    BEAT,
    CHIP,
    END,
    HINGE_PT,
    LOCK,
    MIRROR,
    RATE,
    TAKES,
    TINT_END,
    TINT_FRAME,
    arm_camera,
    clear,
    descent,
    fan_time,
    inlay,
    inscription,
    optic_motion,
    overlap,
    palette,
    registered,
    release,
    source_frame,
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
        footage = [take for take in TAKES if take.contains(f)]
        assert len(footage) + int(original is not None) == 1 + int(0 < overlap(f) < 1)
        if original is not None:
            assert 0 <= original < 1104
    assert source_frame(791) == 407 and source_frame(792) is None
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


def test_chip_registration_and_circuit_exit() -> None:
    for f in range(588, 612):
        outer = opal((f - 295) / 2)
        inner = registered(outer)
        assert np.allclose(outer.project(MIRROR), inner.project(CHIP), atol=1e-8)
    assert np.allclose(inscription(720).position, sound(168).position)


def test_release_keeps_folded_driver_registered_at_both_ends() -> None:
    points = np.array([[66.5, 73, 12.37], [66.1, 80.96, 14.55], [66.1, 80.96, 9.96]])
    for f in [780, 785, 791, 936, 942, 945]:
        cam, body, angle = release(f, HULL)
        arm = (points - HINGE_PT) @ rotation((0, 0, angle)).T + HINGE_PT
        actual = cam.project(body.apply(arm))
        if f < 792:
            macro = sound((f - 384) / 2)
            expected = macro.project(points)
            assert np.allclose(arm_camera(macro, angle).project(arm), expected)
        else:
            last, actors = evaluate(5, (f - 528) / 2, HULL)
            expected = last.project(actors[0].apply(arm))
        assert np.max(np.abs(actual - expected)) < 1e-7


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


def test_all_five_filters_share_projection_during_final_light_transition() -> None:
    for frame in [1440, 1443, 1452, 1457]:
        cam, arcs = clear(frame, HULL)
        previous, rigs = evaluate(9, (frame - 624) / 2, HULL)
        hull = HULL[::30]
        projection = previous.project(rigs[0].apply(hull))
        for arc in arcs:
            projected = cam.project(arc.scale * (hull @ arc.basis.T) + arc.origin)
            assert np.allclose(projected, projection, atol=1e-8)


def test_occlusion_switch_is_fully_inside_both_physical_marks() -> None:
    vertices = np.memmap(ROOT / "build/verts.bin", "<f4", mode="r").reshape(-1, 8)
    parts = json.loads((ROOT / "build/model.json").read_text())["parts"]
    sensor = box(-0.5, -0.5, 0.5, 0.5)
    for f, name in [(599, "R  Polished inlay"), (600, "R  Etched insignia")]:
        _, _, _, start, count, *_ = max(
            (row for row in parts if row[0] == name), key=lambda row: row[4]
        )
        camera = inlay(f, f == 599)
        edge = Polygon(
            camera.project(vertices[start : start + count, :3]) * [1, 16 / 9]
        )
        assert edge.contains(sensor)
        assert overlap(f) == 0
    assert all(overlap(f) == 0 and source_frame(f) is None for f in range(576, 720))
    assert inlay(576, True).width == pytest.approx(opal(140.5).width)
    assert inlay(632, False).width == pytest.approx(inscription(632).width)
