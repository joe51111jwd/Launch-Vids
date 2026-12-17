"""Still Air — an original cue at 125 bpm for an optical reveal."""

import numpy as np
import soundfile as sf

from insertion import CONTACT
from sonics import (
    RATE,
    ROOT,
    TAU,
    Bus,
    air,
    clock,
    eq,
    gate,
    note,
    phase,
    position,
    s,
    unit,
)

# Frame, length, voicing from low to high, rise time, peak dBFS.
HARMONY = [
    (-2.0, 3.57, (42, 49, 56, 61, 68, 76, 83), 2.23, -18.7),
    (31.0, 2.36, (38, 49, 54, 61, 64, 68, 73), 1.49, -19.7),
    (81.0, 2.39, (42, 49, 57, 61, 64, 68, 76), 0.172, -14.8),
    (127.0, 2.05, (38, 45, 54, 57, 61, 68, 73), 0.283, -16.0),
    (164.0, 1.94, (40, 47, 54, 59, 64, 66, 73), 0.216, -17.6),
    (200.0, 2.14, (35, 47, 54, 57, 61, 66, 73), 0.217, -14.6),
    (235.0, 1.92, (37, 44, 52, 56, 59, 64, 71), 0.29, -16.9),
    (270.0, 1.49, (42, 49, 56, 61, 68, 71, 78), 0.45, -19.2),
    (284.0, 2.32, (38, 45, 54, 61, 64, 68, 73), 0.194, -14.7),
    (310.0, 1.75, (33, 45, 52, 59, 61, 64, 71), 0.84, -18.0),
    (331.0, 1.92, (40, 47, 54, 59, 64, 68, 73), 0.247, -16.0),
    (366.0, 2.02, (35, 47, 54, 57, 61, 66, 73), 0.27, -15.9),
    (391.0, 1.6, (37, 44, 52, 56, 59, 64, 71), 0.56, -19.8),
    (405.0, 1.73, (42, 49, 56, 61, 68, 71, 78), 0.333, -19.5),
    (423.0, 0.925, (37, 44, 53, 56, 61, 65, 73), 0.71, -19.0),
    (441.0, 2.84, (38, 45, 54, 57, 61, 64, 69), 0.126, -13.88),
    (485.0, 2.59, (33, 45, 52, 59, 61, 64, 71), 0.571, -19.1),
]


def string_voice(bus: Bus, t: np.ndarray, key: float, front: np.ndarray) -> np.ndarray:
    drift = bus.rng.uniform(0, TAU, 5)
    hz = note(key)
    motion = 0.00114 * np.sin(TAU * t * 0.59 + drift[0]) + 0.00049 * np.sin(
        4.7 * TAU * t + drift[1]
    )
    f = phase((1 + motion) * hz)
    x = np.zeros_like(t)
    for j, detune in enumerate((-0.0038, -0.00058, 0.00243, 0.0057)):
        d = f * (1 + detune) + drift[j + 1]
        # A bowed, slightly uneven wave with the top end opening into each note.
        bow = (
            0.62 * np.sin(d)
            + 0.23 * np.sin(2 * d + 0.21)
            + 0.135 * np.sin(3 * d + 0.74)
        )
        bite = (
            0.073 * np.sin(4 * d)
            + 0.047 * np.sin(5 * d + 0.2)
            + 0.024 * np.sin(7 * d + 0.01)
        )
        saw = (d / np.pi) % 2 - 1
        x += bow + (bite + 0.181 * saw) * front
    texture = air(bus.rng, t, 810.0, 5400.0) * (0.189 + 0.091 * front)
    return unit(eq(x + texture, 68.0, min(9460.0, hz * 10.1 + 1740.0), 3))


def chord(
    bus: Bus, start: float, seconds: float, keys: tuple, attack: float, level: float
) -> None:
    t = clock(seconds)
    swell = gate(t, attack, min(seconds * 0.41, 0.685))
    bloom = gate(t, min(seconds * 0.68, attack * 1.49), seconds * 0.46)
    x = np.zeros((len(t), 2))
    for i, key in enumerate(keys):
        weight = (0.858, 0.681, 0.74, 0.693, 0.618, 0.443, 0.347)[i]
        pan = (0.02, -0.44, 0.39, -0.726, 0.639, -0.219, 0.3)[i]
        tone = string_voice(bus, t, key, bloom)
        x += position(tone, pan) * weight
    x = eq(x, 82.0, 6420.0)
    bus.put(start, x * swell[:, None], level, small=0.4, large=0.83)


def voice(
    bus: Bus, f: float, key: float, gain: float, seconds: float, pan: float
) -> None:
    t = clock(seconds)
    freq = note(key - 12)
    q = phase(freq * (0.995 + 0.077 * np.exp(-t * 36.0)))
    dynamic = np.exp(-5.13 * t / seconds)
    signal = np.sin(q + dynamic * 2.137 * np.sin(2.0 * q + 0.35)) + 0.265 * np.sin(
        2 * q + 0.47 * np.sin(q)
    )
    signal += 0.41 * np.sin(0.997 * q + 1.3) + 0.14 * np.sin(3 * q + 0.18 * np.cos(q))
    signal = eq(signal, freq * 0.64, 2830.0) * dynamic
    signal += 0.15 * air(bus.rng, t, 1411, 9634.0) * np.exp(-t * 89)
    signal *= gate(t, 0.007, 0.136 * seconds)
    bus.put(f, signal, gain - 4.2, pan, 0.38, 0.53, (0.24, 0.238, 3))


def motor(
    bus: Bus, f: float, key: float, seconds: float, gain: float, open_filter: float
) -> None:
    t = clock(seconds)
    hz = note(key)
    bend = 1.0 + 0.104 * np.exp(-76 * t) + 0.003 * np.sin(4.4 * t)
    p = phase(hz * bend)
    env = (
        s(t, 0, 0.026)
        * np.exp(-1.4 * t / seconds)
        * s(t, seconds, seconds - min(0.089, seconds * 0.32))
    )
    buzz = np.sin(2 * p + 0.11) + 0.521 * np.sin(3 * p) + 0.223 * np.sin(4 * p + 0.36)
    reed = bus.rng.uniform(0.0, TAU)
    buzz += np.sin(5 * p + 0.28 * np.sin(7 * p) + reed) * 0.136
    sub = np.sin(p) + buzz * (0.16 + 0.28 * open_filter * np.exp(-8.6 * t))
    y = np.tanh(1.24 * sub) * env
    bus.put(f, y, gain, small=0.0)


def bassline(bus: Bus) -> None:
    roots = [
        (33, 37, 0.64, -21.0),
        (48, 37, 0.349, -21.0),
        (56, 37, 0.631, -20.5),
        (73, 37, 0.261, -17.0),
        (84, 30, 1.05, -9.5),
        (101.8, 30, 0.258, -14.0),
        (108, 30, 0.402, -12.4),
        (119.85, 37, 0.281, -15.0),
        (127.5, 30, 0.16, -14.2),
        (132, 26, 0.778, -11.0),
        (150, 38, 0.235, -13.6),
        (156, 26, 0.375, -12.2),
        (168, 28, 0.636, -10.6),
        (184.5, 28, 0.167, -14.8),
        (190.5, 35, 0.193, -14.1),
        (196.5, 28, 0.251, -12.9),
        (204, 35, 0.85, -10.0),
        (222, 35, 0.262, -13.6),
        (229, 30, 0.353, -12.0),
        (240, 25, 0.58, -11.0),
        (252, 37, 0.27, -13.0),
        (261, 25, 0.368, -12.1),
        (267, 37, 0.249, -13.0),
        (276, 30, 0.332, -14.2),
        (288, 26, 0.816, -10.5),
        (306, 38, 0.19, -12.1),
        (312, 33, 0.422, -12.8),
        (324, 33, 0.286, -13.4),
        (330, 40, 0.194, -16.1),
        (336, 28, 0.873, -10.83),
        (354, 35, 0.207, -13.7),
        (360, 28, 0.358, -11.5),
        (372, 35, 0.673, -11.67),
        (384, 30, 0.239, -12.4),
        (393, 37, 0.222, -16.3),
        (396, 25, 0.339, -11.2),
        (408, 30, 0.749, -14.4),
        (432, 37, 0.348, -18.1),
        (444, 26, 1.441, -10.2),
        (480, 33, 0.832, -14.1),
        (504, 33, 1.07, -17.4),
    ]
    for i, (f, key, length, level) in enumerate(roots):
        motor(bus, f + 0.51, key, length, level, 0.54 + 0.41 * (i % 4 == 2))


def plucks(bus: Bus) -> None:
    for f, n, g, seconds, pan in [
        (48.0, 85, -24.1, 0.84, -0.6),
        (55.5, 80, -25.0, 0.73, 0.5),
        (60.0, 76, -22.0, 0.94, -0.15),
        (83.87, 73, -18.0, 1.32, -0.08),
        (96.0, 68, -22.4, 0.79, 0.52),
        (106.4, 64, -18.7, 0.61, -0.51),
        (119.9, 61, -19.0, 0.59, -0.19),
        (132.0, 68, -21.0, 1.19, 0.41),
        (147.0, 73, -20.9, 0.62, -0.18),
        (150.0, 76, -20.0, 0.91, 0.26),
        (157.5, 80, -21.0, 0.87, -0.57),
        (180.0, 71, -21.8, 0.93, 0.4),
        (192.0, 66, -21.2, 0.58, -0.37),
        (204.0, 73, -17.8, 1.32, -0.17),
        (216.0, 68, -22.2, 0.71, 0.31),
        (222.0, 66, -19.9, 0.61, -0.46),
        (232.5, 61, -21.8, 0.66, -0.12),
        (240.0, 64, -21.6, 0.93, 0.53),
        (255.0, 68, -23.2, 0.84, -0.4),
        (264.0, 73, -20.1, 0.865, 0.14),
        (276.0, 80, -22.0, 1.95, 0.33),
        (288, 73, -18.1, 0.91, -0.13),
        (294, 76, -20.6, 0.67, 0.41),
        (297, 80, -22.4, 0.67, -0.36),
        (300, 83, -18.67, 1.04, 0.36),
        (306, 80, -21.45, 0.39, -0.46),
        (312, 76, -19.44, 0.79, -0.04),
        (327, 71, -22.0, 0.96, -0.38),
        (336, 68, -18.76, 1.12, -0.17),
        (348, 71, -21.7, 0.83, 0.43),
        (360, 76, -21.8, 0.53, -0.36),
        (366, 78, -22.0, 0.71, 0.22),
        (372, 73, -18.5, 1.27, -0.14),
        (390, 68, -22.9, 0.52, 0.33),
        (396, 64, -24.0, 0.54, -0.49),
        (408, 68, -20.13, 1.17, 0.29),
        (444.3, 69, -18.0, 1.48, -0.31),
        (456, 73, -21.0, 1, 0.13),
        (474, 76, -22.0, 1.0, 0.55),
        (486.0, 71, -22.0, 0.67, -0.29),
    ]:
        voice(bus, f, n, g, seconds, pan)


def pulse(bus: Bus, f: float, amount: float, weight: float) -> None:
    t = clock(0.47)
    hz = 45.5 * weight + 98 * np.exp(-t * 54) + 321 * np.exp(-t * 370)
    p = phase(hz)
    soft = np.sin(p) * np.exp(-t * 10.85)
    snap = 0.42 * air(bus.rng, t, 760, 8200) * np.exp(-t * 247)
    body = 0.26 * np.sin(p * 2.5) * np.exp(-t * 30.0)
    x = np.tanh(1.66 * (soft + snap + body)) * gate(t, 0.00051, 0.093)
    bus.put(f, x, amount, small=0.035)


def percussion(bus: Bus) -> None:
    for q in (
        36,
        84,
        102,
        108,
        120,
        132,
        150,
        156,
        168,
        186,
        195,
        204,
        222,
        228,
        240,
        252,
        265.5,
        276,
        288,
        306,
        312,
        324,
        336,
        354,
        360,
        372,
        384,
        396,
        408,
        444,
    ):
        accent = q in (84, 132, 168, 204, 240, 288, 336, 372, 408, 444)
        pulse(bus, q, -9.3 if accent else -15.3, 1.0 if accent else 1.23)
    for i, q in enumerate(
        (
            CONTACT,
            114.0,
            144.0,
            160.5,
            180.0,
            198.0,
            216.0,
            234.0,
            252.0,
            270.0,
            300.0,
            318.0,
            342.0,
            366.0,
            384.0,
            402.0,
        )
    ):
        t = clock(0.24)
        shell = np.sin(phase(173 + 280 * np.exp(-t * 111))) * np.exp(-32 * t)
        brush = air(bus.rng, t, 1072, 8485) * np.exp(-31.9 * t)
        clap = (0.59 * shell + 1.43 * brush) * gate(t, 0.00061, 0.045)
        bus.put(q, clap, -18.6 if i % 2 == 0 else -22.0, -0.164, 0.31, 0.29)
    for j in range(80):
        f = 84 + 2.4 * j
        if j % 5 in (0, 3) or 154 < f < 176 or 201 < f < 226:
            continue
        t = clock(0.093)
        h = air(bus.rng, t, 6850, 14400, 3)
        h *= gate(t, 0.0008, 0.03) * np.exp(-t * bus.rng.uniform(52, 129))
        bus.put(
            f + bus.rng.uniform(-0.13, 0.19),
            h,
            bus.rng.uniform(-32, -24),
            0.57 * np.sin(j * 2.37),
            0.19,
        )


def endnote(bus: Bus) -> None:
    for f, key, gain, pan in [
        (503.85, 54.0, -21.0, -0.27),
        (504.0, 66, -16.5, 0.08),
        (509.75, 73, -18.8, 0.22),
    ]:
        t = clock(1.45)
        pitch = note(key) * (0.999 + (0.0031 * np.exp(-t * 21.0)))
        q = phase(pitch)
        x = np.sin(q + 0.37 * np.exp(-9 * t) * np.sin(2 * q))
        x += 0.18 * np.sin(q * 2.002) * np.exp(-4 * t) + 0.27 * np.sin(q * 1.004)
        x *= np.exp(-3.68 * t) * gate(t, 0.026, 0.34)
        bus.put(f, x, gain, pan, 0.28, 0.64)


def compose() -> np.ndarray:
    bus = Bus(42426)
    for event in HARMONY:
        chord(bus, *event)
    bassline(bus)
    plucks(bus)
    percussion(bus)
    endnote(bus)
    x = bus.mix()
    t = clock(len(x) / RATE)
    duck = np.ones(len(t))
    for f in (
        36,
        80,
        CONTACT,
        132,
        168,
        204,
        228,
        240,
        288,
        312,
        336,
        372,
        408,
        444,
        504,
    ):
        sec = f / 25.0
        duck *= 1 - 0.306 * s(t, sec - 0.015, sec + 0.006) * s(
            t, sec + 0.187, sec + 0.018
        )
    return x * duck[:, None]


if __name__ == "__main__":
    sf.write(ROOT / "mix/music_float.wav", compose(), RATE, subtype="FLOAT")
