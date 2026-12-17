"""Cross lighting setups on 12 identically framed Cycles exposures, without retiming."""

import argparse
import json
from pathlib import Path

import cv2
import numpy as np

from insertion import LIGHT_FRAMES
from motion import CUTS, soft

ROOT = Path(__file__).resolve().parents[1]


def exposure_mix(left: np.ndarray, right: np.ndarray, weight: float) -> np.ndarray:
    if left.shape != right.shape or left.dtype != right.dtype:
        raise ValueError("The two lighting passes must match in size and precision")
    if left.dtype not in (np.uint8, np.uint16) or not 0.0 <= weight <= 1.0:
        raise ValueError("Expected PNG plates and a normalized blend weight")
    if weight == 0:
        return left
    if weight == 1:
        return right
    peak = float(np.iinfo(left.dtype).max)
    encoded = np.arange(int(peak) + 1, dtype=np.float32) / peak
    lut = np.where(
        encoded <= 0.04045, encoded / 12.92, ((encoded + 0.055) / 1.055) ** 2.4
    )
    data = np.empty_like(left)
    for start in range(0, len(left), 256):
        part = slice(start, start + 256)
        radiance = lut[left[part]] * (1 - weight) + lut[right[part]] * weight
        result = np.where(
            radiance <= 0.0031308,
            radiance * 12.92,
            1.055 * radiance ** (1 / 2.4) - 0.055,
        )
        data[part] = np.rint(result * peak).astype(left.dtype)
    return data


def combine(folder: Path, frame: int, weight: float) -> dict:
    target = folder / f"AG_{frame:04}.png"
    incoming = folder.with_name(f"{folder.name}-in") / target.name
    outgoing = folder.with_name(f"{folder.name}-out") / target.name
    for source in (target, outgoing):
        if not source.is_file():
            raise FileNotFoundError(source)
    if not incoming.exists():
        incoming.parent.mkdir(parents=True, exist_ok=True)
        incoming.hardlink_to(target)
    a, b = (cv2.imread(str(p), cv2.IMREAD_UNCHANGED) for p in (outgoing, incoming))
    if a is None or b is None:
        raise ValueError(f"Unreadable exposure at {frame}")
    adapted = exposure_mix(a, b, weight)
    working = target.with_name(f"match_{frame:04}.png")
    if not cv2.imwrite(str(working), adapted, [cv2.IMWRITE_PNG_COMPRESSION, 2]):
        raise OSError(f"Could not write {working.name}")
    working.replace(target)
    return {"frame": frame, "to_opal": round(weight, 7), "bytes": target.stat().st_size}


def match(folder: Path) -> None:
    reports = []
    for i in range(LIGHT_FRAMES):
        weight = soft(i + 1, 0, LIGHT_FRAMES + 1)
        reports.append(combine(folder, 2 * CUTS[3] + i, weight))
    (folder / "match.json").write_text(json.dumps(reports, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", default="negative")
    cv2.setNumThreads(4)
    match(ROOT / "raw" / parser.parse_args().folder)
