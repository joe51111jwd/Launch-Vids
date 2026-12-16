"""Drive electronics below the inner face of each frosted temple. Dimensions in mm."""

import json

import numpy as np

from model import ROOT, Model, circle, smooth_ring, solid, stem_shape


class Inboard:
    def __init__(self, model: Model, side: int) -> None:
        self.model = model
        self.side = side

    def locate(self, y: float) -> None:
        before, center, after = stem_shape(np.array([y - 0.1, y, y + 0.1]))
        x, z, half, _ = center
        dx, dz, dw, _ = (after - before) * 5
        slope = dx - dw
        s = self.side
        self.model.axes(
            (s * (x - half), y, z), (s * slope, 1, dz), (s, -slope, 0), (0, -dz, 1)
        )

    def panel(
        self,
        name: str,
        mat: int,
        y: float,
        z: float,
        w: float,
        h: float,
        r: float,
        front: float,
        depth: float,
    ) -> None:
        self.locate(y)
        p = smooth_ring(w, h, r, 36 if w > 3 else 24) + (0, z)
        solid(self.model, name, mat, p, front, depth, min(0.14, 0.54 * r, 0.38 * depth))

    def stud(self, y: float, z: float) -> None:
        self.locate(y)
        for mat, r, depth in ((10, 0.46, 0.51), (6, 0.367, 0.38), (7, 0.138, 0.35)):
            p = circle(r, 6 if mat == 7 else 32) + (0, z)
            solid(self.model, "Carrier rivet", mat, p, depth, 0.16, 0.026)

    def etch(self) -> None:
        self.locate(27.19)
        for path in json.loads((ROOT / "build/mark.json").read_text()):
            pts = np.asarray(path) * (-self.side * 0.433, 0.433) + (0.0, -0.1)
            self.model.face("Etched insignia", 6, [pts], 0.222)
        self.model.face("Pin one", 6, [circle(0.128, 28) + (-2.6, 1.78)], 0.221)

    def processor(self) -> None:
        self.panel("Ceramic logic board", 17, 31.73, 0, 24.32, 8.1, 1.16, 1.04, 1.02)
        self.panel("Die substrate", 7, 27.19, -0.1, 8.54, 7.14, 1.12, 0.68, 0.47)
        self.panel("Shield flange", 6, 27.19, -0.1, 7.97, 6.48, 0.95, 0.43, 0.32)
        self.panel("Graphite package", 10, 27.19, -0.1, 7.54, 6.04, 0.76, 0.275, 0.26)
        self.panel("Die lid", 15, 27.19, -0.1, 6.91, 5.4, 0.61, 0.228, 0.15)
        self.etch()
        for y in (20.83, 42.65):
            for z in (-2.95, 2.95):
                self.stud(y, z)
        for i in range(7):
            self.panel(
                "Via finger", 11, 21.48, (i - 3) * 0.634, 1.64, 0.25, 0.114, 0.54, 0.53
            )
        for j in range(4):
            self.passive(32.44, 1.96 - 1.275 * j)
        self.shields()

    def shields(self) -> None:
        for j in range(2):
            self.panel(
                "RF foot", 7, 37.22, 1.75 - 3.52 * j, 6.63, 3.23, 0.6, 0.74, 0.39
            )
            self.panel(
                "RF shield",
                6 if j == 0 else 18,
                37.22,
                1.75 - 3.52 * j,
                6.25,
                2.9,
                0.47,
                0.365,
                0.41,
            )
        for j in range(3):
            self.panel(
                "Shield land", 2, 35.1 + j * 0.58, 1.71, 0.23, 1.44, 0.115, 0.336, 0.045
            )
        self.panel("Seated socket", 10, 41.61, 0, 1.37, 4.5, 0.26, 0.49, 0.58)
        self.panel("Socket latch", 6, 41.48, 0, 0.65, 4.08, 0.18, 0.25, 0.36)

    def passive(self, y: float, z: float) -> None:
        self.panel("Barium ceramic", 16, y, z, 1.28, 0.72, 0.115, 0.463, 0.603)
        for side in (-1, 1):
            self.panel(
                "Tinned end", 1, y + side * 0.545, z, 0.265, 0.762, 0.09, 0.436, 0.63
            )

    def cell(self) -> None:
        self.panel("Folded cell enclosure", 18, 54.9, 0, 19.4, 7.57, 1.16, 0.798, 1.51)
        self.panel("Cell isolation", 10, 54.84, 0, 18.73, 6.97, 1, 0.648, 0.286)
        self.panel("Pouch seam", 6, 54.03, 0, 16.35, 6.62, 0.932, 0.486, 0.325)
        self.panel("Ceramic cell jacket", 19, 54.03, 0, 15.77, 6.06, 0.764, 0.35, 0.185)
        self.panel("Terminal header", 17, 63.18, 0, 1.38, 5.236, 0.43, 0.36, 0.56)
        for j in range(6):
            self.panel(
                "Cell tab", 6, 63.18, (j - 2.5) * 0.758, 0.976, 0.347, 0.117, 0.27, 0.16
            )
        for z in (-2.58, 2.58):
            self.panel("Crimp", 2, 54.12, z, 13.65, 0.107, 0.05, 0.327, 0.046)
        for j in range(5):
            self.panel(
                "Thermal rib",
                6,
                59.45 - j * 0.684,
                0.07,
                0.343,
                3.73,
                0.166,
                0.279,
                0.132,
            )
        self.panel("Thermistor", 17, 48.89, 0.11, 4.01, 3.67, 0.47, 0.254, 0.204)
        self.panel("Thermistor cover", 18, 49.08, 0.11, 3.18, 2.95, 0.338, 0.209, 0.21)
        for j in range(2):
            self.panel(
                "Sensing foil",
                11,
                49.0,
                0.34 - 0.46 * j,
                1.9,
                0.136,
                0.064,
                0.18,
                0.053,
            )
        self.panel("High side", 10, 53.34, 0.11, 3.63, 3.67, 0.37, 0.278, 0.132)
        for j in range(3):
            self.panel(
                "Power gate", 2, 52.28 + j * 1.063, 0.11, 0.88, 3.05, 0.256, 0.207, 0.12
            )
            self.panel(
                "Gate bond",
                6,
                52.28 + j * 1.063,
                -0.96,
                0.575,
                0.376,
                0.11,
                0.178,
                0.04,
            )

    def flex(self) -> None:
        self.locate(45)
        x = np.array([-3.392, -1.32, -1.134, -0.24, -0.054, 1.49, 1.68, 2.55])
        mid = np.array([0.0, 0.0, 0.073, 0.917, 0.99, 0.99, 0.914, 0.0])
        ribbon = np.column_stack([x, mid])
        wall = np.vstack([ribbon - (0.0, 1.697), ribbon[::-1] + (0.0, 1.697)])
        solid(self.model, "Polyimide", 10, wall, 0.493, 0.19, 0.051)
        for j in range(6):
            z = mid + (j - 2.5) * 0.473
            line = np.stack([x, z], axis=1)
            p = np.vstack([line + (0.0, -0.115), line[::-1] + (0.0, 0.115)])
            solid(
                self.model,
                "Copper bridge",
                27 if j in (0, 5) else 11,
                p,
                0.31,
                0.194,
                0.021,
            )
        self.panel("Flex clamp", 2, 45.88, 1.02, 0.622, 3.49, 0.234, 0.24, 0.23)
        self.panel("Flex clamp lip", 1, 45.88, 1.02, 0.222, 3.2, 0.107, 0.214, 0.051)


def circuitry(model: Model, side: int) -> None:
    board = Inboard(model, side)
    board.processor()
    board.cell()
    board.flex()
