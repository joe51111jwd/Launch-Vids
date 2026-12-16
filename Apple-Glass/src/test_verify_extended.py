from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from long_print import SECTIONS, section, source_start
from longform import END, RATE
from verify_extended import check_clean, continuity, pcm, validate_clock


def test_detects_single_missing_or_misplaced_timestamp() -> None:
    rows = [{"pts_time": str(i / RATE), "duration_time": "0.02"} for i in range(END)]
    validate_clock(rows)
    with pytest.raises(ValueError, match="pictures"):
        validate_clock(rows[:-1])
    rows[599]["duration_time"] = "0.04"
    with pytest.raises(ValueError, match="599"):
        validate_clock(rows)
    rows[599]["duration_time"] = "0.02"
    rows[600]["pts_time"] = rows[599]["pts_time"]
    with pytest.raises(ValueError, match="600"):
        validate_clock(rows)


def test_reused_packets_must_remain_bit_identical() -> None:
    source = [{"data_hash": str(x)} for x in range(1104)]
    output = [{} for _ in range(END)]
    for s in SECTIONS:
        first = source_start(s)
        if first is not None:
            f, n = section(s)
            output[f : f + n] = source[first : first + n]
    assert check_clean(source, output) == 644
    output[480] = {"data_hash": "wrong value"}
    with pytest.raises(ValueError, match="480"):
        check_clean(source, output)


def test_motion_report_flags_transient_and_distinguishes_end_hold() -> None:
    rows = [{"change": 1.0} for _ in range(END)]
    rows[791]["change"] = 18.0
    for i in (1450, 1451, *range(1632, END)):
        rows[i]["change"] = 0.0
    result = continuity(rows)
    assert result["isolated_changes_for_review"] == [791]
    assert result["repeated_picture_runs_for_review"] == [1451]
    assert result["max_title_change"] == 0
    with pytest.raises(ValueError, match="Incomplete"):
        continuity(rows[1:])


def test_wrong_duration_audio_is_rejected(tmp_path: Path) -> None:
    sound = tmp_path / "short.wav"
    sf.write(sound, np.zeros((1000, 2)), 48000, subtype="PCM_24")
    with pytest.raises(ValueError, match="24-bit"):
        pcm(sound)
