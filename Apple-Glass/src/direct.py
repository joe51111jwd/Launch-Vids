"""Build fully animated Blender files and execute reproducible Cycles passes."""

import argparse
import json
import sys
import time
from math import radians
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))

import assembly
import studio
from assembly import BASE, SCALE, product
from chroma import FAN_ORDER, variant
from finishes import fleet
from insertion import CONTACT, LIGHT_FRAMES, dock, orient
from motion import CUTS, FPS, SHOTS, ease, evaluate, shot_index
from studio import keyed, photograph, sweep


def arguments() -> argparse.Namespace:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--frames", default="12,30,50,76,99,124,144,182,216,250,293,324,363,406"
    )
    cli.add_argument("--rate", type=int, choices=[25, 50], default=25)
    cli.add_argument("--width", type=int, default=1280)
    cli.add_argument("--samples", type=int, default=48)
    cli.add_argument("--threshold", type=float, default=0.018)
    cli.add_argument("--shutter", type=float, default=0.36)
    cli.add_argument("--pass-name", default="review")
    cli.add_argument("--save", action="store_true")
    cli.add_argument("--only-scene", action="store_true")
    cli.add_argument("--continue-pass", action="store_true")
    cli.add_argument("--linear", action="store_true")
    cli.add_argument(
        "--light-tail",
        action="store_true",
        help="Render the extra exposure handles for the inlay match",
    )
    cli.add_argument("--quality", choices=["proxy", "proof", "master"], default="proof")
    return cli.parse_args(sys.argv[sys.argv.index("--") + 1 :])


def gpu(scene: object, only_scene: bool) -> None:
    scene.render.engine = "CYCLES"
    if not only_scene:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "OPTIX"
        prefs.refresh_devices()
        names = []
        for dev in prefs.devices:
            dev.use = dev.type == "OPTIX"
            if dev.use:
                names.append(dev.name)
        if not names:
            raise RuntimeError("The production pass requires an OptiX device.")
        print("OptiX devices", names, flush=True)
    scene.cycles.device = "GPU"


def quality(scene: object, args: argparse.Namespace, shot: int) -> None:
    c = scene.cycles
    c.samples = args.samples if shot != 10 else min(24, args.samples)
    c.max_bounces = 18
    c.glossy_bounces = 7
    c.transmission_bounces = 15
    c.transparent_max_bounces = 18
    c.diffuse_bounces = 3
    c.volume_bounces = 0
    c.sample_clamp_indirect = 8.0
    c.blur_glossy = 0.22
    c.use_adaptive_sampling = True
    c.adaptive_min_samples = min(24, max(4, args.samples // 6))
    c.adaptive_threshold = args.threshold
    c.use_denoising = shot != 10
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_use_gpu = True
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.denoising_prefilter = "ACCURATE"
    c.use_animated_seed = False
    c.seed = 24
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.pixel_filter_type = "BLACKMAN_HARRIS"
    c.filter_width = 1.36
    if hasattr(c, "use_auto_tile"):
        c.use_auto_tile = False


def photography(scene: object, args: argparse.Namespace, shot: int) -> None:
    r = scene.render
    r.resolution_x = args.width
    r.resolution_y = args.width * 9 // 16
    r.resolution_percentage = 100
    r.use_persistent_data = True
    r.use_motion_blur = shot != 10
    r.motion_blur_shutter = (
        args.shutter
        * [0.98, 0.84, 0.94, 0.81, 0.835, 0.94, 0.98, 0.826, 0.847, 0.98, 1.0][shot]
    )
    r.fps = args.rate
    r.fps_base = 1
    r.film_transparent = False
    v = scene.view_settings
    v.view_transform = "Khronos PBR Neutral"
    v.look = "None"
    v.exposure = 0
    im = r.image_settings
    im.file_format = "JPEG" if args.quality == "proxy" else "PNG"
    if args.linear:
        im.file_format = "OPEN_EXR"
        im.exr_codec = "PIZ"
    im.color_mode = "RGB"
    im.color_depth = "16" if args.quality == "master" or args.linear else "8"
    im.quality = 96
    im.compression = 16
    r.dither_intensity = 0.57


def pose_items(poses: dict, rigs: dict, f: float) -> None:
    for i, item in rigs.items():
        pose = poses[i]
        keyed(item, "location", Vector(pose.shift) * SCALE, f)
        keyed(item, "rotation_euler", tuple(map(radians, pose.rotate)), f)
        if i == 10:
            keyed(item, "scale", (pose.size,) * 3, f)


def fan_keys(groups: list, f: float) -> None:
    for index, position in enumerate(FAN_ORDER):
        rig = groups[position]
        head = rig[0]
        arc = variant(f, index)
        head.rotation_mode = "QUATERNION"
        rot = Matrix(arc.basis.tolist()).to_quaternion()
        if head.rotation_quaternion.dot(rot) < 0:
            rot.negate()
        keyed(head, "location", Vector(arc.origin) * SCALE, f)
        keyed(head, "rotation_quaternion", rot, f)
        keyed(head, "scale", (arc.scale,) * 3, f)
        for j, direction in [(1, 1), (2, -1)]:
            keyed(rig[j], "rotation_euler", (0, 0, radians(arc.arm * direction)), f)


def animate(shot: int) -> None:
    rigs, mats = product(shot <= 2, shot in (1, 2)) if shot != 10 else ({}, {})
    if shot in (1, 2):
        body, _ = product(False, True)
        shell = body[0]
        shell.rotation_mode = "QUATERNION"
        shell.rotation_quaternion = Matrix(orient().tolist()).to_quaternion()
    if shot == 0:
        for i in range(11, 33):
            for child in rigs[i].children:
                child.hide_render = True
                child.hide_viewport = True
    sets = fleet(rigs, mats) if shot in (7, 8) else []
    cam, bg, cards = studio.setup(shot)
    start, end = CUTS[shot : shot + 2]
    hull = np.load(BASE / "build/stand.npy") if shot in (5, 6, 9) else None
    step = studio.SCENE.render.fps // FPS
    tail = LIGHT_FRAMES if shot == 2 else 0
    for index in range(start * step - 1, end * step + tail + 1):
        f = index / step
        camera, poses = evaluate(shot, f, hull)
        photograph(cam, camera, f, bg)
        if shot == 10:
            continue
        sweep(cards, shot, f)
        if sets:
            fan_keys(sets, f)
        else:
            pose_items(poses, rigs, f)
        if shot in (1, 2):
            studio.dim_prisms(mats, f)
            scale, pos = dock(f)
            shell.scale = (scale, scale, scale)
            keyed(shell, "location", Vector(pos) * SCALE, f)
            emitter = (
                mats[5].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
            )
            keyed(
                emitter,
                "default_value",
                1.24
                * ease(f, CONTACT, CONTACT + 2)
                * (1 - ease(f, CONTACT + 3, CONTACT + 11)),
                f,
            )


def prepare(args: argparse.Namespace, shot: int) -> object:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    assembly.SCENE = studio.SCENE = scene
    scene.name = f"{shot + 1:02}   {SHOTS[shot]}"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 0.1
    scene.unit_settings.length_unit = "MILLIMETERS"
    gpu(scene, args.only_scene)
    quality(scene, args, shot)
    photography(scene, args, shot)
    step = args.rate // FPS
    scene.frame_start = CUTS[shot] * step + 1
    scene.frame_end = CUTS[shot + 1] * step
    scene.timeline_markers.new(SHOTS[shot], frame=scene.frame_start)
    if shot == 2:
        scene.timeline_markers.new("Lock", frame=round(CONTACT * step) + 1)
    animate(shot)
    scene.frame_set((scene.frame_start + scene.frame_end) // 2)
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.overlay.show_overlays = False
    if args.save or args.only_scene:
        dest = BASE / "scenes"
        dest.mkdir(exist_ok=True)
        scene.render.filepath = "//../raw/native/AG_"
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(
            filepath=str(dest / f"{shot + 1:02}_{SHOTS[shot]}.blend"), compress=True
        )
    return scene


def requested_frames(spec: str, rate: int) -> dict:
    shots = {}
    for token in spec.split(","):
        if "-" in token:
            first, last = map(int, token.split("-"))
            seq = range(first, last + 1)
        else:
            seq = [int(token)]
        for frame in seq:
            shot = shot_index(frame * FPS / rate)
            shots.setdefault(shot, []).append(frame)
    if not shots:
        raise ValueError("No frames")
    return shots


def shoot(folder: Path, args: argparse.Namespace, scene: object, frame: int) -> None:
    name = f"AG_{frame:04}"
    path = folder / (name + scene.render.file_extension)
    if path.exists() and args.continue_pass:
        return
    t = time.monotonic()
    scene.frame_set(frame + 1)
    scene.render.filepath = str(folder / f"inflight_{name}")
    bpy.ops.render.render(write_still=True)
    Path(scene.render.filepath + scene.render.file_extension).replace(path)
    entry = {
        "frame": frame,
        "rate": args.rate,
        "seconds": round(time.monotonic() - t, 3),
        "width": args.width,
        "samples": scene.cycles.samples,
        "stage": scene.name,
        "bytes": path.stat().st_size,
    }
    with (folder / "takes.jsonl").open("a") as stream:
        print(json.dumps(entry), file=stream)
    print("TAKE", json.dumps(entry), flush=True)


def main() -> None:
    args = arguments()
    folder = BASE / "raw" / args.pass_name
    folder.mkdir(parents=True, exist_ok=True)
    if args.light_tail:
        if args.rate != 50:
            raise ValueError("Light handles require a 50 fps timeline")
        scene = prepare(args, 2)
        start = CUTS[3] * 2
        for i in range(start, start + LIGHT_FRAMES):
            shoot(folder, args, scene, i)
        return
    for shot, frames in requested_frames(args.frames, args.rate).items():
        current = prepare(args, shot)
        if not args.only_scene:
            for frame in frames:
                shoot(folder, args, current, frame)


if __name__ == "__main__":
    main()
