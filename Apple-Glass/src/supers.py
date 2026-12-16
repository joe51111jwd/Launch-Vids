"""Motion typography for the opal stage. The masks are supplied at 6K."""

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

from motion import out, ramp, soft

ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Super:
    name: str
    start: int
    stop: int
    height: float
    shift: float = 0.0

    def state(self, frame: int) -> tuple[float, float, float]:
        arrival = soft(frame, self.start, self.start + 15)
        clear = soft(frame, self.stop - 16, self.stop)
        opacity = arrival * (1 - clear)
        rise = 0.027 * (1 - out(frame, self.start, self.start + 23))
        exit_height = soft(frame, self.stop - 42, self.stop - 3)
        y = self.height + rise - self.shift * exit_height - 0.016 * clear
        sheen = ramp(frame, self.start + 2, self.stop - 12)
        return opacity, y, sheen


LINES = (
    Super("invitation", -1, 67, 0.495),
    Super("imager", 207, 296, 0.496, 0.219),
    Super("tints", 1294, 1384, 0.123),
)


def line_at(frame: int) -> Super | None:
    return next((line for line in LINES if line.start < frame < line.stop), None)


@lru_cache(maxsize=6)
def alpha_map(name: str, width: int) -> np.ndarray:
    path = ROOT / "assets/supers" / f"{name}.png"
    coverage = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if coverage is None:
        raise FileNotFoundError(path)
    if width != 6144:
        factor = width / 6144
        coverage = cv2.resize(
            coverage, None, fx=factor, fy=factor, interpolation=cv2.INTER_AREA
        )
    return np.pad(coverage.astype("f4") / 255, ((2, 3), (2, 3)))


def iridescence(h: int, w: int, progress: float, color: bool) -> np.ndarray:
    y, x = np.ogrid[-0.5 : 0.5 : complex(h), 0 : 1 : complex(w)]
    d = x.astype("f4") - (progress * 1.58 - 0.29) + 0.054 * y.astype("f4")
    graphite = np.array([0.109, 0.099, 0.098], "f4")
    violet = np.array([0.443, 0.157, 0.254], "f4")
    ice = np.array([0.514, 0.334, 0.067], "f4")
    pearl = np.array([0.178, 0.266, 0.366], "f4")
    power = 1.0 if color else 0.76
    streak = sum(
        np.exp(-(((d - offset) / width) ** 2))[..., None] * tint
        for offset, width, tint in (
            (-0.096, 0.097, violet),
            (0.019, 0.084, ice),
            (0.113, 0.054, pearl),
        )
    )
    return graphite + power * streak


def title(picture: np.ndarray, frame: int, line: Super) -> None:
    opacity, center, progress = line.state(frame)
    H, W = picture.shape[:2]
    mask = alpha_map(line.name, W)
    h, w = mask.shape
    x, y = 0.5 * (W - w + 1), H * center - 0.5 * (h - 1)
    left, top = int(x), int(y)
    subpixel = np.array([[1, 0, x - left], [0, 1, y - top]], dtype="f4")
    a = cv2.warpAffine(mask, subpixel, (w, h), flags=cv2.INTER_CUBIC)
    a = (a.clip(0, 1) * opacity)[..., None]
    region = picture[top : top + h, left : left + w]
    peak = np.iinfo(picture.dtype).max
    color = iridescence(h, w, progress, line.name == "tints") * peak
    region[:] = np.rint(region * (1 - a) + color * a).astype(picture.dtype)


def white_out(picture: np.ndarray, frame: int, ground: tuple) -> np.ndarray:
    """Send a diffused strip across the last hero frame and bring up the title."""
    if frame < 1613 or frame >= 1646:
        return picture
    w = picture.shape[1]
    if frame < 1632:
        position = np.linspace(0, 1, w, dtype="f4")
        u = ((frame - 1613 - 6 * position) / 12).clip(0, 1)
        a = u**3 * (10 - 15 * u + 6 * u**2)
    else:
        a = np.full(w, 1 - soft(frame, 1630, 1646), "f4")
    a = a[None, :, None]
    blank = np.array(ground, dtype="f4") * a
    for start in range(0, len(picture), 192):
        band = picture[start : start + 192]
        band[:] = np.rint(band * (1 - a) + blank).astype(band.dtype)
    return picture
