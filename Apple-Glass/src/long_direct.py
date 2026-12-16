"""Supplementary Cycles photography for the 34.56 second edit."""

import argparse
import sys
from math import radians
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))

import assembly
import studio
from assembly import BASE, SCALE, product
from chroma import FAN_ORDER
from direct import gpu, photography, pose_items, quality, shoot
from finishes import fleet
from longform import (
    TAKES,
    Take,
    clear,
    descent,
    fan_time,
    inlay,
    optic_motion,
    palette,
    release,
)
from motion import HINGE, Pose, soft
from studio import keyed, photograph, sweep

BACKDROP = [
    (0.0, (1.44, 1.45, 1.48)),
    (0.33, (1.415, 1.436, 1.47)),
    (0.59, (1.1, 1.159, 1.235)),
    (0.85, (0.532, 0.626, 0.701)),
    (1.0, (0.406, 0.475, 0.519)),
]


def face(body: Pose, angle: float = 0.0) -> dict:
    return {0: body, 1: Pose(HINGE, (0, 0, angle)), 2: Pose((-HINGE[0], *HINGE[1:]))}


def five(sets: list, poses: list, at: float) -> None:
    for k, arc in enumerate(poses):
        head = sets[FAN_ORDER[k]]
        rig = head[0]
        rig.rotation_mode = "QUATERNION"
        q = Matrix(arc.basis.tolist()).to_quaternion()
        if rig.rotation_quaternion.dot(q) < 0:
            q.negate()
        keyed(rig, "rotation_quaternion", q, at)
        keyed(rig, "location", tuple(arc.origin * SCALE), at)
        keyed(rig, "scale", (arc.scale,) * 3, at)
        for j, sign in [(1, 1), (2, -1)]:
            keyed(head[j], "rotation_euler", (0, 0, radians(arc.arm * sign)), at)


def frame_plan(take: Take, f: int, hull: np.ndarray) -> tuple:
    if take.lighting == 9:
        c, body = descent(f, hull)
        return c, face(body), 305 + 0.47 * (f - 47)
    if take.lighting == 1:
        c, poses = optic_motion(f)
        return c, poses, (f - 295) * 0.5 if f >= 364 else 3.5 + (f - 252) * 31 / 112
    if take.lighting == 3:
        return inlay(f, True), face(Pose()), (f - 295) / 2 + 6.0 * soft(f, 592, 601)
    if take.lighting == 4:
        return inlay(f, False), face(Pose()), 167 + 0.023 * (f - 674)
    if take.lighting == 5:
        c, body, fold = release(f, hull)
        return c, face(body, fold), (f - 528) * 0.5
    if take.name == "06_Clear":
        c, poses = clear(f, hull)
        return c, poses, min((f - 624) * 0.5, 408)
    c, poses = palette(f)
    return c, poses, fan_time(f)


def animate(take: Take) -> None:
    optics = take.lighting == 1
    rigs, mats = product(optics, optics)
    sets = fleet(rigs, mats) if take.lighting == 8 else []
    original = studio.PEARL
    if take.lighting == 9:
        studio.PEARL = BACKDROP
    cam, bg, cards = studio.setup(take.lighting)
    studio.PEARL = original
    hull = np.load(BASE / "build/stand.npy") if take.lighting in (5, 8, 9) else None
    for f in range(take.first - 1, take.stop + 1):
        key = f / 2
        c, poses, reference = frame_plan(take, f, hull)
        photograph(cam, c, key, bg, reference)
        sweep(cards, take.lighting, reference, key_time=key)
        if take.lighting == 3:
            metal = mats[1].node_tree.nodes["Principled BSDF"]
            metal.inputs["Emission Color"].default_value = (0.932, 0.958, 1.0, 1.0)
            keyed(
                metal.inputs["Emission Strength"],
                "default_value",
                0.103 * soft(f, 590, 600),
                key,
            )
        if sets:
            five(sets, poses, key)
        else:
            pose_items(poses, rigs, key)
        if take.lighting == 5:
            # Open the near clip as the eye clears the front brow of the folded pair.
            near = (c.distance - 13.0) * SCALE * (1 - soft(f, 836, 870))
            keyed(cam.data, "clip_start", max(0.0001, near), key)
        if take.lighting == 4:
            near = (c.distance - 18.0) * SCALE * (1 - soft(f, 678, 705))
            keyed(cam.data, "clip_start", max(0.0001, near), key)


def prepare(args: argparse.Namespace, take: Take) -> object:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    assembly.SCENE = studio.SCENE = scene
    scene.name = take.name
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 0.1
    scene.unit_settings.length_unit = "MILLIMETERS"
    gpu(scene, args.only_scene)
    quality(scene, args, take.lighting)
    photography(scene, args, take.lighting)
    # Reusing the acceleration structure can drop a temple on overlapping rigs.
    scene.render.use_persistent_data = take.lighting != 8
    scene.frame_start = take.first + 1
    scene.frame_end = take.stop
    scene.timeline_markers.new(take.name, frame=take.first + 1)
    animate(take)
    scene.frame_set((take.first + take.stop) // 2)
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.overlay.show_overlays = False
    if args.save or args.only_scene:
        folder = BASE / "extended/scenes"
        folder.mkdir(parents=True, exist_ok=True)
        scene.render.filepath = "//../../raw/extension/AG_"
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(
            filepath=str(folder / f"{take.name}.blend"), compress=True
        )
    return scene


def arguments() -> argparse.Namespace:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--takes", default="1,2,7,3,4,5,6")
    cli.add_argument("--frames", default="")
    cli.add_argument("--width", type=int, default=6144)
    cli.add_argument("--samples", type=int, default=384)
    cli.add_argument("--threshold", type=float, default=0.007)
    cli.add_argument("--shutter", type=float, default=0.512)
    cli.add_argument("--pass-name", default="extension")
    cli.add_argument(
        "--quality", choices=["proxy", "proof", "master"], default="master"
    )
    cli.add_argument("--save", action="store_true")
    cli.add_argument("--only-scene", action="store_true")
    cli.set_defaults(rate=50, linear=False, continue_pass=True)
    return cli.parse_args(sys.argv[sys.argv.index("--") + 1 :])


def main() -> None:
    args = arguments()
    frames = [int(i) for i in args.frames.split(",") if i]
    folder = BASE / "raw" / args.pass_name
    folder.mkdir(parents=True, exist_ok=True)
    for i in args.takes.split(","):
        take = TAKES[int(i) - 1]
        indexes = (
            [x for x in frames if take.contains(x)]
            if frames
            else range(take.first, take.stop)
        )
        if not indexes:
            continue
        scene = prepare(args, take)
        if not args.only_scene:
            for f in indexes:
                shoot(folder, args, scene, f)


if __name__ == "__main__":
    main()
