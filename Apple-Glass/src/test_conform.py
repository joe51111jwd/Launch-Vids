from pathlib import Path

import cv2
import numpy as np
import pytest

from conform import BOUNDS, SECTIONS, Conform
from longform import END, TAKES
from plates import PROOF_W, RANGES, inverse, unpack
from supers import LINES, iridescence, line_at, title


def test_sources_exist_on_exactly_the_required_render_ranges(tmp_path: Path) -> None:
    conform = Conform(tmp_path, False)
    used = set()
    for f in range(END):
        a, b, weight = conform.plan(f)
        used.update(p for p in (a, b) if p is not None)
        assert 0 <= weight <= 1
    expected = {
        conform.path(f, "new") for take in TAKES for f in range(take.first, take.stop)
    }
    expected |= {
        conform.path(f, "old") for start, stop in RANGES for f in range(start, stop)
    }
    assert used == expected
    assert BOUNDS[0] == 0 and BOUNDS[-1] == END
    assert sum(len(range(BOUNDS[i - 1], BOUNDS[i])) for i in SECTIONS) == END


def test_handles_never_jump_to_an_unrelated_frame(tmp_path: Path) -> None:
    job = Conform(tmp_path, True)
    for start, end in [(214, 252)]:
        weights = [job.plan(i)[2] for i in range(start, end)]
        assert weights[0] < 0.015 and weights[-1] > 0.985
        assert min(np.diff(weights)) > 0
        assert max(np.diff(weights)) < 0.18
    with pytest.raises(ValueError):
        job.build([0])


def test_no_generated_titles_hide_the_seating_or_hinge() -> None:
    assert all(line_at(f) is None for f in range(300, 1272))
    for line in LINES:
        assert line.state(line.start)[0] == line.state(line.stop)[0] == 0
        mid = (line.start + line.stop) // 2
        assert line_at(mid) == line
        for dtype in [np.uint8, np.uint16]:
            peak = np.iinfo(dtype).max
            frame = np.full((648, 1152, 3), peak, dtype=dtype)
            title(frame, mid, line)
            assert peak * 0.09 < frame.min() < peak * 0.21
            assert np.all(frame[:15] == peak)
    ramp = iridescence(60, 320, 0.52, True)
    assert ramp.min() > 0 and ramp.max() < 0.9


def test_no_product_frame_is_mixed_with_a_second_angle(tmp_path: Path) -> None:
    job = Conform(tmp_path, False)
    for f in range(1728):
        image, other, weight = job.plan(f)
        if 214 <= f < 252:
            assert image == job.path(213, "new") and other == job.path(252, "new")
        else:
            assert other is None and weight == 0
    assert job.plan(1631)[0] == job.path(1584, "new")
    assert job.plan(1632)[0] == job.path(1008, "old")


def test_conform_never_writes_back_into_the_negative(tmp_path: Path) -> None:
    job = Conform(tmp_path, True)
    dest = job.path(25, "cut")
    dest.parent.mkdir()
    plate = job.path(65, "new")
    plate.parent.mkdir()
    data = np.full((PROOF_W * 9 // 16, PROOF_W, 3), 240, np.uint8)
    assert cv2.imwrite(str(plate), data)
    job.path(68, "new").hardlink_to(plate)
    job.make_frame(68)
    assert plate.samefile(job.path(68, "cut"))
    dest.hardlink_to(plate)
    job.make_frame(25)
    assert not plate.samefile(dest)
    assert cv2.imread(str(dest)).min() < 80
    assert cv2.imread(str(plate)).min() == 240
    with pytest.raises(FileNotFoundError):
        job.make_frame(88)


def test_plate_ingest_is_native_precision_and_limited_to_present_frames(
    tmp_path: Path,
) -> None:
    assert "format=gbrp16le,format=rgb48be" in inverse(6144, False)
    assert "matrixin=709:rangein=limited" in inverse(1152, True)
    with pytest.raises(ValueError):
        unpack(tmp_path, False, 0, 1105)
