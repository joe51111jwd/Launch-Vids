"""Music and foley share the room and clock. All oscillators run at 96 kHz."""

from pathlib import Path

import numpy as np
from scipy import signal

from motion import CUTS, FPS

RATE = 96000
LENGTH = CUTS[-1] / FPS
COUNT = round(LENGTH * RATE)
ROOT = Path(__file__).resolve().parents[1]
TAU = 2 * np.pi


def db(n: float) -> float:
    return 10.0 ** (n / 20.0)


def unit(sample: np.ndarray) -> np.ndarray:
    return sample / max(np.abs(sample).max(initial=0.0), 1e-14)


def clock(seconds: float) -> np.ndarray:
    return np.arange(round(seconds * RATE), dtype=np.float64) / RATE


def note(n: float) -> float:
    return 440 * 2 ** ((n - 69) / 12)


def phase(f: np.ndarray) -> np.ndarray:
    return (TAU / RATE) * np.cumsum(f)


def s(t: np.ndarray, a: float, b: float) -> np.ndarray:
    q = np.clip((t - a) / (b - a), 0.0, 1.0)
    return q * q * (3 - 2 * q)


def gate(t: np.ndarray, attack: float, tail: float) -> np.ndarray:
    return s(t, 0, attack) * s(t, t[-1], t[-1] - tail)


def eq(x: np.ndarray, lo: float, hi: float, poles: int = 2) -> np.ndarray:
    sos = signal.butter(poles, (lo, hi), btype="bandpass", output="sos", fs=RATE)
    return signal.sosfilt(sos, x, axis=0)


def air(
    rng: np.random.Generator, t: np.ndarray, lo: float, hi: float, poles: int = 2
) -> np.ndarray:
    return unit(eq(rng.normal(size=t.shape), lo, hi, poles))


def position(x: np.ndarray, pan: float | np.ndarray) -> np.ndarray:
    a = np.pi * 0.25 * (1 + np.clip(pan, -1.0, 1.0))
    return np.column_stack((np.cos(a) * x, np.sin(a) * x))


def add(target: np.ndarray, source: np.ndarray, offset: int) -> None:
    start = max(0, offset)
    end = min(len(target), offset + len(source))
    if end <= start:
        return
    target[start:end] += source[start - offset : end - offset]


def repeat(x: np.ndarray, delay: float, gain: float, times: int = 3) -> np.ndarray:
    ticks = round(delay * RATE)
    total = np.zeros((len(x) + ticks * times, 2))
    for i in range(times + 1):
        add(total, x[:, :: -1 if i % 2 else 1] * gain**i, i * ticks)
    return total


def room_ir(rng: np.random.Generator, length: float, distance: float) -> np.ndarray:
    t = clock(length)
    n = rng.normal(size=t.shape)
    bright = eq(n, 3400, 15140, 2) * 0.49 * np.exp(-12 * t / length)
    mid = eq(n, 610, 4250, 2) * np.exp(-7.3 * t / length)
    dark = eq(n, 156, 820, 2) * 1.04 * np.exp(-6.25 * t / length)
    space = (bright + mid + dark) * s(t, 0.0, 0.016) * s(t, length, length * 0.84)
    space /= np.linalg.norm(space)
    for hit in (0.008, 0.014, 0.023, 0.029, 0.041, 0.053, 0.083):
        idx = round((hit * rng.uniform(0.87, 1.09)) * RATE)
        space[idx] += rng.choice([-1, 1]) * rng.uniform(0.06, 0.13)
    return np.pad(space, (round(distance * RATE), 0))


def convolve(x: np.ndarray, seconds: float, distance: float, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    ret = np.zeros_like(x)
    for ch in (0, 1):
        ir = room_ir(rng, seconds, distance)
        mono = x[:, ch] * 0.77 + x[:, 1 - ch] * 0.23
        ret[:, ch] = signal.oaconvolve(mono, ir)[: len(x)]
    return ret


class Bus:
    def __init__(self, seed: int, samples: int = COUNT) -> None:
        self.rng = np.random.default_rng(seed)
        self.dry, self.near, self.far = [np.zeros((samples, 2)) for _ in range(3)]

    def put(
        self,
        f: float,
        x: np.ndarray,
        gain: float,
        pan: float | np.ndarray = 0.0,
        small: float = 0.15,
        large: float = 0.0,
        echo: tuple | None = None,
        seconds: float = 0.0,
    ) -> None:
        stereo = position(unit(x), pan) if x.ndim == 1 else unit(x)
        if echo is not None:
            stereo = repeat(stereo, *echo)
        start = round((f / FPS + seconds) * RATE)
        source = stereo * db(gain)
        add(self.dry, source, start)
        if small:
            add(self.near, source * small, start)
        if large:
            add(self.far, source * large, start)

    def mix(self) -> np.ndarray:
        near = convolve(self.near, 0.51, 0.0026, 7911)
        far = convolve(self.far, 2.38, 0.0187, 5053)
        return self.dry + near * 0.432 + far * 0.397
