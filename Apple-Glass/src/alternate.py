"""Conform the director's local music print to picture without touching video samples."""

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

from delivery import FRAMES, TARGETS, Target, audit, execute, tag_video
from insertion import CONTACT
from mix import finish, load_stem
from motion import FPS
from sonics import COUNT, LENGTH, RATE, ROOT, clock, db, s

SOURCE_BEAT = 60 / 130
BEAT = 60 / 125
ONSET = 0.090
CONTACT_TIME = CONTACT / FPS
PRINT = ROOT / "edit/local"


def region(path: Path, source_beat: int, duration: float, lead: float) -> np.ndarray:
    start = ONSET + source_beat * SOURCE_BEAT - lead * 25 / 26
    length = (duration + lead) * 25 / 26
    if start < 0 or length <= 0:
        raise ValueError("The music window must be inside the supplied recording")
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-ss",
            f"{start:.9f}",
            "-i",
            str(path),
            "-t",
            f"{length + 0.05:.9f}",
            "-map",
            "0:a:0",
            "-ac",
            "2",
            "-ar",
            str(RATE),
            "-f",
            "f32le",
            "pipe:1",
        ]
    )
    source = np.frombuffer(raw, "<f4").astype(float).reshape((-1, 2))
    count = round((duration + lead) * RATE)
    wave = signal.resample_poly(source, 26, 25, axis=0, window=("kaiser", 11.6))
    if len(wave) < count:
        raise ValueError(f"Missing source audio at beat {source_beat}")
    return wave[:count]


def place(
    bus: np.ndarray,
    path: Path,
    source: int,
    start: float,
    end: float,
    lead: float,
    gain: float,
) -> None:
    first = round((start - lead) * RATE)
    last = round(end * RATE)
    if not 0 <= first < last <= len(bus):
        raise ValueError("The music window exceeds the print")
    wave = region(path, source, end - start, lead) * db(gain)
    if lead:
        angle = np.pi / 2 * s(clock(end - start + lead), 0, lead - 0.009)
        bus[first:last] *= np.cos(angle[:, None])
        wave *= np.sin(angle[:, None])
    bus[first:last] += wave


def assemble(path: Path) -> np.ndarray:
    bed = np.zeros((COUNT, 2))
    place(bed, path, 56, 0, 8 * BEAT, 0, -1.2)
    place(bed, path, 192, 8 * BEAT, 24 * BEAT, 0.32, -2.6)
    place(bed, path, 288, 24 * BEAT, 38 * BEAT, 0.71, -3.05)
    place(bed, path, 570, 38 * BEAT, LENGTH, 0.235, 5.65)
    t = clock(LENGTH)
    for center, depth, rise, fall in [
        (CONTACT_TIME, 6.4, 0.122, 0.223),
        (6.72, 2.4, 0.09, 0.22),
        (8.16, 3.3, 0.093, 0.18),
        (9.12, 3.5, 0.055, 0.18),
        (11.52, 3.8, 0.09, 0.45),
        (13.44, 2.4, 0.12, 0.19),
        (16.32, 4.25, 0.145, 0.305),
        (20.16, 2.0, 0.09, 0.24),
    ]:
        env = s(t, center - rise, center - 0.009) * s(t, center + fall, center + 0.039)
        bed *= (10 ** (-depth / 20 * env))[:, None]
    return bed


def mix_track(path: Path) -> Path:
    if not path.is_file():
        raise FileNotFoundError(path)
    PRINT.mkdir(exist_ok=True, parents=True)
    fx = load_stem(ROOT / "mix/foley_float.wav")
    output, music, effects, readings = finish(assemble(path), fx * db(1.55))
    for name, data in (("Glue", output), ("Music", music), ("Effects", effects)):
        sf.write(PRINT / f"{name}.wav", data, 48000, subtype="PCM_24")
    (PRINT / "levels.json").write_text(json.dumps(readings, indent=2))
    print(readings)
    return PRINT / "Glue.wav"


def layback(t: Target, directory: Path, audio: Path) -> Path:
    source = ROOT / "masters" / f"Apple-Glass-{t.name}.{t.ext}"
    target = directory / f"Apple-Glass-Glue-{t.name}.{t.ext}"
    return replace_audio(source, target, t, audio, FRAMES)


def replace_audio(
    source: Path, target: Path, t: Target, audio: Path, frames: int
) -> Path:
    if source.resolve() == target.resolve():
        raise ValueError("Choose a separate output for the listening version")
    audit(source, t, frames)
    target.parent.mkdir(exist_ok=True, parents=True)
    tmp = target.with_stem(f"{target.stem}.partial")
    codec = ["-c:a", "pcm_s24le"] if t.ext == "mov" else ["-c:a", "aac", "-b:a", "320k"]
    execute(
        [
            "-i",
            str(source),
            "-i",
            str(audio),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-tag:v",
            t.codec_tag,
            *codec,
            *tag_video(),
            "-map_metadata",
            "-1",
            "-metadata",
            "title=Apple Glass • Glue",
            "-movflags",
            "+faststart+write_colr",
            str(tmp),
        ]
    )
    audit(tmp, t, frames)
    tmp.replace(target)
    print(target.name, target.stat().st_size)
    return target


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--source", type=Path, help="Original local MP3. Omit for existing mix."
    )
    cli.add_argument("--formats", nargs="+", choices=list(TARGETS), default=["share"])
    cli.add_argument("--out", type=Path, default=PRINT)
    args = cli.parse_args()
    audio = mix_track(args.source) if args.source else PRINT / "Glue.wav"
    for key in args.formats:
        layback(TARGETS[key], args.out, audio)


if __name__ == "__main__":
    main()
