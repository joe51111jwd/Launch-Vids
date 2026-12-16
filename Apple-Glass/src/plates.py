"""Decode the used ranges of the shorter cut, preserving the original frame numbers."""

import argparse
from pathlib import Path

from delivery import RATE, ROOT, TARGETS, audit, execute

RANGES = ((105, 281), (408, 744), (780, 816), (1008, 1104))
# All unchanged shots can pass directly through from the original ProRes file.
HANDLES = ()
PROOF_W = 1152


def inverse(width: int, proof: bool) -> str:
    planar, packed = ("gbrp", "rgb24") if proof else ("gbrp16le", "rgb48be")
    return (
        f"zscale=w={width}:h={width * 9 // 16}:filter=lanczos:param_a=3:"
        "matrixin=709:rangein=limited:matrix=gbr:range=full:dither=none,"
        f"format={planar},format={packed}"
    )


def unpack(root: Path, proof: bool, first: int, stop: int) -> None:
    if not 0 <= first < stop <= 1104:
        raise ValueError("Invalid short assembly range")
    target = TARGETS["share" if proof else "edit"]
    path = root / "masters" / f"Apple-Glass-{target.name}.{target.ext}"
    audit(path, target)
    folder = root / "raw" / ("offline" if proof else "plate")
    folder.mkdir(parents=True, exist_ok=True)
    print(f"Decoding {first} to {stop - 1} in {folder.name}", flush=True)
    fmt = inverse(PROOF_W if proof else target.width, proof)
    execute(
        [
            "-threads",
            "5",
            "-filter_threads",
            "4",
            "-ss",
            f"{first / RATE:.4f}",
            "-i",
            str(path),
            "-an",
            "-frames:v",
            str(stop - first),
            "-vf",
            fmt,
            "-threads",
            "5",
            "-compression_level",
            "2",
            "-start_number",
            str(first),
            "-atomic_writing",
            "1",
            str(folder / "AG_%04d.png"),
        ]
    )
    for i in range(first, stop):
        plate = folder / f"AG_{i:04}.png"
        if not plate.is_file() or plate.stat().st_size < 32:
            raise OSError(f"Missing decoded source {plate}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--proof", action="store_true")
    args = cli.parse_args()
    ranges = RANGES if args.proof else HANDLES
    for start, stop in ranges:
        unpack(ROOT, args.proof, start, stop)
