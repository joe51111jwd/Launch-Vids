"""The long cut uses a 50 Hz master clock. All source frames are zero based."""

from dataclasses import dataclass, replace
from math import cos, exp, radians, sin

import numpy as np

from chroma import Arc, color_camera, variant
from insertion import approach, installation
from motion import (
    HINGE,
    Camera,
    Pose,
    centered,
    element,
    interpolate,
    match_profile,
    opal,
    orbit,
    out,
    ramp,
    rotation,
    soft,
    sound,
    suspended,
    turn_camera,
    unfold,
)

RATE = 50
BEAT = 24
END = 72 * BEAT
LOCK = 20 * BEAT
CHIP = np.array([65.803, 27.182, 13.17])
MIRROR = np.array([72.639, 26.393, 13.264])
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
    Take("03_Inscription", 600, 720, 4),
    Take("04_Release", 780, 946, 5),
    Take("05_Palette", TINT_FRAME, TINT_END, 8),
    Take("06_Clear", 1440, 1458, 8),
    Take("07_Mirror", 576, 600, 3),
)


def source_frame(f: int) -> int | None:
    if not 0 <= f < END:
        raise ValueError("Frame outside extended cut")
    if f < TAKES[0].first:
        return TAKES[0].first
    if TAKES[0].stop <= f < TAKES[1].first:
        return TAKES[0].stop - 1
    if 400 <= f < 576:
        return f - 295
    if 720 <= f < 792:
        return f - 384
    if 936 <= f < TINT_FRAME:
        return f - 528
    if TINT_END <= f < END:
        return f - 624
    return None


def overlap(f: int) -> float:
    """Weight for the second light in the three physically matched exposure handles."""
    if 780 <= f < 792:
        return soft(f, 779, 792)
    if 936 <= f < 946:
        return soft(f, 935, 946)
    if 1440 <= f < 1458:
        return soft(f, 1439, 1458)
    return 0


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


def normal_basis(dx: float, dz: float, sign: float) -> np.ndarray:
    x = np.array((dx, 1, dz)) * sign
    x /= np.linalg.norm(x)
    y = np.array((-1, dx, 0)) * sign
    y /= np.linalg.norm(y)
    return np.array((x, y, np.cross(x, y))).T


def registered(cam: Camera) -> Camera:
    """Transfer the eyeline between the two real die-cut marks."""
    outer = normal_basis(0.062, -0.023, 1)
    inner = normal_basis(0.042535, -0.02575, -1)
    rot = inner @ outer.T
    aligned = turn_camera(cam, rot, (0, 0, 0))
    scale = 0.433
    aim = CHIP + scale * rot @ (np.array(cam.aim) - MIRROR)
    return replace(
        aligned,
        aim=tuple(aim),
        distance=cam.distance * scale,
        width=cam.width * scale,
        pupil=0.37,
        focus=0.06,
    )


def inscription(f: float) -> Camera:
    # The post-exposure section follows the die edges, never a mirrored photograph.
    ref = min(158.5, (f - 295) * 0.5) + 1.75 * (1 - exp(-max(0, f - 612) / 3.5))
    start = registered(opal(ref))
    detail = Camera((65.89, 27.81, 13.32), 14.2, 99.1, -86.42, 3.7, -4.3, 0.605, 0.14)
    close = camera_mix(start, detail, soft(f, 609, 658), True)
    far = sound(max(158.0, (f - 384) * 0.5))
    return camera_mix(close, far, soft(f, 643, 720), True)


def arm_camera(cam: Camera, angle: float) -> Camera:
    base = rotation((0, 0, angle))
    return turn_camera(cam, base, tuple(HINGE_PT - base @ HINGE_PT))


def projected_dial(fold: float) -> np.ndarray:
    return rotation((0, 0, fold)) @ (DIAL - HINGE_PT) + HINGE_PT


def release(f: float, hull: np.ndarray) -> tuple[Camera, Pose, float]:
    """The eyeline stays on the speaker as the lens pulls up and over the brow."""
    f0 = (f - 384) * 0.5
    tail = (f - 528) * 0.5
    fold = 62.5 * (1 - soft(tail, 205.2, 228.0))
    source = arm_camera(sound(min(206.5, f0)), fold)
    zoom = soft(f, 797, 921)
    lift = soft(f, 796, 862)
    spin = soft(f, 826, 923)
    follow = soft(f, 848, 930)
    aim = projected_dial(fold)
    grazing = Camera(
        tuple(aim),
        19.08 + 51 * zoom,
        223 + 137 * zoom,
        -32.1 + 57 * spin,
        8.92 + 24.1 * lift,
        -7.85 + 0.86 * spin,
        0.42 + 0.47 * zoom,
        -0.63,
    )
    pan = camera_mix(source, grazing, soft(f, 795, 824))
    target = unfold(max(196.0, tail), hull)
    cam = camera_mix(pan, target, follow)
    oriented, body = match_profile(cam)
    return oriented, body, fold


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


def clear(f: float, hull: np.ndarray) -> tuple[Camera, list[Arc]]:
    """Keep the four receding filters in perspective as the front pair turns."""
    frame = (f - 624) / 2
    if frame < 408:
        return color_camera(frame), [variant(frame, k) for k in range(5)]
    cam, opal_pose = suspended(frame, hull)
    arcs = []
    for k in range(5):
        arc = variant(408, k)
        origin = cam.position + arc.scale * (np.array(opal_pose.shift) - cam.position)
        arcs.append(replace(arc, origin=origin))
    return cam, arcs


def inlay(f: float, outer: bool) -> Camera:
    """Cross the temple on the frame where metal covers the sensor."""
    ref = (f - 295) / 2
    cam = opal(ref) if outer else inscription(f)
    rate = ramp(f, 576, 600) if outer else 1 - ramp(f, 600, 632)
    scale = 1 if outer else 0.433
    body = MIRROR if outer else CHIP
    direction = 1 if outer else -1
    aim = body + scale * np.array((0, -0.244 * direction, -0.561))
    travel = 0.40 * rate**2.7 + 0.60 * soft(rate, 0.17, 1.115)
    center = soft(rate, 0, 0.94)
    throat = 2.855 if outer else 3.142
    width = cam.width * (throat * scale / cam.width) ** travel
    distance = cam.distance * (17 * scale / cam.distance) ** travel
    return replace(
        cam,
        aim=interpolate(cam.aim, tuple(aim), center),
        width=width,
        distance=distance,
        focus=cam.focus * (1 - center),
        pupil=cam.pupil * (1 - center) + 0.081 * scale * center,
    )
