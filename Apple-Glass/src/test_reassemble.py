import hashlib
from pathlib import Path

import pytest

from reassemble import assemble, master_name


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def delivery(tmp_path: Path, short: bool) -> tuple[Path, bytes]:
    chunks = [b"sample header bytes", bytes(range(256)) * 19, bytes(5)]
    target = tmp_path / master_name(short)
    records = [f"{sha(b''.join(chunks))}  {target.name}"]
    for n, block in enumerate(chunks, 1):
        file = tmp_path / f"{target.name}.{n:03}"
        file.write_bytes(block)
        records.insert(0, f"{sha(block)}  {file.name}")
    records.append(f"{sha(b'mini')}  Apple-Glass-1080p.mp4")
    (tmp_path / "SHA256SUMS.txt").write_text("\n".join(records) + "\n")
    return target, b"".join(chunks)


@pytest.mark.parametrize("short", [False, True])
def test_reassemble_preserves_exact_file_and_can_verify_again(
    tmp_path: Path, short: bool
) -> None:
    target, expected = delivery(tmp_path, short)
    assert ("Extended" in target.name) != short
    assert assemble(tmp_path, short, check=True) == sha(expected)
    assert not target.exists()
    assert assemble(tmp_path, short) == sha(expected)
    assert target.read_bytes() == expected
    stamp = target.stat().st_mtime_ns
    assert assemble(tmp_path, short) == sha(expected)
    assert target.stat().st_mtime_ns == stamp


def test_reassemble_rejects_damaged_part_without_leaving_movie(tmp_path: Path) -> None:
    target, _ = delivery(tmp_path, False)
    (tmp_path / f"{target.name}.002").write_bytes(b"damaged")
    with pytest.raises(ValueError, match="002"):
        assemble(tmp_path)
    assert not target.exists()


def test_reassemble_never_replaces_a_different_movie(tmp_path: Path) -> None:
    target, _ = delivery(tmp_path, False)
    target.write_bytes(b"earlier edit")
    with pytest.raises(FileExistsError):
        assemble(tmp_path)
    assert target.read_bytes() == b"earlier edit"


@pytest.mark.parametrize(
    "format_error", ["missing", "gap", "duplicate", "bad hash", "empty", "bad full"]
)
def test_reassemble_requires_complete_consistent_manifest(
    tmp_path: Path, format_error: str
) -> None:
    target, body = delivery(tmp_path, False)
    manifest = tmp_path / "SHA256SUMS.txt"
    rows = manifest.read_text().splitlines()
    if format_error == "missing":
        (tmp_path / f"{target.name}.001").unlink()
    elif format_error == "gap":
        del rows[1]
    elif format_error == "duplicate":
        rows.append(rows[0])
    elif format_error == "bad hash":
        rows[0] = "!" + rows[0][1:]
    elif format_error == "empty":
        rows = []
    else:
        rows[3] = rows[3].replace(sha(body), sha(b"other"))
    manifest.write_text("\n".join(rows))
    with pytest.raises((FileNotFoundError, ValueError)):
        assemble(tmp_path)
    assert not target.exists()
