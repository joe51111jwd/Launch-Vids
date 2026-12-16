"""A mechanical ensemble for the imager, hinges and suspended product reveal."""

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
    phase,
    position,
    s,
    unit,
)

# Frequency modes, excitation strengths and exponential decay times in seconds.
MODES = {
    "pin": [
        (1330, 0.68, 0.004),
        (2682, 0.58, 0.003),
        (3940, 0.65, 0.006),
        (6502, 0.33, 0.01),
        (9610, 0.08, 0.013),
    ],
    "catch": [
        (607, 0.84, 0.013),
        (1161, 0.51, 0.011),
        (1901, 0.73, 0.006),
        (3268, 0.78, 0.011),
        (7991, 0.37, 0.005),
    ],
    "metal": [
        (557, 0.34, 0.018),
        (1292, 0.8, 0.029),
        (2634, 0.73, 0.022),
        (3572, 0.83, 0.012),
        (7502, 0.42, 0.029),
    ],
    "shell": [
        (333, 1.0, 0.015),
        (778, 0.61, 0.014),
        (1041, 0.58, 0.008),
        (2869, 0.41, 0.006),
        (5202, 0.13, 0.004),
    ],
    "optic": [
        (1481, 0.61, 0.068),
        (2293, 0.72, 0.115),
        (5201, 0.19, 0.086),
        (7629, 0.184, 0.036),
        (11780, 0.13, 0.021),
    ],
}


def knock(
    bus: Bus,
    f: float,
    kind: str,
    level: float,
    pan: float = 0.0,
    tune: float = 1.0,
    wet: float = 0.45,
    stretch: float = 1.0,
) -> None:
    modes = MODES[kind]
    stretch *= {
        "pin": 0.51,
        "metal": 0.34,
        "catch": 0.61,
        "shell": 0.68,
        "optic": 0.46,
    }[kind]
    stretch *= bus.rng.uniform(0.81, 1.18)
    t = clock(max(k[-1] for k in modes) * 5.5 * stretch)
    noise = air(bus.rng, t, 320.0, 14700.0, 3)
    transient = noise * np.exp(-t * 485 / stretch)
    ring = np.zeros_like(t)
    for freq, g, decay in modes:
        omega = TAU * freq * tune * bus.rng.uniform(0.989, 1.011)
        offset = bus.rng.uniform(-0.48, 0.48)
        part = np.sin(omega * t + offset) * np.exp(-t / decay / stretch)
        ring += part * g
    early = 0.4 + 1.53 * np.exp(-t * 125 / stretch)
    tonal = 0.427 if kind in ("shell", "optic") else 0.151
    body = tonal * unit(ring) * early + 1.34 * transient
    body += 1.006 * air(bus.rng, t, 1510, 12910) * np.exp(-t * 76 / stretch)
    y = np.tanh(body * 1.114) * gate(t, 0.000047, 0.0032)
    bus.put(f, y, level, pan, wet * 0.68, wet * 0.24)


def clack(
    bus: Bus, f: float, level: float, pan: float = 0.0, tune: float = 1.0
) -> None:
    # The jaws touch, recoil, and couple to the mass of the temple.
    for t, kind, a, v, loc in [
        (-0.016, "pin", -9.0, 1.3, -0.05),
        (0.0, "catch", 0.0, 1.0, 0),
        (0.0024, "metal", -1.4, 1.28, 0.07),
        (0.007, "shell", -4.0, 1.07, -0.06),
        (0.026, "catch", -5.0, 0.81, 0.06),
        (0.032, "pin", -7.0, 1.0, 0.11),
        (0.044, "metal", -7.5, 0.75, -0.05),
        (0.077, "shell", -13.3, 0.73, 0.17),
    ]:
        knock(
            bus,
            f + t * 25 * bus.rng.uniform(0.52, 1.17),
            kind,
            level + a,
            pan + loc,
            v * tune,
            0.34,
        )


def thud(bus: Bus, f: float, level: float, hz: float = 43.0, tail: float = 0.7) -> None:
    t = clock(tail)
    sweep = hz + 118 * np.exp(-t * 52.0) + 330 * np.exp(-t * 194.0) - t * 8
    phase0 = phase(sweep)
    mass = np.sin(phase0) * np.exp(-t * 3.99 / tail)
    skin = np.sin(phase0 * 2.041) * np.exp(-t * 12.49 / tail)
    crush = air(bus.rng, t, 109.0, 1720.0) * np.exp(-t * 60.0)
    low = np.tanh(1.53 * (mass + 0.48 * skin + 0.7 * crush))
    body = eq(low, 26.0, 3463.0) * gate(t, 0.00094, 0.066)
    bus.put(f, body, level, small=0.07, large=0.12)


def whiff(
    bus: Bus,
    peak: float,
    lead: float,
    tail: float,
    gain: float,
    scale: float = 1.0,
    direction: float = 1.0,
    grain: float = 0.0,
) -> None:
    t = clock(lead + tail)
    frac = (t - lead) / np.where(t < lead, lead, tail)
    dyad = 0.71 * air(bus.rng, t, 94 * scale, 490 * scale, 3)
    dyad += 0.52 * air(bus.rng, t, 448 * scale, 2350 * scale, 2)
    wide = 0.32 * air(bus.rng, t, 2720 * scale, min(16950, 8450 * scale), 3)
    q = phase(370 * scale * 2.0 ** (-1.41 * np.tanh(3.0 * frac)))
    rub = 0.012 * (np.sin(q) + 0.45 * np.sin(2.033 * q) + 0.34 * np.sin(3.24 * q))
    surge = np.exp(-(np.abs(frac) ** 1.61) * 6.6)
    scrub = 1 + grain * np.sin(phase(17.0 + 137.0 * surge))
    flutter = air(bus.rng, t, 42, 119) * 0.357 + 1.0
    wave = dyad + 0.77 * wide * surge + rub
    x = wave * surge * scrub * flutter * gate(t, 0.006, 0.034)
    pan = direction * 0.73 * np.tanh(frac * 3.28)
    bus.put(peak, x, gain, pan, 0.35, 0.59, seconds=-lead)


def spool(
    bus: Bus,
    start: float,
    end: float,
    count: int,
    gain: float,
    reverse: bool = False,
    spread: float = 1.0,
) -> None:
    for i in range(count):
        u = i / (count - 1.0)
        q = 1 - (1 - u) ** 1.81 if reverse else u**1.89
        f = start + (end - start) * q + bus.rng.uniform(-0.027, 0.027)
        p = (q - 0.5) * 1.58 * spread
        mod = bus.rng.uniform(-3.0, 1.9)
        gain0 = gain + mod - 6.4 * abs(0.5 - u)
        if i % 5 == 2:
            gain0 += 1.2
        k = ("pin", "metal", "pin", "catch")[i % 4]
        pitch = 0.81 + 0.56 * (1 - q if reverse else q)
        knock(bus, f, k, gain0, p, pitch, 0.43, stretch=0.45 + 0.44 * u)


def hiss_rise(bus: Bus, start: float, end: float, gain: float, up: bool = True) -> None:
    length = (end - start) / 25.0
    t = clock(length)
    u = t / length if up else 1 - t / length
    v = air(bus.rng, t, 810, 10760)
    body = air(bus.rng, t, 710, 3760)
    rings = np.zeros((len(t), 2))
    for j in range(6):
        base = [172, 268, 361, 487, 824, 1035][j]
        osc = phase(base * 2.0 ** (1.94 * u + 0.031 * np.sin(43.0 * t + j)))
        bow = np.sin(osc + 0.05 * np.sin(2 * osc))
        bow *= 0.11 + air(bus.rng, t, 86, 317)
        rings += position(bow * 0.061, 0.54 * np.sin(3.14 * u + j))
    steam = position(
        (0.62 * v * u + 0.59 * body * (1 - u)), 0.63 * np.sin(u * TAU - 0.8)
    )
    mask = s(u, 0.0, 0.99) ** 1.31 * gate(t, 0.015, 0.032)
    bus.put(start, (steam + rings) * mask[:, None], gain, small=0.18, large=0.43)


def glass_wind(bus: Bus, f: float, seconds: float, level: float, root: float) -> None:
    t = clock(seconds)
    source = np.zeros((len(t), 2))
    env = gate(t, seconds * 0.58, seconds * 0.409) ** 1.18
    for i in range(12):
        ratio = (1, 1.496, 2.0, 2.515, 3.0, 4.0)[i % 6]
        freq = root * ratio * bus.rng.uniform(0.998, 1.003)
        pitch = freq * (1.0 + 0.037 * np.sin(t * 6.81 + i) * np.exp(-t * 2.43))
        amp = air(bus.rng, t, 3.0, 42.0) * 0.74 + 0.373
        tone = np.sin(phase(pitch)) * amp
        source += position(tone / ratio**0.56, 0.72 * np.sin(t * 2.1 + i * 0.74))
    bus.put(f, source * env[:, None], level, small=0.22, large=0.94)


def spray(
    bus: Bus, first: float, last: float, level: float, n: int, direction: int
) -> None:
    # A short suspended shower of grains. The pan and pitch follow the sprayed pieces.
    for _ in range(n):
        u = bus.rng.uniform(0.0, 1.0)
        length = bus.rng.uniform(0.0043, 0.0421)
        t = clock(length)
        pitch = bus.rng.uniform(1180, 5020) * 2.0 ** ((u - 0.5) * direction)
        p = phase(pitch * 2.0 ** (bus.rng.uniform(-0.4, 0.6) * t / length))
        a = gate(t, length * 0.179, length * 0.821)
        x = (0.201 * np.sin(p) + air(bus.rng, t, 730.0, 12861.0)) * a
        pan = (u * 2 - 1) * 0.64 * direction + bus.rng.uniform(-0.24, 0.24)
        bus.put(
            first + (last - first) * u,
            x,
            level + bus.rng.uniform(-9.0, 2.0) - abs(0.5 - u) * 8.0,
            pan,
            0.61,
            0.49,
        )


def magnetic(bus: Bus, f: float, seconds: float, level: float, amount: float) -> None:
    t = clock(seconds)
    u = t / seconds
    rot = phase(16.0 + 56.0 * (1 - u) ** 1.89)
    whine = phase(364.0 + 903.0 * (1 - u) ** 1.5)
    texture = 1.22 * air(bus.rng, t, 273, 10570)
    teeth = np.exp(-0.93 * (1 + np.cos(rot)) * 4.2)
    engine = (
        0.023 * np.sin(whine + 0.63 * np.sin(rot))
        + 0.014 * np.sin(whine * 1.54)
        + texture
    )
    metal = engine * (0.29 + 0.918 * teeth) + 0.074 * teeth
    x = eq(metal, 176.0, 8580.0) * gate(t, 0.013, 0.56 * seconds)
    bus.put(f, x, level, amount * (2 * u - 1), 0.29, 0.46)


def mechanism(bus: Bus) -> None:
    hiss_rise(bus, -5, 19, -21.1)
    glass_wind(bus, -9, 1.63, -20.4, 975.0)
    whiff(bus, 5.4, 0.26, 0.46, -17.0, 1.9, 0.79, 0.17)
    knock(bus, 10.9, "optic", -18, -0.17, 1.18, 0.74)
    spool(bus, 10, 28, 15, -19.2, True)
    whiff(bus, 28, 0.38, 0.37, -15.0, 0.86, -1.0, 0.29)
    clack(bus, 36.0, -11.0, -0.06, 1.21)
    thud(bus, 36.0, -13.8, 70.0, 0.55)
    magnetic(bus, 36.3, 0.67, -17.8, 0.68)
    spool(bus, 36.3, 55.5, 26, -17.9)
    spray(bus, 36.4, 49, -20.7, 39, 1)
    for i in range(7):
        knock(
            bus,
            38 + i * 2.59,
            "optic",
            -20.6 - i * 1.11,
            -0.7 + 0.216 * i,
            1.0 - i * 0.054,
            0.21,
        )
    glass_wind(bus, 39.0, 1.62, -18.0, 554.37)
    hiss_rise(bus, 47.0, 81.0, -13.2)
    spool(bus, 63.0, 79.2, 23, -17.7, True, -1.0)
    whiff(bus, 78.7, 0.44, 0.171, -10.0, 0.912, -1.0, 0.18)
    spray(bus, 65.0, 79.0, -21.0, 42, -1)
    clack(bus, 80.2, -11.0, 0.1, 0.916)


def hardware(bus: Bus) -> None:
    thud(bus, 84.0, -14.1, 48.0, 0.4)
    clack(bus, 84.1, -16.0, 0.0, 0.95)
    knock(bus, 86.3, "optic", -16.0, -0.37, 0.69, 0.83, 1.14)
    magnetic(bus, 85.0, 0.408, -16.4, 0.45)
    whiff(bus, CONTACT - 1.32, 0.342, 0.089, -12.1, 1.48, 0.93, 0.12)
    thud(bus, CONTACT, -6.23, 51.1, 0.53)
    clack(bus, CONTACT, -7.14, 0.039, 0.98)
    knock(bus, CONTACT + 0.17, "shell", -12.6, 0.07, 0.96, 0.22)
    knock(bus, CONTACT + 0.63, "optic", -16.8, 0.08, 0.92, 0.66)
    knock(bus, CONTACT + 2.25, "catch", -19.38, 0.09, 0.86, 0.28)
    whiff(bus, 101, 0.64, 0.404, -26.1, 1.5, -0.59)
    knock(bus, 108.0, "metal", -19.0, 0.46, 0.81, 0.62)
    hiss_rise(bus, 113, 131, -17.9)
    spool(bus, 125.3, 131.8, 9, -18.5, True, 0.76)
    clack(bus, 132.0, -9.0, 0.23, 0.747)
    whiff(bus, 133, 0.35, 0.63, -14.8, 1.41, 0.64, 0.32)
    spray(bus, 141.6, 156.0, -25.0, 28, 1)
    glass_wind(bus, 140.0, 0.835, -22.0, 756.0)
    knock(bus, 151.0, "optic", -20.0, 0.35, 1.32, 0.66, 1.38)
    whiff(bus, 165.7, 0.367, 0.313, -14.0, 1.23, -0.98)
    thud(bus, 168.0, -11.3, 65.0, 0.45)
    clack(bus, 168.0, -14.9, 0.11, 0.83)
    magnetic(bus, 169.0, 0.54, -14.1, -0.77)
    for f, pan in [(177.8, -0.641), (181.2, -0.26), (184.7, 0.346)]:
        knock(bus, f, "metal", -13.0, pan, 1.21 - pan * 0.29, 0.77)
        knock(bus, f + 0.31, "pin", -17.0, pan - 0.12, 1.21, 0.63)
    spool(bus, 188.0, 198.4, 12, -19.8, False, 0.63)
    hiss_rise(bus, 192.0, 203.0, -16.7)


def fold(bus: Bus) -> None:
    clack(bus, 204.0, -16.3, -0.047, 0.88)
    thud(bus, 204.0, -12.7, 46.0, 0.71)
    whiff(bus, 205.0, 0.35, 0.53, -15.0, 0.607, -0.79)
    glass_wind(bus, 200.4, 1.31, -21.0, 556.0)
    whiff(bus, 218.8, 0.29, 0.49, -17.1, 0.72, -0.914, 0.22)
    spool(bus, 215.2, 227.8, 12, -20.2, True, 0.48)
    clack(bus, 228, -9.84, 0.145, 1.28)
    knock(bus, 228.45, "metal", -17, 0.13, 0.946, 0.56)
    whiff(bus, 231.2, 0.258, 0.46, -19.62, 0.56, -0.6, 0.27)
    thud(bus, 240, -14.7, 63, 0.532)
    knock(bus, 240, "pin", -15.6, -0.438, 1.3, 0.447)
    glass_wind(bus, 231, 1.591, -23.1, 553)
    whiff(bus, 248.1, 0.391, 0.465, -21.4, 1.61, -0.63)
    knock(bus, 264, "optic", -19.37, 0.22, 0.884, 0.401)
    hiss_rise(bus, 270.42, 287.6, -19.11)
    whiff(bus, 278.78, 0.481, 0.301, -13.6, 0.739, 0.74, 0.183)


def reveal(bus: Bus) -> None:
    clack(bus, 288, -10.03, -0.14, 0.874)
    thud(bus, 288, -15.1, 69, 0.557)
    for i, (at, pair) in enumerate(
        [(291.0, 0.24), (293.98, -0.22), (296.95, 0.69), (300.0, -0.64)]
    ):
        knock(bus, at, "pin", -14.86, pair, 1.018 + i * 0.095, 0.413, 0.791)
        knock(bus, at + 0.134, "shell", -18.4, pair, 0.71 + i * 0.083, 0.45)
        whiff(bus, at - 0.561, 0.121, 0.19, -22.5, 2.0, pair)
    glass_wind(bus, 290, 1.926, -23.9, 733)
    spray(bus, 292.7, 312, -25.2, 33, -1)
    magnetic(bus, 309.1, 0.365, -18.72, 0.48)
    whiff(bus, 319, 0.392, 0.48, -14.0, 0.47, -0.83, 0.241)
    spool(bus, 318.8, 335.3, 16, -20.94, True, 0.923)
    clack(bus, 336, -12.67, 0.13, 1.17)
    knock(bus, 336.27, "optic", -16.97, 0.31, 0.64, 0.96)
    hiss_rise(bus, 337.4, 354.7, -19.76)
    for j in range(5):
        pan = (j - 2) * 0.387
        mark = 348.0 + j * 2.83
        whiff(bus, mark, 0.184, 0.333, -22.47, 0.93 + 0.23 * j, pan, 0.12)
        knock(bus, mark + 4.96, "metal", -16.6, pan, 1.32 - j * 0.085, 0.28, 0.86)
    whiff(bus, 358.3, 0.33, 0.41, -17.21, 0.611, 0.92)
    thud(bus, 372, -13.2, 56, 0.787)
    knock(bus, 372, "pin", -13.37, -0.157, 0.953, 0.76)
    glass_wind(bus, 364, 1.73, -22.13, 552.46)
    hiss_rise(bus, 382, 405.2, -18.3)
    spool(bus, 391.6, 402.8, 14, -18.81, True, -0.67)
    whiff(bus, 401, 0.357, 0.34, -10.48, 0.778, -0.881, 0.146)
    clack(bus, 408, -10.47, 0.026, 0.965)
    knock(bus, 408.26, "optic", -15.34, 0.21, 1.295, 0.572)


def orbit(bus: Bus) -> None:
    glass_wind(bus, 405.5, 1.87, -24.2, 274)
    whiff(bus, 423.5, 0.63, 0.73, -20.31, 0.84, 0.88)
    # Leave room for the pitch of the held chord as the camera clears the hinge.
    glass_wind(bus, 438.5, 1.88, -24.65, 550)
    whiff(bus, 467.8, 0.615, 0.65, -20.6, 1.44, -0.85)
    knock(bus, 492.0, "optic", -19.8, -0.051, 0.956, 0.652)
    whiff(bus, 502.6, 0.413, 0.414, -21.7, 1.429, 0.45)
    knock(bus, 504.0, "pin", -18.6, 0.035, 0.81, 0.72)


def mechanism_texture(bus: Bus) -> None:
    for f, seconds, gain, rate, speed in [
        (7, 0.815, -16.76, 23.0, 1.17),
        (26.7, 0.4, -18.7, 42.0, 2.12),
        (37.4, 0.43, -18.0, 96.0, 1.08),
        (73.2, 0.399, -15.9, 104.0, 0.76),
        (125.0, 0.49, -14.6, 48.0, 0.81),
        (132.0, 0.527, -11.8, 93.0, 0.64),
        (166.0, 0.718, -13.7, 56.0, 1.14),
        (176.0, 0.651, -15.8, 44.0, 1.47),
        (216.0, 0.31, -20.7, 34.0, 0.93),
        (224.0, 0.385, -20.3, 68.0, 0.69),
        (299.0, 0.817, -19.2, 24.0, 0.65),
        (389.0, 0.27, -17.0, 149.0, 0.54),
    ]:
        t = clock(seconds)
        u = t / seconds
        base = air(bus.rng, t, 720 * speed, 5253 * speed)
        filter_bank = air(bus.rng, t, 1470 * speed, 2796 * speed) + 0.47 * air(
            bus.rng, t, 342, 1841
        )
        q = phase(rate * (0.33 + 0.79 * (1 - u) ** 2))
        texture = (0.63 * base + 0.75 * filter_bank) * np.exp(-6.24 * (1.0 + np.cos(q)))
        envelope = gate(t, seconds * 0.198, seconds * 0.58)
        x = texture * envelope
        bus.put(f, x, gain, 0.461 * np.sin(2.36 * u + f), 0.44, 0.63, (0.076, 0.29, 2))


def compose() -> np.ndarray:
    bus = Bus(770119)
    for scene in (mechanism, hardware, fold, reveal, orbit):
        scene(bus)
    mechanism_texture(bus)
    return bus.mix()


if __name__ == "__main__":
    sf.write(ROOT / "mix/foley_float.wav", compose(), RATE, subtype="FLOAT")
