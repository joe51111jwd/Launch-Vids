"""The edit. Time in 25 fps frames, distance in millimetres, rotation in degrees."""

from dataclasses import dataclass, replace
from math import asin, atan2, cos, degrees, exp, pi, radians, sin

import numpy as np

FPS = 25
CUTS = (0, 36, 60, 132, 168, 204, 240, 288, 336, 408, 504, 552)
SHOTS = (
    "Edge",
    "Air",
    "Snap",
    "Opal",
    "Sound",
    "Pivot",
    "Portrait",
    "Finishes",
    "Fan",
    "Orbit",
    "Glass",
)
CENTRES = (-8.50, -7.45, -4.62, -3.48, -0.78, -0.18, 2.18, 4.94, 6.912, 8.13, 9.17)
HINGE = (68.65, 15.30, 13.56)
CORNER = (67.27, 6.507, 15.40)


def ramp(x: float, a: float = 0.0, b: float = 1.0) -> float:
    return min(1.0, max(0.0, (x - a) / (b - a)))


def ease(x: float, a: float = 0.0, b: float = 1.0) -> float:
    t = ramp(x, a, b)
    return t * t * (3.0 - 2.0 * t)


def soft(x: float, a: float, b: float) -> float:
    t = ramp(x, a, b)
    return t * t * t * (10 + t * (6 * t - 15))


def out(x: float, a: float, b: float, power: float = 3.0) -> float:
    return 1 - (1 - ramp(x, a, b)) ** power


def interpolate(a: tuple, b: tuple, w: float) -> tuple:
    return tuple(x + (y - x) * w for x, y in zip(a, b))


def orbit(az: float, el: float) -> np.ndarray:
    a, b = radians(az), radians(el)
    return np.array((sin(a) * cos(b), -cos(a) * cos(b), sin(b)))


def rotation(euler: tuple) -> np.ndarray:
    x, y, z = (radians(v) for v in euler)
    rx = np.array([[1, 0, 0], [0, cos(x), -sin(x)], [0, sin(x), cos(x)]])
    ry = np.array([[cos(y), 0, sin(y)], [0, 1, 0], [-sin(y), 0, cos(y)]])
    rz = np.array([[cos(z), -sin(z), 0], [sin(z), cos(z), 0], [0, 0, 1]])
    return rz @ ry @ rx


@dataclass(frozen=True)
class Camera:
    aim: tuple
    width: float
    distance: float
    az: float
    el: float
    roll: float
    pupil: float
    focus: float = 0.0

    @property
    def position(self) -> np.ndarray:
        return np.asarray(self.aim) + self.distance * orbit(self.az, self.el)

    def project(self, p: np.ndarray) -> np.ndarray:
        z = orbit(self.az, self.el)
        x = np.array([cos(radians(self.az)), sin(radians(self.az)), 0.0])
        y = np.cross(z, x)
        r = radians(self.roll)
        q = np.asarray(p) - self.position
        axes = np.array([x * cos(r) + y * sin(r), y * cos(r) - x * sin(r)])
        return (
            (q @ axes.T)
            * (self.distance / self.width)
            / np.maximum(1e-6, -q @ z)[..., None]
        )


@dataclass(frozen=True)
class Pose:
    shift: tuple = (0, 0, 0)
    rotate: tuple = (0, 0, 0)
    size: float = 1.0

    def apply(self, p: np.ndarray) -> np.ndarray:
        return (p * self.size) @ rotation(self.rotate).T + self.shift


def shot_index(frame: float) -> int:
    if frame < 0 or frame >= CUTS[-1]:
        raise ValueError("Frame outside the film")
    return int(np.searchsorted(CUTS, frame, "right") - 1)


def edge(f: float) -> Camera:
    drift = out(f, -1, 17, 2.7)
    roll = soft(f, 9, 39)
    zoom = soft(f, 17, 41)
    aim = (0, 0.02, -3.55 * (1 - drift) + 8.13 * zoom)
    return Camera(
        aim,
        43 - 9 * drift - 23 * zoom,
        120 - 86 * zoom,
        89.9 - 28 * roll,
        2 + 6 * roll,
        90 - 43 * roll,
        0.72 - 0.31 * zoom,
        -7.1 + 3.7 * roll + 1.75 * zoom,
    )


def air(f: float) -> Camera:
    move = out(f, 34, 75, 2.1)
    turn = soft(f, 61, 85.5)
    close = soft(f, 68, 86.0)
    wide = out(f, 36, 54, 2.28)
    aim = (0, -1 - 7.62 * close, 0.4 * (1 - close))
    return Camera(
        aim,
        44 + 51 * wide - 12 * move - 68 * close,
        141 + 77 * wide - 163 * close,
        78 - 21 * move - 56 * turn,
        12 - 21 * move + 9 * turn,
        3 - 21 * move + 16 * turn,
        1.418 - 1.108 * close,
        -2.35 + 3.15 * close,
    )


def opal(f: float) -> Camera:
    f += 1.952 * sin(2 * pi * (f - 132) / 36.0)
    t = out(f, 129, 175, 2.2)
    u = soft(f, 146, 178)
    fade = soft(f, 153, 173)
    aim = (72.67, 12.9 + 17.56 * t + 12.8 * fade, 13.07 + 1.62 * u)
    return Camera(
        aim,
        35.6 - 13.7 * t + 11.1 * u,
        124 - 36 * t + 25 * u,
        50 + 55 * t + 7 * u,
        22 - 18 * t + 7 * u,
        -22 + 10 * t + 8 * u,
        2.36 - 0.8 * t,
        -0.12 + 0.5 * fade,
    )


def sound(f: float) -> Camera:
    glide = soft(f, 158, 190)
    snap = soft(f, 175, 190.9)
    t = out(f, 164, 214, 1.78)
    drift = soft(f, 187, 213)
    y = 31.35 + 6.68 * glide + 35.76 * snap - 1.04 * drift
    aim = (65.8 + 0.84 * glide, y, 13.4 - 1.02 * glide + 0.29 * drift)
    return Camera(
        aim,
        30.75 + 3.73 * glide - 16.02 * snap - 2.18 * drift,
        198 + 19 * glide - 16 * drift,
        -75.6 - 14.7 * t - 8.9 * drift,
        7.88 - 3.08 * glide + 4.44 * drift,
        -13.4 + 6.5 * glide - 1.65 * drift,
        1.54 - 0.953 * glide - 0.19 * drift,
        0.33 - 0.37 * glide + 0.12 * drift,
    )


def centered(camera: Camera, points: np.ndarray, height: float = 0.0) -> Camera:
    uv = camera.project(points)
    diff = 0.5 * (uv.min(0) + uv.max(0)) + (0, height)
    z = orbit(camera.az, camera.el)
    x = np.array((cos(radians(camera.az)), sin(radians(camera.az)), 0))
    y = np.cross(z, x)
    r = radians(camera.roll)
    offset = (x * cos(r) + y * sin(r)) * diff[0] + (y * cos(r) - x * sin(r)) * diff[1]
    return replace(
        camera, aim=tuple(np.array(camera.aim) + offset * camera.width * 0.947)
    )


def unfold(f: float, hull: np.ndarray) -> Camera:
    # Keep one azimuth direction from the opening hinge to the left inlay.
    open_arm = soft(f, 201, 232)
    track = soft(f, 195, 286)
    push = soft(f, 252, 288)
    flank = soft(f, 245, 287)
    yaw = 25 - 115 * track
    height = (29 - 18 * open_arm) * (1 - flank)
    roll = -7 + 12 * track
    width = 77 + 134 * open_arm + 7 * track - 190 * push
    cam = Camera(
        (0.0, 42.0, 0.0),
        width,
        371 + 411 * open_arm + 1348 * flank,
        yaw,
        height,
        roll,
        1.16 + 1.85 * open_arm - 2.818 * push,
        -6 - 24 * open_arm - 40 * push,
    )
    tracked = centered(cam, hull, 0.009)
    start = (57.94, 18.2, 12.3)
    whole = interpolate(start, tracked.aim, open_arm)
    # At the cut the inlay fills exactly the same pixels as the centre pair.
    return replace(cam, aim=interpolate(whole, (0.0, 26.38, 13.29), push))


def match_profile(cam: Camera) -> tuple[Camera, Pose]:
    from chroma import PROFILE

    head = Pose((0.0, 0.0, 75.0), (-90.0, 0.0, 90.0))
    return turn_camera(cam, PROFILE, head.shift), head


def turn_camera(cam: Camera, basis: np.ndarray, offset: tuple) -> Camera:
    direction = orbit(cam.az, cam.el)
    x = np.array((cos(radians(cam.az)), sin(radians(cam.az)), 0))
    y = np.cross(direction, x)
    horizontal = basis @ (x * cos(radians(cam.roll)) + y * sin(radians(cam.roll)))
    forward = basis @ direction
    az = atan2(forward[0], -forward[1])
    el = asin(float(forward[2]))
    right = np.array((cos(az), sin(az), 0))
    roll = atan2(horizontal @ np.cross(forward, right), horizontal @ right)
    return replace(
        cam,
        aim=tuple(basis @ cam.aim + offset),
        az=degrees(az),
        el=degrees(el),
        roll=degrees(roll),
    )


def suspended(f: float, hull: np.ndarray) -> tuple[Camera, Pose]:
    # Keep the centre rig and the studio in precisely the orientation of the fan.
    head = Pose((0.0, -75.0, 0.0), (0.0, -90.0, 0.0))
    turn = soft(f, 408, 448)
    close = soft(f, 444, 497)
    pass_over = soft(f, 408, 432)
    around = soft(f, 431, 475)
    settle = soft(f, 472, 499)
    yaw = -14.1 * pass_over + 16.7 * around - 2.6 * settle
    elevation = 40.2 * (turn - close)
    roll = 90 + 3.4 * pass_over - 6.2 * around + 2.8 * settle
    width = 194 + 54 * turn - 54 * close
    distance = 2130 - 1450 * soft(f, 408, 442) + 829 * close
    points = head.apply(hull)
    cam = Camera(
        (0.0, 0.0, 0.0),
        width,
        distance,
        yaw,
        elevation,
        roll,
        0.192 + 1.68 * turn - 1.15 * close,
        -10,
    )
    follow = soft(f, 408, 430)
    aim = centered(cam, points, -0.012 * turn * (1 - close)).aim
    aim = interpolate(cam.aim, aim, follow)
    focus = (np.array(aim) - head.apply(np.array(CORNER))) @ orbit(yaw, elevation) + 6.0
    return replace(cam, aim=aim, focus=-10 + (focus + 10) * follow), head


def diaphragm(f: float, j: int) -> Pose:
    start = 36.2 + j * 0.37
    radius = out(f, start, start + 14, 2.1) * (1 - soft(f, 62 + j * 0.21, 75))
    distance = (4.61 + 0.55 * cos(j * 2.62)) * radius
    angle = pi * j / 6 - 0.28 - 0.25 * radius
    return Pose(
        (distance * cos(angle), -0.466 * radius, distance * sin(angle)),
        (0, -14 * radius, 0),
    )


def element(f: float, i: int, shot: int) -> Pose:
    if shot == 0:
        if i != 0:
            return Pose((0.0, 350.0 + i * 18.0, 0.0))
        drift = out(f, 0, 11, 2.45)
        return Pose((0.0, 0.0, 0.0), (0, 46 * drift, 0), 0.035 + 0.965 * drift)
    if i >= 11:
        return diaphragm(f, i - 11)
    j = i - 5
    # Stagger lateral separation and reunite along a single optical axis.
    start = 35.39 + (5 - abs(j)) * 0.407
    throw = out(f, start, start + 18, 2.5)
    close = soft(f, 63.2 + abs(j) * 0.56, 77.8 + abs(j) * 0.5)
    separation = throw * (1 - close)
    twist = separation * (1 - 0.45 * ease(f, 49, 68))
    depth = CENTRES[i] + (j * 4.88 + 0.24 * sin(i * 2.6)) * separation
    shift = (1.63 * sin(i * 1.8) * twist, depth, 2.04 * cos(i * 2.87) * twist)
    spin = (f - 35) * 1.22
    if i == 5:
        spin = 57 * out(f, 34, 52, 2.48) + 0.38 * (f - 35) + 78 * soft(f, 61, 79)
    angles = (8.8 * sin(i * 1.68) * twist, spin, 7.35 * cos(i * 2.8) * twist)
    return Pose(shift, angles)


def evaluate(shot: int, f: float, hull: np.ndarray | None = None) -> tuple:
    if shot in (1, 2):
        from insertion import installation

        return installation(f)
    if shot == 0:
        return edge(f), {10 + i: element(f, i, shot) for i in range(23)}
    right = left = 0.0
    body = Pose()
    if shot == 5:
        right = 62.5 * (1 - soft(f, 205.2, 228.0)) - 1.12 * exp(
            -(((f - 227.9) / 1.25) ** 2)
        )
    if shot == 9:
        camera, body = suspended(f, hull)
    elif shot in (5, 6):
        camera, body = match_profile(unfold(f, hull))
    elif shot == 10:
        camera = Camera((0, 0, 0), 160, 400, 0, 0, 0, 0)
    elif shot in (7, 8):
        from chroma import color_camera

        camera = color_camera(f)
    else:
        camera = (opal, sound)[shot - 3](f)
    return camera, {
        0: body,
        1: Pose(HINGE, (0, 0, right)),
        2: Pose((-HINGE[0], *HINGE[1:]), (0, 0, -left)),
    }
