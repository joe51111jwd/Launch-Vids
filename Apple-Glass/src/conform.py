"""Conform two Cycles timelines, a clean background under the optical title and the animated titles."""

import argparse
import os
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

from delivery import ROOT
from light_match import exposure_mix
from longform import END, negative, source_frame
from motion import soft
from plates import PROOF_W
from quality import read_frame
from supers import line_at, title

BOUNDS = (
    0,
    252,
    400,
    576,
    720,
    780,
    936,
    1104,
    1272,
    1404,
    1440,
    1500,
    1585,
    1632,
    END,
)
SECTIONS = range(1, len(BOUNDS))


@dataclass(frozen=True)
class Conform:
    raw: Path
    proof: bool

    def path(self, frame: int, kind: str) -> Path:
        names = {
            "old": "offline" if self.proof else "plate",
            "new": "motion" if self.proof else "extension",
            "cut": "screen" if self.proof else "long",
        }
        return self.raw / names[kind] / f"AG_{frame:04}.png"

    def plan(self, f: int) -> tuple[Path, Path | None, float]:
        source = source_frame(f)
        if 214 <= f < 252:
            return self.path(213, "new"), self.path(252, "new"), soft(f, 214, 251)
        if source is None:
            return self.path(negative(f), "new"), None, 0
        return self.path(source, "old"), None, 0

    def composite(
        self, f: int, dest: Path, first: Path, second: Path | None, weight: float
    ) -> None:
        data = read_frame(first)
        w = PROOF_W if self.proof else 6144
        if data.shape != (w * 9 // 16, w, 3) or data.dtype != (
            np.uint8 if self.proof else np.uint16
        ):
            raise ValueError(f"Unexpected precision or resolution in {first}")
        if second is not None:
            data = exposure_mix(data, read_frame(second), weight)
        if line := line_at(f):
            title(data, f, line)
        tmp = dest.with_stem(f"mix_{f:04}")
        if not cv2.imwrite(str(tmp), data, [cv2.IMWRITE_PNG_COMPRESSION, 2]):
            raise OSError(f"Could not write {dest}")
        tmp.replace(dest)

    def make_frame(self, f: int, force: bool = False) -> None:
        a, b, weight = self.plan(f)
        dest = self.path(f, "cut")
        for item in (a, b):
            if item is not None and not item.is_file():
                raise FileNotFoundError(item)
        effect = b is not None or line_at(f)
        if not effect:
            if dest.exists() and dest.samefile(a):
                return
            tmp = dest.with_stem(f"link_{os.getpid()}_{f:04}")
            tmp.hardlink_to(a)
            tmp.replace(dest)
            return
        if (
            dest.exists()
            and not force
            and not dest.samefile(a)
            and all(p.stat().st_mtime < dest.stat().st_mtime for p in (a, b) if p)
        ):
            return
        self.composite(f, dest, a, b, weight)

    def build(self, sections: list[int], force: bool = False) -> None:
        self.path(0, "cut").parent.mkdir(parents=True, exist_ok=True)
        for s in sections:
            if s not in SECTIONS:
                raise ValueError(f"No section {s}")
            first, end = BOUNDS[s - 1 : s + 1]
            print(f"Conforming {first} to {end - 1}", flush=True)
            for f in range(first, end):
                self.make_frame(f, force)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proof", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument(
        "--sections", type=int, nargs="+", choices=SECTIONS, default=list(SECTIONS)
    )
    args = parser.parse_args()
    cv2.setNumThreads(2)
    Conform(ROOT / "raw", args.proof).build(args.sections, args.force)
