"""Read each saved scene back in Blender and validate the handoff."""

import json
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
BOUNDARIES = (0, 72, 120, 264, 336, 408, 480, 576, 672, 816, 1008, 1104)


def check(path: Path, start: int, end: int) -> dict:
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False)
    scene = bpy.context.scene
    r = scene.render
    assert scene.camera is not None
    assert (scene.frame_start, scene.frame_end) == (start + 1, end)
    assert (r.fps / r.fps_base, r.resolution_x, r.resolution_y) == (50, 6144, 3456)
    assert r.resolution_percentage == 100 and r.engine == "CYCLES"
    assert scene.cycles.samples == (24 if end == 1104 else 384)
    for img in bpy.data.images:
        if img.source == "FILE" and img.filepath:
            assert img.packed_file, f"Unpacked image in {path.name}: {img.name}"
    return {
        "scene": path.name,
        "frames": [start + 1, end],
        "resolution": [r.resolution_x, r.resolution_y],
        "fps": r.fps,
        "objects": len(scene.objects),
        "camera": scene.camera.name,
        "samples_max": scene.cycles.samples,
        "engine": r.engine,
        "noise_threshold": round(scene.cycles.adaptive_threshold, 6),
        "motion_blur": r.use_motion_blur,
        "shutter": round(r.motion_blur_shutter, 4),
        "profile": scene.view_settings.view_transform,
        "persistent_data": r.use_persistent_data,
    }


def extension() -> list[dict]:
    sys.path.insert(0, str(ROOT / "src"))
    from longform import TAKES

    folder = ROOT / "extended/scenes"
    names = {f"{take.name}.blend" for take in TAKES}
    if any(not (folder / name).exists() for name in names):
        raise FileNotFoundError("Missing an extended camera setup")
    records = []
    for take in sorted(TAKES, key=lambda entry: entry.first):
        path = folder / f"{take.name}.blend"
        data = check(path, take.first, take.stop)
        assert data["motion_blur"]
        if take.lighting == 8:
            assert not data["persistent_data"]
        assert data["profile"] == "Khronos PBR Neutral"
        assert data["noise_threshold"] <= 0.01
        scene = bpy.context.scene
        for f in (scene.frame_start, scene.frame_end):
            scene.frame_set(f)
            assert scene.camera.data.lens > 0 and scene.camera.data.clip_start > 0
        records.append(data)
    return records


def original() -> list[dict]:
    files = sorted((ROOT / "scenes").glob("*.blend"))
    assert len(files) == len(BOUNDARIES) - 1
    return [
        check(path, BOUNDARIES[i], BOUNDARIES[i + 1]) for i, path in enumerate(files)
    ]


def main() -> None:
    extended = "--extended" in sys.argv
    records = extension() if extended else original()
    report = ROOT / (
        "extended/review/scenes.json" if extended else "transfer/scenes.json"
    )
    report.parent.mkdir(exist_ok=True, parents=True)
    report.write_text(json.dumps(records, indent=2))
    print("Verified", len(records), "scenes")


if __name__ == "__main__":
    main()
