"""The long cut uses a 50 Hz master clock. All source frames are zero based."""

from dataclasses import dataclass, replace
from math import cos, exp, radians, sin

import numpy as np

from chroma import color_camera, variant
from insertion import approach, installation
from motion import (
    HINGE,
    Camera,
    Pose,
    centered,
    element,
    interpolate,
    opal,
    orbit,
    out,
    ramp,
    rotation,
    soft,
    sound,
    turn_camera,
    unfold,
)

RATE = 50
BEAT = 24
END = 72 * BEAT
LOCK = 20 * BEAT
CONTROL = (69.6765, 39.017, 19.234)
DIAL = np.array([66.5, 73.0, 12.37])
HINGE_PT = np.array(HINGE)
CARRIER = Pose((0, -75, 0), (0, -90, 0))
TINT_FRAME = 1272
TINT_END = 1404


@dataclass(frozen=True)
class Take:
    name: str
    first: int
    stop: int
    lighting: int

    def contains(self, f: int) -> bool:
        return self.first <= f < self.stop


TAKES = (
    Take("01_Descent", 65, 214, 9),
    Take("02_Elements", 252, 400, 1),
    Take("03_Tracking", 576, 936, 4),
    Take("04_Palette", TINT_FRAME, TINT_END, 8),
    Take("05_Look", 1440, 1585, 9),
)


def source_frame(f: int) -> int | None:
    if not 0 <= f < END:
        raise ValueError("Frame outside extended cut")
    if 400 <= f < 576:
        return f - 295
    if 936 <= f < TINT_FRAME:
        return f - 528
    if TINT_END <= f < 1440 or 1632 <= f < END:
        return f - 624
    return None


def negative(f: int) -> int:
    if f < 65:
        return 65
    if 214 <= f < 252:
        return 213
    if 1585 <= f < 1632:
        return 1584
    return f


def camera_mix(a: Camera, b: Camera, w: float, optical: bool = False) -> Camera:
    def linear(left: float, right: float) -> float:
        return left + (right - left) * w

    def distance(left: float, right: float) -> float:
        if optical:
            return float(np.exp(linear(np.log(left), np.log(right))))
        return linear(left, right)

    return Camera(
        interpolate(a.aim, b.aim, w),
        distance(a.width, b.width),
        distance(a.distance, b.distance),
        linear(a.az, b.az),
        linear(a.el, b.el),
        linear(a.roll, b.roll),
        linear(a.pupil, b.pupil),
        linear(a.focus, b.focus),
    )


def vertical(cam: Camera, distance: float) -> Camera:
    direction = orbit(cam.az, cam.el)
    right = np.array((cos(radians(cam.az)), sin(radians(cam.az)), 0))
    r = radians(cam.roll)
    up = np.cross(direction, right) * cos(r) - right * sin(r)
    return replace(
        cam, aim=tuple(np.asarray(cam.aim) + distance * up * cam.width * 9 / 16)
    )


def descent(f: float, hull: np.ndarray) -> tuple[Camera, Pose]:
    a = ramp(f, 49, 103)
    arrival = (1 - a * a) ** 3
    spring = max(0, f - 90)
    bob = 0.0165 * sin(spring * 0.137) * exp(-spring * 0.069)
    flight = soft(f, 48, 179)
    departure = ramp(f, 173, 217) ** 2.85
    width = 274 - 57 * out(f, 53, 179, 1.8) + 21 * departure
    cam = Camera(
        (0, 0, 0),
        width,
        1060 - 360 * flight,
        -9.0 + 12.8 * flight,
        4.9 + 32.45 * flight + 10 * departure,
        87.3 + 4.1 * flight,
        1.12 + 0.42 * flight,
        -30,
    )
    cam = centered(cam, CARRIER.apply(hull))
    cam = vertical(cam, -1.13 * arrival + bob + 1.14 * departure + 0.012)
    return cam, CARRIER


def optic_clock(f: float) -> float:
    """Ramp optical separation up to real speed with no reverse travel."""
    if f >= 391:
        return 48 + 0.5 * (f - 391)
    u = ramp(f, 371, 391)
    return 42.75 + (f - 371) * 0.025 + 9.5 * (2.5 * u**4 - 3 * u**5 + u**6)


def optic_motion(f: float) -> tuple[Camera, dict]:
    """Track one physical surface while the rest of the train enters on its axis."""
    end_time = optic_clock(f)
    last_cam = approach(end_time)
    lead = element(end_time, 0, 1)
    lift = (1 - ramp(f, 253, 290)) ** 3
    travel = soft(f, 292, 385)
    roll = soft(f, 276, 366)
    aim = (lead.shift[0], lead.shift[1], lead.shift[2])
    width = 36.7 - 5.65 * out(f, 255, 303) + 2.42 * travel
    initial = Camera(
        aim,
        width,
        125.0,
        89.8 - 25 * roll,
        1.6 - 6 * roll,
        89.2 - 103.2 * roll,
        0.94,
        -4.56 + 2.3 * roll,
    )
    initial = vertical(initial, 0.902 * lift + 0.124 * (1 - soft(f, 283, 321)))
    cam = camera_mix(initial, last_cam, travel)
    frame_up = 0.095 * soft(f, 295, 321) * (1 - soft(f, 321, 350))
    cam = vertical(cam, frame_up)
    poses = {}
    for i in range(23):
        actor = element(end_time, i, 1)
        if i == 0:
            w = soft(f, 305, 360)
            actor = replace(actor, rotate=interpolate((0, 0, 0), actor.rotate, w))
        if 1 <= i <= 10:
            start = 306 + i * 3.51
            distance = (84 + i * 2.7) * (1 - soft(f, start, start + 50))
            actor = replace(
                actor, shift=tuple(np.array(actor.shift) + (0, distance, 0))
            )
        poses[10 + i] = actor
    _, mounts = installation(end_time)
    for key in (33, 34, 35):
        poses[key] = mounts[key]
    x, y, z = poses[11].shift
    poses[34] = Pose((x, y + 7.45, z), poses[11].rotate)
    return cam, poses


def temple(f: float) -> Camera:
    """A single orbit over the metal control, from the outside into the open frame."""
    outside = opal(min((f - 295) / 2, 155))
    inside = sound((f - 384) / 2)
    inside = replace(inside, az=inside.az + 360)
    cap = Camera(CONTROL, 35.6, 138.0, 177.71, 86.24, 0, 1.52, 0.0)
    upper = camera_mix(outside, cap, soft(f, 581, 639))
    level = camera_mix(upper, inside, soft(f, 645, 711))
    aim = interpolate(outside.aim, CONTROL, soft(f, 577, 620))
    aim = interpolate(aim, (66.02, 31.35, 13.49), soft(f, 651, 693))
    aim = interpolate(aim, inside.aim, soft(f, 692, 719))
    yaw = outside.az + (cap.az - outside.az) * soft(f, 594, 643)
    yaw += (inside.az - cap.az) * soft(f, 647, 705)
    rise = soft(f, 583, 643) * (1 - soft(f, 643, 705))
    span = level.width + 3.7 * rise
    return replace(level, aim=aim, az=yaw, width=span)


def driver(f: float) -> Camera:
    """Read the flex traces on the way to the driver, without the old whip pan."""
    run = soft(f, 694, 779)
    ease = soft(f, 723, 792)
    tilt = soft(f, 697, 815)
    y = 31.35 + 42.23 * run - 0.63 * soft(f, 770, 805)
    aim = (65.99 + 0.51 * run, y, 13.49 - 1.12 * run)
    return Camera(
        aim,
        31.9 + 6.25 * run - 21.88 * ease,
        197 + 18 * run - 13 * ease,
        -79.4 - 18.42 * tilt,
        7.3 - 2.53 * run + 4.45 * ease,
        -13.4 + 4.94 * run,
        0.38 - 0.185 * run,
        0.27 - 0.22 * run,
    )


def track(f: float) -> Camera:
    if f >= 704:
        return driver(f)
    cap = temple(f)
    new = driver(f)
    cap = replace(cap, az=cap.az - 360)
    return camera_mix(cap, new, soft(f, 677, 704))


def arm_camera(cam: Camera, angle: float) -> Camera:
    base = rotation((0, 0, angle))
    return turn_camera(cam, base, tuple(HINGE_PT - base @ HINGE_PT))


def projected_dial(fold: float) -> np.ndarray:
    return rotation((0, 0, fold)) @ (DIAL - HINGE_PT) + HINGE_PT


def pull_back(f: float, hull: np.ndarray, fold: float) -> Camera:
    tail = (f - 528) * 0.5
    source = arm_camera(track(f), fold)
    zoom = soft(f, 789, 921)
    lift = soft(f, 805, 869)
    spin = soft(f, 826, 923)
    follow = soft(f, 848, 930)
    grazing = Camera(
        tuple(projected_dial(fold)),
        16.27 + 54 * zoom,
        202 + 158 * zoom,
        -35.32 + 60.32 * spin,
        9.22 + 23.8 * lift,
        -8.46 + 1.46 * spin,
        0.23 + 0.11 * zoom,
        -0.04 - 0.53 * zoom,
    )
    pan = camera_mix(source, grazing, soft(f, 789, 817))
    target = unfold(max(196.0, tail), hull)
    return camera_mix(pan, target, follow)


def release(f: float, hull: np.ndarray) -> tuple[Camera, Pose, float]:
    """Keep the camera and product on a single rig, with the driver as its pivot."""
    if f <= 739:
        cam = track(f)
        focus = soft(f, 576, 608)
        return (
            replace(cam, pupil=cam.pupil * (1 - focus) + min(0.265, cam.pupil) * focus),
            Pose(),
            0.0,
        )
    fold = 62.5 * soft(f, 750, 789)
    move = soft(f, 761, 866)
    undo = rotation((0, 0, -fold))
    shift = (HINGE_PT - undo @ HINGE_PT) * (1 - move) + (0, 0, 75 * move)
    body = Pose(tuple(shift), (-90.0 * move, 0.0, 90.0 * move - fold * (1 - move)))
    cam = pull_back(f, hull, fold)
    sharp = 1 - soft(f, 903, 933)
    cam = replace(cam, pupil=cam.pupil * (1 - sharp) + min(0.265, cam.pupil) * sharp)
    return turn_camera(cam, rotation(body.rotate), body.shift), body, fold


def fan_time(f: float) -> float:
    """A single rest for five finishes, with equal entry and exit velocities."""
    a = f - TINT_FRAME
    if a < 0:
        return 372.0 + a / 2
    if a > TINT_END - TINT_FRAME:
        return 390.0 + (f - TINT_END) / 2

    # Integral of a smooth taper to the held pose.
    def ease_in(x: float) -> float:
        u = ramp(x, 0, 27)
        slow = 2.25 / 52.5
        return (0.5 - slow) * 27 * (u - 2.5 * u**4 + 3 * u**5 - u**6) + slow * x

    return 372 + ease_in(a) if a <= 66 else 390 - ease_in(132 - a)


def palette(f: float) -> tuple[Camera, list]:
    local = fan_time(f)
    cam = color_camera(local)
    room = soft(f, 1272, 1312) * (1 - soft(f, 1365, 1404))
    cam = vertical(replace(cam, width=cam.width + 94 * room), 0.079 * room)
    return cam, [variant(local, k) for k in range(5)]


def look(f: float) -> tuple[Camera, float]:
    """Hold the face dead square. One axial draw back reveals the full word."""
    beat = soft(f, 1440, 1488)
    reveal = soft(f, 1485, 1536)
    arrive = soft(f, 1480, 1534)
    cam = color_camera(408)
    return replace(
        cam,
        width=194 - 8 * beat + 126 * reveal + 2.0 * soft(f, 1529, 1584),
        distance=2130 + 177 * reveal,
        pupil=0.192,
        focus=-10 - 56 * arrive,
    ), -0.16 * soft(f, 1440, 1512)


def letters(f: float) -> float:
    return 82.2 + 37.6 * (1 - soft(f, 1481, 1536))
