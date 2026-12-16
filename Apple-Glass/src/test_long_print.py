from pathlib import Path

import pytest

from alternate import replace_audio
from conform import SECTIONS, Conform
from delivery import TARGETS
from long_print import master_path, recode, section, source_start
from longform import END, LOCK, RATE, TAKES
from plates import HANDLES


def test_print_section_numbers_match_used_handles_and_clean_runs(
    tmp_path: Path,
) -> None:
    plan = Conform(tmp_path, False)
    incoming = {n for first, stop in HANDLES for n in range(first, stop)}
    new = {i for take in TAKES for i in range(take.first, take.stop)}
    observed = set()
    printed = []
    copied = 0
    for index in SECTIONS:
        start, count = section(index)
        first = source_start(index)
        for offset in range(count):
            f = start + offset
            printed.append(f)
            source, other, _ = plan.plan(f)
            if first is not None:
                assert source == plan.path(first + offset, "old")
                assert other is None
                copied += 1
                continue
            for path in (source, other):
                if path is None:
                    continue
                frame = int(path.stem[3:])
                if path.parent.name == "plate":
                    observed.add(frame)
                else:
                    assert frame in new
    assert observed == incoming
    assert printed == list(range(END))
    assert copied == 835
    with pytest.raises(ValueError):
        section(15)


def test_preservation_and_playback_paths_are_distinct(tmp_path: Path) -> None:
    t = TARGETS["edit"]
    source = master_path(t, tmp_path)
    assert recode(t) == ["-c:v", "copy", "-tag:v", "ap4x"]
    assert "libx265" in recode(TARGETS["uhd"])
    assert "libx264" in recode(TARGETS["share"])
    assert len({master_path(t, tmp_path) for t in TARGETS.values()}) == len(TARGETS)
    with pytest.raises(ValueError, match="separate"):
        replace_audio(source, source, t, tmp_path / "other.wav", END)


def test_cut_is_musically_integral() -> None:
    assert LOCK / RATE == 9.6
    assert END / RATE == pytest.approx(34.56)
    assert 600 / (60 * RATE / 125) == 25
    assert len({i for take in TAKES for i in range(take.first, take.stop)}) == 757
