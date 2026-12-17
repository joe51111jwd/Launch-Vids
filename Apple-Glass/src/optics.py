"""Free-standing, optically enlarged section of the imager for the two opening shots."""

import numpy as np

from model import ROOT, Model, circle, groove, optic, solid


def sapphire(
    m: Model, index: int, r: float, h: float, sag: float, rear: float, material: int
) -> None:
    m.group = 10 + index
    optic(m, f"Glass {index:02}", material, r, -h / 2, h, sag, rear)
    groove(m, "Edge polish", material, r - 0.022, h * 0.445, 0.0, 224)


def mount(
    m: Model, index: int, r: float, aperture: float, width: float, material: int
) -> None:
    m.group = 10 + index
    solid(
        m,
        "Turned ring",
        material,
        circle(r, 216),
        -width * 0.5,
        width,
        0.063,
        circle(aperture, 216),
    )
    groove(m, "Highlight", 1, r - 0.129, 0.048, -width * 0.5, 240)
    for j in range(4):
        groove(
            m, "Fine lathe", 34, aperture + 0.104 + 0.081 * j, 0.014, -width * 0.5, 240
        )


def radial_path(
    radius: float, angle: float, w: float, depth: float, steps: int = 32
) -> np.ndarray:
    t = np.linspace(angle - 0.5 * w, angle + 0.5 * w, steps)
    theta = np.r_[t, t[::-1]]
    r = np.r_[
        np.full(steps, radius + depth * 0.5), np.full(steps, radius - depth * 0.5)
    ]
    return np.stack((r * np.cos(theta), r * np.sin(theta)), axis=1)


def blades(m: Model) -> None:
    mount(m, 5, 9.51, 7.55, 0.32, 25)
    for j in range(12):
        phi = np.pi * j / 6
        m.group = 15
        solid(
            m,
            "Castle",
            10,
            radial_path(9.06, phi, 0.295, 0.465, 13),
            -0.224,
            0.079,
            0.02,
        )
        solid(
            m, "Dog", 31, radial_path(8.96, phi, 0.103, 0.214, 9), -0.238, 0.079, 0.012
        )
        m.group = 21 + j
        t = np.linspace(-0.225, 0.268, 28)
        edge = np.r_[np.full(28, 7.39), np.full(28, 3.53)]
        theta = np.r_[t + phi, t[::-1] + phi - 0.46]
        path = np.stack((edge * np.cos(theta), edge * np.sin(theta)), axis=1)
        solid(m, "Diaphragm", 30, path, -0.105, 0.111, 0.029)
        pin = circle(0.231, 32) + 6.54 * np.array(
            [np.cos(phi - 0.064), np.sin(phi - 0.064)]
        )
        solid(m, "Follower", 6, pin, -0.156, 0.089, 0.014)


def barrel(m: Model) -> None:
    m.group = 20
    solid(
        m, "Rear barrel", 10, circle(9.42, 240), 0.612, 0.92, 0.065, circle(7.52, 240)
    )
    solid(m, "Sensor trap", 9, circle(9.31, 240), 1.5, 0.295, 0.044)
    for k in range(6):
        groove(m, "Recessed lands", 30, 7.12 - k * 0.317, 0.056, 1.504, 160)
    m.group = 11
    for k in range(48):
        arc = radial_path(9.78, k * np.pi / 24, 0.031, 0.47, 5)
        solid(m, "Knurl", 2, arc, -0.454, 0.093, 0.008)


def cassette(m: Model) -> None:
    # Annular socket and cassette share an axis but move independently.
    m.group = 33
    solid(
        m,
        "Barrel sleeve",
        2,
        circle(10.41, 216),
        -6.88,
        17.86,
        0.143,
        circle(9.786, 216),
    )
    for j in range(4):
        solid(
            m,
            "Barrel land",
            10,
            circle(10.464, 216),
            8.91 - j * 0.582,
            0.28,
            0.051,
            circle(10.296, 216),
        )
    for y in (-5.98, -5.66, 1.87, 5.16):
        groove(m, "Scribed ring", 1, 10.409, 0.043, y)
    m.group = 34
    solid(
        m, "Camera rim", 15, circle(11.16, 216), -8.856, 2.1, 0.19, circle(9.571, 216)
    )
    solid(m, "Trim", 10, circle(10.79, 216), -8.896, 0.194, 0.051, circle(10.34, 216))
    solid(
        m,
        "Status ring",
        5,
        circle(9.964, 216),
        -8.926,
        0.191,
        0.041,
        circle(9.655, 216),
    )
    m.group = 35
    solid(m, "Sensor base", 7, circle(10.73, 216), 11.09, 0.85, 0.12)
    for j in range(3):
        groove(m, "Socket spring", 6, 10.557, 0.068, -6.34 + j * 1.49)
    solid(m, "Socket bed", 10, circle(10.7, 216), 10.92, 0.36, 0.086, circle(8.2, 216))
    for j in range(7):
        a = -0.72 + 0.237 * j
        p = circle(0.586, 32) + (6.81 * np.cos(a), 6.81 * np.sin(a))
        solid(m, "Socket contact", 11, p, 10.89, 0.325, 0.098)


def main() -> None:
    m = Model()
    sapphire(m, 0, 9.52, 0.762, 0.27, -0.12, 29)
    mount(m, 1, 10.14, 8.12, 0.89, 15)
    sapphire(m, 2, 8.38, 1.36, 1.42, -0.9, 23)
    sapphire(m, 3, 8.19, 0.52, -0.56, 2.02, 29)
    mount(m, 4, 8.97, 7.93, 0.42, 2)
    blades(m)
    sapphire(m, 6, 7.78, 0.7, 1.67, 1.68, 24)
    mount(m, 7, 9.24, 7.83, 1.02, 10)
    sapphire(m, 8, 8.2, 1.41, 0.56, -0.44, 23)
    mount(m, 9, 9.64, 7.97, 0.49, 1)
    sapphire(m, 10, 9.34, 1.06, 0.1, 0.16, 29)
    barrel(m)
    cassette(m)
    m.write(ROOT / "build" / "optics")


if __name__ == "__main__":
    main()
