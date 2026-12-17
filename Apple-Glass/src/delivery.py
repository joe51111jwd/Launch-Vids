"""Per-shot picture masters, frame-accurate joins and stereo mux for the 50p finish."""

import argparse
import json
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from motion import CUTS, FPS, SHOTS

ROOT = Path(__file__).resolve().parents[1]
RATE = 50
BOUNDARIES = [k * (RATE // FPS) for k in CUTS]
FRAMES = BOUNDARIES[-1]
STREAM = "codec_name,profile,width,height,codec_tag_string,pix_fmt,r_frame_rate,nb_frames,duration,channels,sample_rate,color_space,color_primaries,color_transfer"


@dataclass(frozen=True)
class Target:
    name: str
    width: int
    pixel: str
    codec: str
    codec_tag: str

    @property
    def ext(self) -> str:
        return "mov" if self.codec == "prores" else "mp4"

    @property
    def height(self) -> int:
        return self.width * 9 // 16


TARGETS = {
    "edit": Target("6K-ProRes-4444-XQ", 6144, "yuv444p10le", "prores", "ap4x"),
    "uhd": Target("4K", 3840, "yuv420p10le", "hevc", "hvc1"),
    "full": Target("6K", 6144, "yuv420p10le", "hevc", "hvc1"),
    "share": Target("1080p", 1920, "yuv420p", "h264", "avc1"),
}


def transform(target: Target) -> str:
    return (
        "format=gbrp16le,zscale="
        f"w={target.width}:h={target.height}:filter=lanczos:param_a=3:"
        "matrixin=gbr:rangein=full:matrix=709:range=limited:"
        f"dither=error_diffusion,format={target.pixel}"
    )


def encoder(target: Target) -> list[str]:
    if target.codec == "prores":
        return [
            "-c:v",
            "prores_ks",
            "-threads",
            "12",
            "-profile:v",
            "5",
            "-vendor",
            "apl0",
            "-alpha_bits",
            "0",
        ]
    if target.codec == "h264":
        return [
            "-c:v",
            "libx264",
            "-threads",
            "16",
            "-preset",
            "slow",
            "-crf",
            "13",
            "-profile:v",
            "high",
            "-level:v",
            "4.2",
            "-g",
            "50",
            "-x264-params",
            "ref=4:bframes=3:aq-mode=3:open-gop=0:vbv-maxrate=55000:vbv-bufsize=55000",
        ]
    params = (
        "log-level=error:pools=26:frame-threads=5:aq-mode=3:no-sao=1:"
        "open-gop=0:cutree=1:keyint=50:min-keyint=5:rc-lookahead=34:"
        "deblock=-1,-1:colorprim=bt709:transfer=bt709:colormatrix=bt709"
    )
    return [
        "-c:v",
        "libx265",
        "-profile:v",
        "main10",
        "-tag:v",
        "hvc1",
        "-crf",
        "12" if target.width == 3840 else "11.5",
        "-preset",
        "slow",
        "-x265-params",
        params,
    ]


def execute(command: list[str]) -> None:
    full = ["ffmpeg", "-loglevel", "error", "-nostdin", "-xerror", "-y", *command]
    subprocess.run(full, check=True)


def tag_video() -> list[str]:
    return [
        "-video_track_timescale",
        "50000",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_range",
        "tv",
    ]


def probe(path: Path) -> list[dict]:
    response = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            f"stream={STREAM}",
            "-of",
            "json",
            str(path),
        ]
    )
    return json.loads(response)["streams"]


def audit(
    path: Path, target: Target, count: int = FRAMES, sound: bool = True
) -> list[dict]:
    streams = probe(path)
    video = streams[0]
    expected = {
        "width": target.width,
        "height": target.height,
        "r_frame_rate": f"{RATE}/1",
        "codec_name": target.codec,
        "codec_tag_string": target.codec_tag,
        "nb_frames": str(count),
        "color_space": "bt709",
        "color_primaries": "bt709",
        "color_transfer": "bt709",
    }
    for key, value in expected.items():
        if video.get(key) != value:
            raise ValueError(f"{path.name} {key} is {video.get(key)}, expected {value}")
    allowed = (
        [target.pixel] if target.codec != "prores" else ["yuv444p10le", "yuv444p12le"]
    )
    if video["pix_fmt"] not in allowed:
        raise ValueError(f"Unexpected decoded precision for {path.name}")
    if len(streams) != 1 + int(sound):
        raise ValueError(f"Unexpected stream count for {path.name}")
    if sound:
        codec = "pcm_s24le" if target.ext == "mov" else "aac"
        if any(
            streams[1][key] != val
            for key, val in (
                ("sample_rate", "48000"),
                ("channels", 2),
                ("codec_name", codec),
            )
        ):
            raise ValueError(f"Invalid audio in {path.name}")
    for stream in streams:
        if abs(float(stream["duration"]) - count / RATE) > 0.0001:
            raise ValueError(f"Incorrect duration in {path.name}")
    return streams


def range_for(shot: int) -> tuple[int, int]:
    if not 0 <= shot < len(SHOTS):
        raise ValueError(f"Out-of-range shot number {shot + 1}")
    first, last = BOUNDARIES[shot : shot + 2]
    return first, last - first


def part_path(root: Path, t: Target, shot: int) -> Path:
    return root / "parts" / t.name / f"{shot + 1:02}-{SHOTS[shot]}.{t.ext}"


def encode_span(dest: Path, source: Path, t: Target, start: int, count: int) -> None:
    if count <= 0 or start < 0:
        raise ValueError("Invalid image range")
    # image2 probes past -frames:v when it sees later files across a gap.
    with TemporaryDirectory(dir=source, prefix=".span-") as folder:
        view = Path(folder)
        for k in range(start, start + count):
            path = source / f"AG_{k:04}.png"
            if not path.is_file():
                raise FileNotFoundError(path)
            (view / path.name).hardlink_to(path)
        encode_sequence(dest, view, t, start, count)


def encode_sequence(
    dest: Path, source: Path, t: Target, start: int, count: int
) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_stem(f"{dest.stem}.partial")
    execute(
        [
            "-threads",
            "8",
            "-filter_threads",
            "7",
            "-framerate",
            str(RATE),
            "-start_number",
            str(start),
            "-i",
            str(source / "AG_%04d.png"),
            "-frames:v",
            str(count),
            "-vf",
            transform(t),
            *encoder(t),
            *tag_video(),
            "-movflags",
            "+write_colr",
            str(tmp),
        ]
    )
    audit(tmp, t, count, False)
    tmp.replace(dest)


def encode_part(root: Path, t: Target, shot: int, force: bool = False) -> None:
    src = root / "raw/negative"
    dest = part_path(root, t, shot)
    first, count = range_for(shot)
    if not force and dest.exists():
        audit(dest, t, count, False)
        if all(
            (src / f"AG_{k:04}.png").stat().st_mtime < dest.stat().st_mtime
            for k in range(first, first + count)
        ):
            return
    now = time.monotonic()
    print(f"Encoding {dest.name} for {t.name}", flush=True)
    encode_span(dest, src, t, first, count)
    print(
        f"Saved {t.name}/{dest.name} · {dest.stat().st_size:,} B · {time.monotonic() - now:.1f} s",
        flush=True,
    )


def join(root: Path, t: Target, out: Path) -> Path:
    clips = []
    for k in range(len(SHOTS)):
        link = part_path(root, t, k)
        _, count = range_for(k)
        audit(link, t, count, False)
        clips.append(f"file '{link.name}'\nduration {count / RATE:.8f}\n")
    folder = part_path(root, t, 0).parent
    script = folder / "sequence.txt"
    script.write_text("".join(clips))
    out.mkdir(parents=True, exist_ok=True)
    dest = out / f"Apple-Glass-{t.name}.{t.ext}"
    return mux(
        script, root / "mix/Full Mix.wav", dest, t, FRAMES, "Apple Glass • In Focus"
    )


def mux(
    script: Path, track: Path, dest: Path, t: Target, frames: int, title: str
) -> Path:
    tmp = dest.with_stem(f"{dest.stem}.partial")
    audio = ["-c:a", "pcm_s24le"] if t.ext == "mov" else ["-c:a", "aac", "-b:a", "320k"]
    video_tag = ["-tag:v", "hvc1"] if t.codec == "hevc" else []
    execute(
        [
            "-f",
            "concat",
            "-safe",
            "1",
            "-i",
            str(script),
            "-i",
            str(track),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            *video_tag,
            *audio,
            *tag_video(),
            "-metadata",
            f"title={title}",
            "-map_metadata",
            "-1",
            "-movflags",
            "+faststart+write_colr",
            str(tmp),
        ]
    )
    result = audit(tmp, t, frames)
    tmp.replace(dest)
    print(
        f"{dest.name} · {dest.stat().st_size:,} bytes · {result[0]['nb_frames']} frames",
        flush=True,
    )
    return dest


def select(spec: str) -> list[int]:
    numbers = []
    for s in spec.split(","):
        lo, _, hi = s.partition("-")
        first, last = int(lo), int(hi or lo)
        if not 1 <= first <= last <= len(SHOTS):
            raise ValueError(f"Invalid shot range {s}")
        numbers.extend(range(first - 1, last))
    return list(dict.fromkeys(numbers))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--targets", nargs="+", choices=list(TARGETS), default=list(TARGETS)
    )
    parser.add_argument("--shots", default=f"1-{len(SHOTS)}")
    parser.add_argument("--stage", choices=["encode", "join", "both"], default="both")
    parser.add_argument("--out", type=Path, default=ROOT / "masters")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    targets = [TARGETS[t] for t in args.targets]
    if args.stage != "join":
        for shot in select(args.shots):
            for target in targets:
                encode_part(ROOT, target, shot, args.force)
    if args.stage != "encode":
        for target in targets:
            join(ROOT, target, args.out)


if __name__ == "__main__":
    main()
