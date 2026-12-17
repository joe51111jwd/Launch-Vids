"""Five real 3D frames. A travelling viewpoint sees the hinges before the faces."""

from dataclasses import dataclass
from math import cos, radians, sin

import numpy as np

from motion import Camera, ease, rotation, soft

FAN_ORDER = (4, 1, 0, 2, 3)
PROFILE = np.array(((0, 0, -1), (1, 0, 0), (0, -1, 0)))
STEPS = (4, 2, 0, 1, 3)


@dataclass(frozen=True)
class Arc:
    basis: np.ndarray
    origin: np.ndarray
    scale: float
    arm: float


def color_camera(f: float) -> Camera:
    run = soft(f, 288, 310)
    open_up = soft(f, 309, 334)
    breath = ease(f, 331, 346)
    flip = soft(f, 340, 367.4)
    zip_up = soft(f, 393, 408)
    aim = (
        -13.29 * (1 - open_up),
        0.0,
        48.62 - 63.64 * open_up + 4.35 * flip + 10.67 * zip_up,
    )
    pitch = sin(flip * 3.14159265)
    roll = 95 - 79 * run - 16 * open_up + 1.08 * pitch + 90 * zip_up
    width = 28 + 53 * run + 320 * open_up - 19 * breath
    width += 85 * pitch + 26 * flip - 214 * zip_up + 35 * sin(zip_up * 3.14159265)
    # A slow push keeps the front view alive until the folding accent.
    width -= 14.6 * ease(f, 364, 393) * (1 - zip_up)
    return Camera(
        aim, width, 2130, 0, 0, roll, 0.192 + 0.71 * pitch, -70 + 60 * open_up
    )


def spread(f: float, j: int) -> tuple:
    delay = abs(j) * 0.64
    fan = soft(f, 308.5 + delay, 332.2 + delay)
    straighten = soft(f, 334.3, 365.5)
    close = soft(f, 390.8 - delay, 406.3 - delay)
    count = ease(f, 287.8 + 2.5 * abs(j), 298.4 + 2.37 * abs(j))
    step = 14.2 * count * j * (1 - fan)
    beta = radians((17.4 - 4.4 * straighten) * j * fan * (1 - close))
    radius = 194 + 98 * straighten
    x = step + radius * sin(beta)
    z = radius * (cos(beta) - 1)
    depth = (1 - soft(f, 331, 342)) + soft(f, 375, 392)
    return x, z, beta, depth


def variant(f: float, k: int) -> Arc:
    j = k - 2
    x, z, beta, depth = spread(f, j)
    turn = soft(f, 338 + 1.34 * k, 363 + 1.24 * k)
    pitch = 90 * turn
    matrix = rotation((0, np.degrees(beta), 0)) @ rotation((pitch, 0, 0)) @ PROFILE
    layer = STEPS[k] * depth
    pivot = (0, 75, 0)
    gap = 211 * layer
    scale = 1 + gap / 2130
    center = np.array((x, 0, z)) - matrix @ np.array(pivot)
    aim = np.array(color_camera(f).aim)
    origin = np.array((0, gap, 0)) + scale * center + (1 - scale) * aim
    return Arc(matrix, origin, scale, -4.19 * turn * (1 - soft(f, 392, 408)))
