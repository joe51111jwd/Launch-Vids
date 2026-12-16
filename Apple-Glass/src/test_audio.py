import json
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from insertion import CONTACT
from mix import finish, load_stem
from motion import CUTS, FPS
from sonics import COUNT, RATE, ROOT, add, position, unit


def test_both_delivered_stems_sum_to_the_master() -> None:
    folder = ROOT / "mix"
    tracks = []
    for name in ("Full Mix", "Music", "Sound Design"):
        path = folder / f"{name}.wav"
        info = sf.info(path)
        assert (info.samplerate, info.channels, info.subtype) == (48000, 2, "PCM_24")
        assert info.frames == COUNT // 2
        tracks.append(sf.read(path)[0])
    mix, score, effects = tracks
    assert np.max(np.abs(mix - score - effects)) <= 1.0 / (1 << 23) + 1e-12
    assert 0.5 < np.max(np.abs(mix)) < 0.94
    assert np.max(np.abs(mix[-30:])) < 1.0e-4
    readings = json.loads((folder / "levels.json").read_text())
    assert -14.3 <= readings["LUFS"] <= -13.7
    assert readings["dBTP"] <= -1.0
    for f in [CONTACT, 168, 228, 288, 336, 408]:
        sample = int(f * 48000 / FPS)
        assert np.max(np.abs(effects[sample - 240 : sample + 720])) > 0.09


def test_beats_are_sample_exact_at_both_rates() -> None:
    assert 2 * CONTACT == round(8 * 50 * 60 / 130)
    assert RATE == 96000
    assert COUNT == 2 * 48000 * CUTS[-1] // FPS
    assert CUTS[-1] == 46 * 12
    assert all(f % 12 == 0 for f in (*CUTS, 228, 372))
    for rate in (RATE, RATE // 2):
        assert 12 * rate // FPS == 60 * rate // 125


def test_audio_edges_and_channel_law() -> None:
    data = np.zeros((4, 2))
    notes = np.arange(8).reshape(4, 2)
    add(data, notes, -2)
    add(data, notes, 2)
    add(data, notes, 4)
    assert np.allclose(data, np.roll(notes, 2, axis=0))
    assert np.allclose(position(np.ones(2), -4), [[1, 0], [1, 0]])
    assert np.array_equal(unit(np.array([])), np.array([]))
    assert np.isfinite(unit(np.zeros(5))).all()


def test_invalid_rates_and_stem_shapes_fail_early(tmp_path: Path) -> None:
    path = tmp_path / "source.wav"
    sf.write(path, np.zeros((64, 2)), 44100)
    with pytest.raises(ValueError, match="96000 Hz"):
        load_stem(path)
    with pytest.raises(ValueError, match="two channels"):
        finish(np.zeros(32), np.zeros(32))
