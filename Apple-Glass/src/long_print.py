"""Print the extended film without recompressing unchanged sections of the editing master."""

import argparse
import time
from pathlib import Path

import cv2

from conform import BOUNDS, SECTIONS, Conform
from delivery import (
    RATE,
    ROOT,
    TARGETS,
    Target,
    audit,
    encode_span,
    encoder,
    execute,
    mux,
    tag_video,
)
from longform import END, overlap, source_frame
from plates import PROOF_W
from supers import line_at

BASE = ROOT / "extended"
SCREEN = Target("Motion", PROOF_W, "yuv420p", "h264", "avc1")
SHORT = ROOT / "masters/Apple-Glass-6K-ProRes-4444-XQ.mov"


def section(s: int) -> tuple[int, int]:
    if s not in SECTIONS:
        raise ValueError(f"Unknown section {s}")
    first, stop = BOUNDS[s - 1 : s + 1]
    return first, stop - first


def source_start(s: int) -> int | None:
    """Pass through every unaffected continuous run from the 4444 XQ source."""
    start, count = section(s)
    first = source_frame(start)
    if first is None or start < 400:
        return None
    for i in range(count):
        f = start + i
        if source_frame(f) != first + i or overlap(f) or line_at(f) or 1613 <= f < 1646:
            return None
    return first


def part(t: Target, s: int) -> Path:
    return BASE / "parts" / t.name / f"part-{s:02}.{t.ext}"


def master_path(t: Target, folder: Path) -> Path:
    return folder / f"Apple-Glass-Extended-{t.name}.{t.ext}"


def recode(t: Target) -> list[str]:
    if t.codec == "prores":
        return ["-c:v", "copy", "-tag:v", "ap4x"]
    pipeline = (
        f"zscale=w={t.width}:h={t.height}:filter=lanczos:param_a=3:"
        "matrixin=709:rangein=limited:matrix=709:range=limited:"
        f"dither=error_diffusion,format={t.pixel}"
    )
    return ["-vf", pipeline, *encoder(t)]


def retain(dest: Path, t: Target, first: int, count: int) -> None:
    audit(SHORT, TARGETS["edit"])
    tmp = dest.with_stem(f"{dest.stem}.partial")
    execute(
        [
            "-filter_threads",
            "6",
            "-threads",
            "6",
            "-ss",
            f"{first / RATE:.8f}",
            "-i",
            str(SHORT),
            "-map",
            "0:v:0",
            "-an",
            "-frames:v",
            str(count),
            *recode(t),
            *tag_video(),
            "-map_metadata",
            "-1",
            "-movflags",
            "+write_colr",
            str(tmp),
        ]
    )
    audit(tmp, t, count, False)
    tmp.replace(dest)


def print_section(s: int, targets: list[Target], force: bool) -> None:
    start, count = section(s)
    first = source_start(s)
    directory = ROOT / "raw/long"
    if first is None:
        Conform(ROOT / "raw", False).build([s], force)
        newest = max(
            (directory / f"AG_{k:04}.png").stat().st_mtime
            for k in range(start, start + count)
        )
    else:
        newest = SHORT.stat().st_mtime
    for target in targets:
        dest = part(target, s)
        if not force and dest.exists() and dest.stat().st_mtime > newest:
            audit(dest, target, count, False)
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        clock = time.monotonic()
        print(
            f"Printing {s:02} · {target.name} · {start}–{start + count - 1}", flush=True
        )
        if first is None:
            encode_span(dest, directory, target, start, count)
        else:
            retain(dest, target, first, count)
        print(
            f"Saved {dest.name} · {dest.stat().st_size:,} bytes · {time.monotonic() - clock:.1f} s",
            flush=True,
        )


def publish(t: Target, out: Path) -> Path:
    entries = []
    for index in SECTIONS:
        file = part(t, index)
        _, count = section(index)
        audit(file, t, count, False)
        entries.append(f"file '{file.name}'\nduration {count / RATE:.8f}\n")
    sequence = part(t, 1).parent / "sequence.txt"
    sequence.write_text("".join(entries))
    out.mkdir(parents=True, exist_ok=True)
    return mux(
        sequence,
        BASE / "mix/Full Mix.wav",
        master_path(t, out),
        t,
        END,
        "Apple Glass • Look closer",
    )


def proof(out: Path) -> Path:
    Conform(ROOT / "raw", True).build(list(SECTIONS), True)
    file = part(SCREEN, 1)
    encode_span(file, ROOT / "raw/screen", SCREEN, 0, END)
    script = file.parent / "sequence.txt"
    script.write_text(f"file '{file.name}'\nduration {END / RATE:.8f}\n")
    out.mkdir(parents=True, exist_ok=True)
    return mux(
        script,
        BASE / "mix/Full Mix.wav",
        master_path(SCREEN, out),
        SCREEN,
        END,
        "Apple Glass • Motion proof",
    )


def listen(keys: list[str], masters: Path, out: Path) -> None:
    from alternate import replace_audio

    track = ROOT / "edit/local/long/Full Mix.wav"
    if not track.exists():
        raise FileNotFoundError(
            "Prepare a private mix with long_sound.py --source first"
        )
    for key in keys:
        t = TARGETS[key]
        dest = out / f"Apple-Glass-Extended-Glue-{t.name}.{t.ext}"
        replace_audio(master_path(t, masters), dest, t, track, END)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--targets",
        nargs="+",
        choices=list(TARGETS),
        default=["share", "edit", "full", "uhd"],
    )
    parser.add_argument(
        "--stage", choices=["encode", "join", "both", "proof", "listen"], default="both"
    )
    parser.add_argument(
        "--sections", type=int, nargs="+", choices=SECTIONS, default=list(SECTIONS)
    )
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--out", type=Path, default=BASE / "masters")
    parser.add_argument("--private", type=Path, default=ROOT / "edit/local/long")
    args = parser.parse_args()
    cv2.setNumThreads(3)
    if args.stage == "listen":
        listen(args.targets, args.out, args.private)
        return
    if args.stage == "proof":
        proof(args.out)
        return
    targets = [TARGETS[key] for key in args.targets]
    if args.stage != "join":
        for s in args.sections:
            print_section(s, targets, args.force)
    if args.stage != "encode":
        for t in targets:
            publish(t, args.out)


if __name__ == "__main__":
    main()
