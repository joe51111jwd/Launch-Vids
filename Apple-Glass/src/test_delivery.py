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


def test_encoder_cannot_read_ahead_across_a_missing_hold(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import delivery

    first = tmp_path / "AG_1583.png"
    last = tmp_path / "AG_1584.png"
    future = tmp_path / "AG_1628.png"
    for path in (first, last, future):
        path.write_bytes(path.name.encode())
    source_view = None

    def inspect(command: list[str]) -> None:
        nonlocal source_view
        source_view = Path(command[command.index("-i") + 1]).parent
        assert sorted(p.name for p in source_view.glob("AG_*.png")) == [
            first.name,
            last.name,
        ]
        assert (source_view / last.name).read_bytes() == last.read_bytes()
        raise RuntimeError("Simulate encoder exit")

    monkeypatch.setattr(delivery, "execute", inspect)
    with pytest.raises(RuntimeError, match="Simulate encoder exit"):
        encode_span(tmp_path / "part.mov", tmp_path, TARGETS["edit"], 1583, 2)
    assert source_view and not source_view.exists()
    assert all(p.is_file() for p in (first, last, future))


@pytest.mark.parametrize("first, count", [(-1, 2), (1, 0), (0, -1)])
def test_encode_span_rejects_invalid_bounds(
    tmp_path: Path, first: int, count: int
) -> None:
    with pytest.raises(ValueError, match="range"):
        encode_span(tmp_path / "none.mov", tmp_path, TARGETS["edit"], first, count)
