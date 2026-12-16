"""Visual checks for the optical motion study and the frame sequence."""

import argparse
import json
from pathlib import Path

import cv2
import numpy as np

from motion import CUTS, FPS, SHOTS, shot_index

BASE = Path(__file__).resolve().parents[1]
CROPS = {
    302: (1810, 903),
    371: (2216, 1101),
    211: (1930, 1080),
    103: (1806, 1092),
    615: (2795, 1112),
    673: (2369, 975),
}


def read_frame(path: Path) -> np.ndarray:
    data = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if data is None or data.ndim != 3 or data.shape[2] != 3:
        raise ValueError(f"Invalid frame {path}")
    return data


def image_stats(image: np.ndarray) -> dict:
    flat = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray = flat.astype(np.float32) / (65535.0 if image.dtype == np.uint16 else 255.0)
    edge = cv2.Laplacian(gray, cv2.CV_32F)
    return {
        "p01": round(float(np.percentile(gray, 1)), 5),
        "p99": round(float(np.percentile(gray, 99)), 5),
        "median": round(float(np.median(gray)), 5),
        "edge": round(float(edge.std()), 7),
        "black": round(float((gray <= 0.002).mean()), 6),
        "white": round(float((gray >= 0.998).mean()), 6),
    }


def compare() -> None:
    results = {}
    for frame, (x, y) in CROPS.items():
        direct = read_frame(BASE / "raw/uhd" / f"AG_{frame:04}.png")
        high = read_frame(BASE / "raw/six" / f"AG_{frame:04}.png")
        down = cv2.resize(high, (3840, 2160), interpolation=cv2.INTER_LANCZOS4)
        reg = np.s_[y - 240 : y + 240, x - 338 : x + 338]
        a, b = direct[reg], down[reg]
        pair = np.hstack((a, b))
        path = BASE / "edit" / f"test_{frame:03}.png"
        cv2.imwrite(str(path), np.uint8(np.round(pair / 257.0)))
        results[frame] = {
            "uhd": image_stats(a),
            "down": image_stats(b),
            "residual": float(np.abs(a.astype("f4") - b).mean() / 257),
        }
        print(frame, results[frame], flush=True)
    (BASE / "edit/compare.json").write_text(json.dumps(results, indent=2))


def inspect_pass(folder: Path, rate: int) -> None:
    files = sorted(folder.glob("AG_*.*"))
    reports = {k: [] for k in SHOTS}
    previous = None
    for index, file in enumerate(files):
        n = int(file.stem[3:])
        if n != index:
            raise ValueError(f"Expected {index}, found {n}")
        data = read_frame(file)
        thumb = cv2.resize(data, (384, 216), interpolation=cv2.INTER_AREA)
        delta = (
            float(cv2.absdiff(thumb, previous).mean()) if previous is not None else 0.0
        )
        if thumb.dtype == np.uint16:
            delta /= 257.0
        stats = image_stats(thumb)
        shot = shot_index(index * FPS / rate)
        reports[SHOTS[shot]].append([n, round(delta, 4), stats])
        previous = thumb
    if len(files) != round(CUTS[-1] * rate / FPS):
        raise ValueError(f"Found {len(files)} incomplete frames at {rate} fps")
    for name, entries in reports.items():
        by_delta = sorted(entries[1:], key=lambda x: x[1])
        print(
            name,
            "change",
            by_delta[0][:2],
            by_delta[-1][:2],
            "lights",
            max(item[2]["white"] for item in entries),
        )
    (folder / "measure.json").write_text(json.dumps(reports, indent=1))


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--compare", action="store_true")
    cli.add_argument("--folder", default="move2")
    cli.add_argument("--rate", type=int, default=50)
    args = cli.parse_args()
    cv2.setNumThreads(3)
    if args.compare:
        compare()
        return
    inspect_pass(BASE / "raw" / args.folder, args.rate)


if __name__ == "__main__":
    main()
