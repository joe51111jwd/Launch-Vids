"""Verify picture timing, clean copies, mechanical stems and native render receipts."""

import argparse
import hashlib
import json
import struct
import subprocess
from pathlib import Path

import cv2
import numpy as np
import soundfile as sf

from conform import SECTIONS
from delivery import RATE, ROOT, TARGETS, audit
from long_print import BASE, SHORT, master_path, section, source_start
from longform import END, TAKES
from mix import level

REVIEW = BASE / "review"
SAMPLES = END * (48_000 // RATE)


def checksum(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def packets(path: Path, hashes: bool = False) -> list[dict]:
    entries = "pts_time,duration_time"
    command = ["ffprobe", "-v", "error", "-select_streams", "v:0", "-of", "json"]
    if hashes:
        command.extend(["-show_data_hash", "sha256"])
        entries += ",data_hash"
    command.extend(["-show_entries", f"packet={entries}", str(path)])
    return sorted(
        json.loads(subprocess.check_output(command))["packets"],
        key=lambda row: float(row["pts_time"]),
    )


def validate_clock(rows: list[dict], count: int = END) -> None:
    if len(rows) != count:
        raise ValueError(f"Expected {count} pictures, found {len(rows)}")
    for f, row in enumerate(rows):
        error = abs(float(row["pts_time"]) - f / RATE)
        length = abs(float(row["duration_time"]) - 1 / RATE)
        if error > 0.000001 or length > 0.000001:
            raise ValueError(f"Invalid picture time at frame {f}")


def check_clean(original: list[dict], printed: list[dict]) -> int:
    count = 0
    for s in SECTIONS:
        first = source_start(s)
        if first is None:
            continue
        f, n = section(s)
        for i in range(n):
            if original[first + i]["data_hash"] != printed[f + i]["data_hash"]:
                raise ValueError(f"ProRes packet differs at frame {f + i}")
        count += n
    return count


def frame_log(folder: Path) -> list[dict]:
    recorded = {}
    for line in (folder / "takes.jsonl").read_text().splitlines():
        row = json.loads(line)
        recorded[row["frame"]] = row
    ordered = []
    for take in sorted(TAKES, key=lambda t: t.first):
        for frame in range(take.first, take.stop):
            entry = recorded[frame]
            path = folder / f"AG_{frame:04}.png"
            with path.open("rb") as source:
                head = source.read(26)
            valid = head[:8] == b"\x89PNG\r\n\x1a\n" and struct.unpack(
                ">IIBB", head[16:26]
            ) == (6144, 3456, 16, 2)
            if not valid or entry["bytes"] != path.stat().st_size:
                raise ValueError(f"Damaged render for {take.name} at {frame}")
            if (entry["width"], entry["rate"], entry["stage"], entry["samples"]) != (
                6144,
                50,
                take.name,
                384,
            ):
                raise ValueError(f"Unexpected settings at {frame}")
            ordered.append(entry)
    return ordered


def decode(path: Path) -> list[dict]:
    command = [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-nostdin",
        "-threads",
        "6",
        "-filter_threads",
        "3",
        "-i",
        str(path),
        "-map",
        "0:v:0",
        "-vf",
        "scale=384:216:flags=area,format=rgb24",
        "-fps_mode",
        "passthrough",
        "-f",
        "rawvideo",
        "pipe:1",
        "-map",
        "0:a:0",
        "-f",
        "null",
        "-",
    ]
    previous = None
    frames = []
    with subprocess.Popen(command, stdout=subprocess.PIPE) as process:
        for i in range(END):
            data = process.stdout.read(384 * 216 * 3)
            if len(data) != 384 * 216 * 3:
                raise ValueError(f"Short decode at {path.name}, frame {i}")
            frame = np.frombuffer(data, dtype="u1").reshape(216, 384, 3)
            delta = (
                cv2.mean(cv2.absdiff(frame, previous))[:3]
                if previous is not None
                else (0, 0, 0)
            )
            frames.append(
                {
                    "frame": i,
                    "change": round(sum(delta) / 3, 5),
                    "rgb": [round(x, 3) for x in cv2.mean(frame)[:3]],
                    "contrast": round(
                        float(
                            cv2.meanStdDev(cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY))[1][
                                0, 0
                            ]
                        ),
                        3,
                    ),
                }
            )
            previous = frame
        if process.stdout.read(1) or process.wait():
            raise ValueError(f"Extra frame or decode error in {path.name}")
    return frames


def continuity(frames: list[dict]) -> dict:
    delta = [r["change"] for r in frames]
    if len(delta) != END:
        raise ValueError("Incomplete picture report")
    spot = (
        65,
        214,
        252,
        400,
        576,
        600,
        635,
        720,
        780,
        792,
        936,
        960,
        1104,
        1272,
        1404,
        1440,
        1488,
        1536,
        1585,
        1632,
    )
    isolated = [
        f
        for f in range(1, 1632)
        if delta[f] > max(2.0, 2.65 * (delta[f - 1] + delta[f + 1]) / 2)
    ]
    repeats = [f for f in range(70, 1585) if delta[f] == 0 and delta[f - 1] == 0]
    return {
        "peak_frame": int(np.argmax(delta)),
        "peak_change": max(delta),
        "transition_changes": {f: delta[f] for f in spot},
        "isolated_changes_for_review": isolated,
        "repeated_picture_runs_for_review": repeats,
        "planned_hero_hold": [1584, 1632],
        "flat_title_from": 1632,
        "max_title_change": max(delta[1633:]),
    }


def pcm(path: Path) -> np.ndarray:
    info = sf.info(path)
    if (info.samplerate, info.channels, info.subtype, info.frames) != (
        48_000,
        2,
        "PCM_24",
        SAMPLES,
    ):
        raise ValueError(f"Invalid 24-bit stem {path}")
    return sf.read(path, dtype="float64")[0]


def stems(folder: Path) -> dict:
    music, fx, mix = (
        pcm(folder / (stem + ".wav")) for stem in ("Music", "Sound Design", "Full Mix")
    )
    error = int(np.rint(np.max(np.abs(mix - music - fx)) * 2**23))
    if error > 1:
        raise ValueError(f"Stem sum deviates by {error} quantization steps")
    return {
        "rate": 48000,
        "channels": 2,
        "samples": len(mix),
        "max_stem_error_lsb": error,
        **level(mix),
    }


def soundtrack(path: Path, track: Path) -> dict:
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-xerror",
        "-i",
        str(path),
        "-map",
        "0:a:0",
        "-vn",
        "-threads",
        "2",
        "-f",
        "f32le",
        "pipe:1",
    ]
    data = np.frombuffer(subprocess.check_output(cmd), "<f4").reshape((-1, 2))
    expected = pcm(track)
    if len(data) < len(expected) or len(data) > len(expected) + 1024:
        raise ValueError(f"Incorrect audio length for {path.name}")
    data = data[: len(expected)]
    correlation = float(np.corrcoef(expected.ravel(), data.ravel())[0, 1])
    if not np.isfinite(correlation) or correlation < 0.985:
        raise ValueError(f"Audio mismatch for {path.name}: {correlation}")
    if path.suffix == ".mov" and not np.array_equal(data, expected):
        raise ValueError(f"PCM differs from the mix in {path.name}")
    return {"zero_lag_correlation": round(correlation, 7), **level(data)}


def write(folder: Path, name: str, data: object) -> None:
    dest = folder / f"{name}.json"
    tmp = dest.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1) + "\n")
    tmp.replace(dest)


def review_file(key: str, folder: Path, report: Path, mix: Path) -> dict:
    target = TARGETS[key]
    path = master_path(target, folder)
    print("Checking", path.name, flush=True)
    streams = audit(path, target, END)
    master = key == "edit"
    rows = packets(path, master)
    validate_clock(rows)
    results = {
        "file": path.name,
        "bytes": path.stat().st_size,
        "sha256": checksum(path),
        "frames": len(rows),
        "interval_ms": 1000 / RATE,
        "streams": streams,
        "audio": soundtrack(path, mix / "Full Mix.wav"),
    }
    if master:
        results["copied_prores_packets"] = check_clean(packets(SHORT, True), rows)
    pictures = decode(path)
    results["continuity"] = continuity(pictures)
    if key == "share":
        write(report, "frame_changes", pictures)
    write(report, key, results)
    print(path.name, "verified", results["sha256"], flush=True)
    return results


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--targets", nargs="+", choices=list(TARGETS), default=list(TARGETS)
    )
    cli.add_argument("--folder", type=Path, default=BASE / "masters")
    cli.add_argument("--report", type=Path, default=REVIEW)
    cli.add_argument("--skip-negative", action="store_true")
    args = cli.parse_args()
    report = args.report
    report.mkdir(parents=True, exist_ok=True)
    cv2.setNumThreads(1)
    if not args.skip_negative:
        frames = frame_log(ROOT / "raw/extension")
        write(report, "frames", frames)
        print("Verified", len(frames), "native 6K exposures", flush=True)
    write(report, "audio", stems(BASE / "mix"))
    results = [review_file(k, args.folder, report, BASE / "mix") for k in args.targets]
    if set(args.targets) == set(TARGETS):
        entries = [f"{row['sha256']}  {row['file']}\n" for row in results]
        (report / "masters.sha256").write_text("".join(entries))
        write(report, "delivery", results)


if __name__ == "__main__":
    main()
