"""Linked stereo mastering, stem export and a measured delivery level."""

import json
import re
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import ndimage, signal

from sonics import COUNT, RATE, ROOT, clock, db, eq, gate, s

OUT = ROOT / "mix"
PEAK = -1.79
TARGET = -14.0


def level(data: np.ndarray) -> dict:
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-hide_banner",
        "-f",
        "f32le",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-i",
        "pipe:0",
        "-af",
        "ebur128=peak=true:framelog=verbose",
        "-f",
        "null",
        "-",
    ]
    r = subprocess.run(
        cmd, input=data.astype("<f4").tobytes(), capture_output=True, check=True
    )
    summary = r.stderr.decode().split("Summary:")[-1]
    return {
        k: float(re.search(rf"{label}:\s+(-?[0-9.]+)", summary)[1])
        for k, label in [("LUFS", "I"), ("dBTP", "Peak"), ("LRA", "LRA")]
    }


def peaking(samples: np.ndarray, hz: float, q: float, gain: float) -> np.ndarray:
    w = 2 * np.pi * hz / RATE
    a = db(gain * 0.5)
    alpha = np.sin(w) / (2 * q)
    b = [1 + alpha * a, -2 * np.cos(w), 1 - alpha * a]
    den = [1 + alpha / a, -2 * np.cos(w), 1 - alpha / a]
    return signal.lfilter(b, den, samples, axis=0)


def tone(x: np.ndarray) -> np.ndarray:
    wide = eq(0.5 * (x[:, 0] - x[:, 1]), 122, 18881, 2)
    center = eq(0.5 * (x[:, 0] + x[:, 1]), 22, 19410, 2)
    return np.column_stack([center + wide, center - wide])


def smooth(x: np.ndarray, sec: float) -> np.ndarray:
    return ndimage.uniform_filter1d(x, round(sec * RATE), axis=0)


def linked_gain(x: np.ndarray) -> np.ndarray:
    comp = peaking(x, 103.0, 0.67, -4.0)
    rms = np.sqrt(np.maximum(1e-13, smooth(np.mean(comp**2, axis=1), 0.046)))
    over = 20.0 * np.log10(rms) + 23.5
    reduction = np.maximum(0, (over + np.sqrt(over**2 + 14.0)) * 0.208)
    curve = smooth(smooth(reduction, 0.031), 0.076)
    return 10 ** (-curve[:, None] / 20.0)


def lower(x: np.ndarray) -> np.ndarray:
    return signal.resample_poly(x, 1, 2, window=("kaiser", 11.6), axis=0)


def limit(x: np.ndarray) -> np.ndarray:
    pk = np.amax(np.abs(x), axis=1)
    ahead = ndimage.maximum_filter1d(
        pk, round(0.045 * RATE), origin=-round(0.013 * RATE)
    )
    cut = np.minimum(1.0, db(PEAK) / np.maximum(1e-8, ahead))
    return smooth(smooth(cut, 0.008), 0.005)[:, None]


def premix(m: np.ndarray, f: np.ndarray) -> tuple:
    f = peaking(f, 3220.0, 1.13, -2.32)
    f = peaking(f, 876.0, 1.24, -1.18)
    m = peaking(m, 264.0, 0.712, -1.83)
    m = peaking(m, 4200.0, 1.34, 0.7)
    m, f = tone(m) * db(-1.4), tone(f) * db(-1.7)
    summed = m + f
    x = np.abs(summed) * 1.65
    warm = np.tanh(x) / np.maximum(x, 1e-12)
    tail = gate(clock(len(m) / RATE), 0.019, 0.303)[:, None]
    u = clock(len(m) / RATE)
    space = (1.0 - 0.129 * s(u, 16.43, 16.96) * s(u, 17.71, 17.40)) * (
        1.0 - 0.39 * s(u, 0.58, 0.0)
    )
    if len(m) != COUNT:
        space = 1.0 - 0.14 * s(u, 0.32, 0.0)
    vca = warm * tail * linked_gain(summed) * space[:, None]
    return m * vca, f * vca


def finish(music: np.ndarray, fx: np.ndarray, *, samples: int = COUNT) -> tuple:
    if music.shape != (samples, 2) or fx.shape != music.shape:
        raise ValueError("Stems must have two channels and cover the full timeline")
    m, f = premix(music, fx)
    bus = m + f
    makeup = 0.0
    for _ in range(5):
        volume = db(makeup)
        curve = volume * limit(bus * volume)
        playback = lower(bus * curve)
        readings = level(playback)
        correction = TARGET - readings["LUFS"]
        if abs(correction) < 0.12:
            break
        makeup += correction
    music_out = lower(m * curve)
    effects_out = lower(f * curve)
    total = music_out + effects_out
    assert np.abs(total - playback).max() < 1e-8
    return total, music_out, effects_out, readings


def load_stem(path: Path) -> np.ndarray:
    data, sr = sf.read(path)
    if sr != RATE:
        raise ValueError(f"Expected {RATE} Hz source for {path.name}")
    return data


def main() -> None:
    music = load_stem(OUT / "music_float.wav")
    effects = load_stem(OUT / "foley_float.wav")
    total, score, foley, readings = finish(music, effects)
    print(json.dumps(readings))
    for name, a in zip(("Full Mix", "Music", "Sound Design"), (total, score, foley)):
        sf.write(OUT / f"{name}.wav", a, 48000, subtype="PCM_24")
    (OUT / "levels.json").write_text(json.dumps(readings, indent=2))


if __name__ == "__main__":
    main()
