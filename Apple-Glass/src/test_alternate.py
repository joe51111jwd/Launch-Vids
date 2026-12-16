from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from alternate import BEAT, CONTACT_TIME, ONSET, SOURCE_BEAT, place, region
from delivery import BOUNDARIES
from sonics import RATE


def test_conform_keeps_downbeats_registered(tmp_path: Path) -> None:
    path = tmp_path / "grid.wav"
    a = np.zeros((3 * RATE, 2))
    for k in range(5):
        a[round((ONSET + k * SOURCE_BEAT) * RATE)] = (0.85, 0.5)
    sf.write(path, a, RATE, subtype="FLOAT")
    out = region(path, 1, BEAT * 3, 0.2)
    assert out.shape == (round((BEAT * 3 + 0.2) * RATE), 2)
    for i in range(3):
        expected = round((0.2 + BEAT * i) * RATE)
        offset = np.argmax(out[expected - 12 : expected + 12, 0]) - 12
        assert abs(offset) < 3
    assert all(abs(x / (50 * BEAT) - round(x / (50 * BEAT))) < 1e-8 for x in BOUNDARIES)
    assert CONTACT_TIME == 3.70


def test_short_recording_and_bad_placement_are_rejected(tmp_path: Path) -> None:
    path = tmp_path / "silence.wav"
    sf.write(path, np.zeros((RATE // 2, 2)), RATE)
    with pytest.raises(ValueError, match="Missing source audio"):
        region(path, 0, 1, 0)
    with pytest.raises(ValueError, match="inside"):
        region(path, 0, 0.2, 0.2)
    with pytest.raises(ValueError, match="exceeds"):
        place(np.zeros((RATE, 2)), path, 1, 0.9, 1.4, 0.1, 0)
