"""Optical bench to socket, one continuous move through contact.

Use four optical-study units per millimetre. +Y is the optical axis.
The shell is aligned to that axis using the same normal as model.objective.
"""

from math import exp, sin

import numpy as np

from motion import (
    Camera,
    Pose,
    air,
    element,
    interpolate,
    opal,
    out,
    ramp,
    soft,
    turn_camera,
)

MAGNIFICATION = 4.0
MOUTH = -8.24
CONTACT = 92.5
X, Z = 67.27, 15.4
PORT = np.array((X, 0.00152 * X**2 + 0.00057 * Z**2 - 0.023 * Z, Z))
SLOPE = 0.00304 * X
LIGHT_FRAMES = 12


def orient() -> np.ndarray:
    x = np.array([1.0, SLOPE, 0.0])
    y = np.array([-SLOPE, 1.0, 0.0054])
    x /= np.linalg.norm(x)
    y /= np.linalg.norm(y)
    return np.array([x, y, np.cross(x, y)])


def kick(f: float) -> float:
    t = max(0.0, f - CONTACT)
    return 8.49 * sin(0.464 * t) * exp(-0.224 * t)


def slide(f: float) -> tuple[float, float, float]:
    sleeve = 94.5 * (1 - soft(f, 58.5, 79.8))
    seat = 52 * ramp(f, 82.8, CONTACT) ** 2.25
    shell = 52 + 332 * (1 - out(f, 64, 86.2, 3.33)) + 398 * (1 - soft(f, 59, 68))
    recoil = kick(f)
    return seat + recoil, shell + recoil, sleeve


def dock(f: float) -> tuple[float, np.ndarray]:
    _, position, _ = slide(f)
    return MAGNIFICATION, np.array(
        (0.0, position + MOUTH, 0.0)
    ) - MAGNIFICATION * orient() @ PORT


def approach(f: float) -> Camera:
    start = air(min(f, 61))
    join = soft(f, 61, 73)
    aisle = soft(f, 63, 81)
    seat = soft(f, 84, 94.6)
    square = soft(f, 81.5, 106.4)
    run = soft(f, 100, 132)
    _, shell, _ = slide(f)
    target = opal(f)
    target = turn_camera(target, orient(), tuple(-orient() @ PORT))
    last = np.array(target.aim) * MAGNIFICATION
    last[1] += shell + MOUTH
    aim = interpolate((0.0, -1 + 17 * aisle + 28 * seat, 0.4 * (1 - aisle)), last, run)
    width = 84 - 8.4 * aisle - 17.4 * seat
    length = 218 - 9.1 * aisle - 39 * seat

    def blend(a: float, b: float, c: float) -> float:
        return ((1 - join) * a + join * b) * (1 - run) + c * run

    return Camera(
        interpolate(start.aim, aim, join),
        blend(start.width, width, target.width * MAGNIFICATION),
        blend(start.distance, length, target.distance * MAGNIFICATION),
        blend(start.az, 57 - 9 * aisle - 44 * square, target.az),
        blend(start.el, -9 + 17.4 * aisle - 6.8 * square, target.el),
        blend(start.roll, -18 + 7 * aisle + 4 * square, target.roll),
        blend(
            start.pupil, 1.42 + 0.27 * aisle - 0.96 * seat, target.pupil * MAGNIFICATION
        ),
        blend(
            start.focus,
            -2.35 - 5.2 * aisle + 7.84 * seat,
            target.focus * MAGNIFICATION,
        ),
    )


def installation(f: float) -> tuple[Camera, dict]:
    front, _, sleeve = slide(f)
    poses = {}
    for i in range(23):
        p = element(f, i, 1)
        if i < 11:
            x, y, z = p.shift
            p = Pose((x, y + front, z), p.rotate)
        poses[10 + i] = p
    poses[33] = Pose((0, front + sleeve, 0))
    x, y, z = poses[11].shift
    poses[34] = Pose((x, y + 7.45, z), poses[11].rotate)
    poses[35] = Pose((0, slide(f)[1], 0))
    return approach(f), poses
