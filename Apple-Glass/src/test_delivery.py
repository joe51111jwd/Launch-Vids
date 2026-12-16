from pathlib import Path

import pytest

from delivery import (
    BOUNDARIES,
    FRAMES,
    RATE,
    TARGETS,
    encode_span,
    range_for,
    select,
    transform,
)
from motion import SHOTS


def test_negative_matches_native_bars_and_sections() -> None:
    assert RATE == 50
    assert FRAMES == 1104
    assert all(k % 24 == 0 for k in BOUNDARIES)
    spans = [range_for(k) for k in range(len(SHOTS))]
    assert [f for a, n in spans for f in range(a, a + n)] == list(range(FRAMES))


def test_shots_use_one_based_inclusive_ranges() -> None:
    assert select("1,3-5,4,11") == [0, 2, 3, 4, 10]
    for spec in ("", "0", "-1", "12", "7-6", "1--3"):
        with pytest.raises(ValueError):
            select(spec)
    with pytest.raises(ValueError):
        range_for(-1)


def test_16_bit_rgb_enters_the_conversion_stage() -> None:
    for t in TARGETS.values():
        pipeline = transform(t)
        assert pipeline.startswith("format=gbrp16le,zscale")
        assert "matrix=709" in pipeline and "range=limited" in pipeline
        assert pipeline.endswith(f"format={t.pixel}")
        assert t.height * 16 == t.width * 9


def test_unfinished_take_is_never_delivered(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="AG_0265.png"):
        encode_span(tmp_path / "new.mp4", tmp_path, TARGETS["full"], 265, 2)
    assert not (tmp_path / "new.mp4").exists()
