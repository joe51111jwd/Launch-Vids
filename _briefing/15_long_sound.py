"""Long-form music, cue placement and separate 24-bit layback masters."""

import argparse
import json
from pathlib import Path

import numpy as np
import soundfile as sf

from alternate import place
from foley import clack, glass_wind, hiss_rise, knock, magnetic, spool, thud, whiff
from longform import BEAT, END, LOCK
from longform import RATE as FPS
from mix import finish
from music import chord, motor, pulse, voice
from sonics import RATE, ROOT, Bus, add, air, clock, db, gate, note, phase, s

DURATION = END / FPS
COUNT = round(DURATION * RATE)
BEAT_SEC = BEAT / FPS
BEAT_UNITS = BEAT / 2
PUBLIC = ROOT / "extended/mix"
PRIVATE = ROOT / "edit/local/long"


def sync_edits() -> np.ndarray:
    """Carry dry cues from the original rig only where the motion is unchanged."""
    source = ROOT / "mix/foley_float.wav"
    if not source.exists():
        from foley import compose

        original = compose()
    else:
        original, sr = sf.read(source)
        if sr != RATE:
            raise ValueError("Expected the original 96 kHz sound design")
    out = np.zeros((COUNT, 2))
    for start, stop, offset, gain in [
        (110, 242, 295, 0.0),
        (253, 313, 295, -7.0),
        (412, 498, 528, -1.7),
        (533, 746, 528, -2.0),
        (770, 834, 624, -1.9),
    ]:
        u = RATE // FPS
        event = original[u * start : u * stop]
        fade = gate(clock(len(event) / RATE), 0.094, 0.153)
        add(out, event * db(gain) * fade[:, None], (start + offset) * u)
    return out


def new_mechanism(bus: Bus) -> None:
    glass_wind(bus, -4, 1.21, -22.8, 838.5)
    whiff(bus, 39.8, 0.382, 0.714, -14.3, 0.68, -0.34)
    knock(bus, 48, "shell", -13.9, -0.04, 0.72, 0.42)
    thud(bus, 48, -15.7, 54.0, 0.46)
    glass_wind(bus, 56, 1.614, -21.6, 554.5)
    whiff(bus, 101, 0.53, 0.34, -14.3, 0.79, 0.51)
    knock(bus, 109.2, "pin", -20.4, 0.17, 1.26)
    whiff(bus, 131.5, 0.44, 0.36, -16.3, 1.64, -0.51)
    knock(bus, 136, "optic", -19.7, -0.153, 1.325, 0.61)
    glass_wind(bus, 132, 1.62, -22.0, 935)
    hiss_rise(bus, 144, 163, -19.4)
    whiff(bus, 164.5, 0.429, 0.362, -16.2, 1.92, -0.75, 0.16)
    for i in range(10):
        f = 173.4 + i * 1.88
        knock(
            bus,
            f,
            "metal" if i % 2 else "optic",
            -17.5 - 0.19 * i,
            0.71 - 0.129 * i,
            1.25 - 0.044 * i,
            0.46,
        )
    spool(bus, 181, 192.1, 13, -22.6, True, -0.84)
    clack(bus, 192, -14.6, 0.038, 1.22)
    magnetic(bus, 191, 0.64, -20.4, 0.22)


def interior(bus: Bus) -> None:
    glass_wind(bus, 290, 1.45, -21.4, 878)
    magnetic(bus, 296.7, 0.487, -18.7, -0.68)
    knock(bus, 300, "pin", -15.1, 0.058, 1.262, 0.35)
    knock(bus, 300.18, "optic", -20.5, 0.21, 1.023, 0.72)
    spool(bus, 323, 343, 8, -23.2, False, 0.81)
    whiff(bus, 342, 0.55, 0.72, -19.3, 1.19, -0.66)
    glass_wind(bus, 350, 1.10, -20.8, 482.0)
    whiff(bus, 367.2, 0.61, 0.51, -19.4, 0.91, -0.89)
    knock(bus, 384, "metal", -16.4, -0.13, 0.92, 0.67)
    for i, shift in enumerate([0, 7, 12]):
        thud(bus, 384 + shift, -11.2 - 1.73 * i, 73.41 * (1 + i / 6), 0.394)
    glass_wind(bus, 391, 1.47, -22.3, 364.2)
    whiff(bus, 430, 0.85, 0.74, -15.87, 0.67, 0.72)
    magnetic(bus, 442, 0.93, -19.4, 0.74)
    knock(bus, 465.5, "metal", -18.9, 0.42, 0.79, 0.516)
    hiss_rise(bus, 462.91, 476, -22.8)
    whiff(bus, 644, 0.41, 0.61, -17.9, 1.31, -0.51)
    glass_wind(bus, 643, 1.82, -22.8, 687.8)
    for i in range(5):
        knock(
            bus, 654 + i * 2.98, "optic", -24.7, 0.32 * (i - 2), 0.79 + i * 0.135, 0.74
        )
    whiff(bus, 755.5, 0.34, 0.34, -16.5, 1.23, -0.57)
    magnetic(bus, 762, 0.52, -19.0, 0.36)
    thud(bus, 768, -10.8, 55.0, 0.7)
    clack(bus, 768, -16.2, 0, 0.92)
    knock(bus, 768.20, "optic", -19.7, 0.41, 0.94, 0.73)
    glass_wind(bus, 771, 1.40, -24.3, 659.3)
    knock(bus, 816, "pin", -16.2, 0.04, 0.925, 0.5)
    thud(bus, 816, -17.5, 73.42, 0.59)


def foley() -> np.ndarray:
    bus = Bus(92377, COUNT)
    new_mechanism(bus)
    interior(bus)
    return bus.mix() + sync_edits()


def music_envelope(bed: np.ndarray) -> np.ndarray:
    t = clock(DURATION)
    gain = np.ones_like(t)
    for frame, depth, lead, release in [
        (96, 3.1, 0.094, 0.24),
        (204, 2.8, 0.14, 0.095),
        (334, 2.0, 0.11, 0.16),
        (384, 3.2, 0.095, 0.15),
        (455, 3.6, 0.11, 0.15),
        (LOCK, 6.2, 0.105, 0.233),
        (600, 3.3, 0.106, 0.31),
        (768, 3.3, 0.132, 0.218),
        (984, 3.7, 0.091, 0.17),
        (1104, 3.4, 0.17, 0.28),
        (1200, 2.6, 0.08, 0.14),
        (1296, 1.5, 0.21, 0.37),
        (1440, 4.7, 0.14, 0.26),
        (1536, 4.0, 0.138, 0.34),
        (1632, 2.9, 0.13, 0.2),
    ]:
        center = frame / FPS
        env = s(t, center - lead, center - 0.01) * s(
            t, center + release, center + 0.033
        )
        gain *= 10 ** (-depth * env / 20)
    return bed * gain[:, None]


def local_recording(path: Path) -> np.ndarray:
    score = np.zeros((COUNT, 2))
    for source, first, last, fade, gain in [
        (528, 0, 4, 0.0, 4.38),
        (160, 4, 20, 0.205, -1.94),
        (192, 20, 36, 0.358, -2.49),
        (278, 36, 60, 0.221, -3.24),
        (568, 60, 72, 0.219, 4.09),
    ]:
        place(score, path, source, first * BEAT_SEC, last * BEAT_SEC, fade, gain)
    t = clock(DURATION)
    breath = s(t, 35.9 * BEAT_SEC, 36.13 * BEAT_SEC) * s(
        t, 45.75 * BEAT_SEC, 45.09 * BEAT_SEC
    )
    return music_envelope(score * (1 + breath * 0.732)[:, None])


def rhythm(bus: Bus) -> None:
    for i in range(4, 66):
        if i in (10, 11, 18, 19, 33, 34, 35, 42, 43, 44, 45, 58, 59, 61, 63):
            continue
        beat = i * BEAT_UNITS
        if i % 4 in (0, 2):
            pulse(bus, beat, -11.86 if i % 4 == 0 else -14.58, 0.964)
        if i % 4 == 1:
            pulse(bus, beat + 6, -16.7, 1.094)
        if i % 2:
            t = clock(0.203)
            block = np.sin(phase(272 + 119 * np.exp(-85 * t))) * np.exp(-t * 48)
            skin = air(bus.rng, t, 1430, 11300, 3) * np.exp(-t * 29)
            bus.put(
                beat,
                (block * 0.469 + skin * 0.81) * gate(t, 0.0008, 0.052),
                -18.13,
                0.09,
                0.293,
                0.32,
            )
        for j in (0.49, 0.779):
            if j > 0.6 and i % 3:
                continue
            t = clock(0.09)
            hat = (
                air(bus.rng, t, 6840, 15260, 3)
                * gate(t, 0.00079, 0.019)
                * np.exp(-t * 69)
            )
            bus.put(
                beat + BEAT_UNITS * j,
                hat,
                -25.9 if j < 0.6 else -31.4,
                0.35 * np.sin(i),
                0.27,
                0.16,
            )


def resolve(bus: Bus) -> None:
    for at, key, gain, pan in [
        (67.975, 57, -17.9, -0.135),
        (68.0, 69, -15.4, 0.224),
        (68.5, 76, -21.4, -0.07),
    ]:
        t = clock(1.57)
        p = phase(note(key) * (1 + 0.00173 * np.exp(-24 * t)))
        tone = np.sin(p + 0.375 * np.sin(2 * p) * np.exp(-9 * t)) + 0.236 * np.sin(
            2.002 * p
        ) * np.exp(-5 * t)
        x = tone * np.exp(-3.7 * t) * gate(t, 0.022, 0.334)
        bus.put(at * BEAT_UNITS, x, gain, pan, 0.22, 0.72)


def original_score() -> np.ndarray:
    # One four-note figure heard first on felt, then in a higher glass register.
    voices = (
        (38, 45, 54, 57, 61, 64, 69),
        (33, 45, 52, 59, 61, 64, 71),
        (42, 49, 57, 61, 64, 68, 76),
        (40, 47, 54, 59, 64, 68, 73),
        (35, 47, 54, 57, 61, 66, 73),
        (37, 44, 52, 56, 59, 64, 71),
    )
    onset = [0, 4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44, 46, 50, 54, 58, 60, 64, 68]
    index = [0, 1, 3, 2, 5, 0, 1, 3, 4, 2, 3, 5, 0, 1, 2, 3, 0, 3, 1]
    bus = Bus(13779, COUNT)
    for j, (k, num) in enumerate(zip(onset, index)):
        keys = voices[num]
        duration = ((onset + [72])[j + 1] - k) * BEAT_SEC
        lift = j in (0, 4, 11, 15, 18)
        chord(
            bus,
            k * 12 - 2.6,
            duration + 0.56,
            keys,
            0.68 if lift else 0.212,
            -18.6 if lift else -16.3,
        )
        if k < 68 and k > 0:
            motor(
                bus,
                12 * k,
                keys[0] - 12 * (keys[0] > 37),
                duration * 0.684,
                -14.43,
                0.77,
            )
        if k not in (0, 16, 36, 44, 58, 68):
            for idx, (d, g) in enumerate(
                zip((0, 0.751, 1.25, 2.51), (-14.66, -19.4, -18.11, -17.3))
            ):
                key = keys[(5, 3, 4, 6)[idx]] + 12
                voice(bus, (k + d) * 12, key, g, 0.817, 0.39 * np.sin(idx * 2.512 + j))
    rhythm(bus)
    resolve(bus)
    return music_envelope(bus.mix())


def master(bed: np.ndarray, effects: np.ndarray, folder: Path, gain: float) -> dict:
    mix, score, fx, readings = finish(bed, effects * db(gain), samples=COUNT)
    folder.mkdir(parents=True, exist_ok=True)
    for name, track in [("Full Mix", mix), ("Music", score), ("Sound Design", fx)]:
        sf.write(folder / f"{name}.wav", track, RATE // 2, subtype="PCM_24")
    (folder / "levels.json").write_text(json.dumps(readings, indent=2) + "\n")
    print(folder.name, readings, flush=True)
    return readings


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source", type=Path)
    args = cli.parse_args()
    effects = foley()
    if args.source:
        master(local_recording(args.source), effects, PRIVATE, 0.9)
    else:
        master(original_score(), effects, PUBLIC, -0.16)


if __name__ == "__main__":
    main()
