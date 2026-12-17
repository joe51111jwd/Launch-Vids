"""Join and verify the Apple Glass 6K ProRes download. Requires Python 3.10 or later."""

import argparse
import hashlib
import os
import re
from pathlib import Path
from typing import BinaryIO


def master_name(short: bool) -> str:
    label = "Apple-Glass" if short else "Apple-Glass-Extended"
    return f"{label}-6K-ProRes-4444-XQ.mov"


def manifest(folder: Path, name: str) -> tuple[str, list[tuple[Path, str]]]:
    records = {}
    for row in (folder / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        if not row.strip():
            continue
        sha, _, key = row.partition("  ")
        if not re.fullmatch(r"[0-9a-f]{64}", sha) or not key or key in records:
            raise ValueError(f"Invalid or duplicate checksum entry for {key!r}")
        records[key] = sha
    parts = sorted(key for key in records if key.startswith(f"{name}."))
    if name not in records or not parts:
        raise ValueError(f"Incomplete checksums for {name}")
    for i, item in enumerate(parts, 1):
        if item != f"{name}.{i:03}":
            raise ValueError(f"Expected {name}.{i:03}, found {item}")
        if not (folder / item).is_file():
            raise FileNotFoundError(f"Download {item} into {folder}")
    return records[name], [(folder / key, records[key]) for key in parts]


def checksum(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        while chunk := source.read(4 << 20):
            digest.update(chunk)
    return digest.hexdigest()


def join(parts: list[tuple[Path, str]], expected: str, output: BinaryIO | None) -> None:
    whole = hashlib.sha256()
    for file, sha in parts:
        digest = hashlib.sha256()
        with file.open("rb") as source:
            while chunk := source.read(4 << 20):
                digest.update(chunk)
                whole.update(chunk)
                if output is not None:
                    output.write(chunk)
        if digest.hexdigest() != sha:
            raise ValueError(f"Checksum mismatch. Download {file.name} again.")
        print(f"Verified {file.name}", flush=True)
    if whole.hexdigest() != expected:
        raise ValueError("Joined file does not match the master checksum")


def assemble(folder: Path, short: bool = False, check: bool = False) -> str:
    path = folder / master_name(short)
    expected, parts = manifest(folder, path.name)
    if check:
        join(parts, expected, None)
        return expected
    if path.exists():
        if checksum(path) == expected:
            return expected
        raise FileExistsError(f"Another movie already exists at {path}. Keep it safe.")
    output = path.open("xb")
    try:
        with output:
            join(parts, expected, output)
            output.flush()
            os.fsync(output.fileno())
        if checksum(path) != expected:
            raise ValueError("Checksum failed after saving the movie")
    except (OSError, ValueError, KeyboardInterrupt):
        path.unlink(missing_ok=True)
        raise
    return expected


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--folder", type=Path, default=Path.cwd(), help="Download folder"
    )
    parser.add_argument(
        "--short", action="store_true", help="Use the 22.08-second assembly"
    )
    parser.add_argument(
        "--check", action="store_true", help="Verify without writing a movie"
    )
    args = parser.parse_args()
    try:
        sha = assemble(args.folder, args.short, args.check)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")
    print(f"Verified SHA-256  {sha}  {master_name(args.short)}")


if __name__ == "__main__":
    main()
