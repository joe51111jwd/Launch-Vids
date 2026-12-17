"""Build and read back the portable picture edit with independent WAV stems.

Run Blender with --app-template Video_Editing. Use -- --edit for the XQ master.
"""

import argparse
import json
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

import bpy

ROOT = Path(__file__).resolve().parents[1] / "extended"
FPS = 50
END = 1728
REELS = (
    (0, "Look closer", 1),
    (65, "Flight", 5),
    (207, "One tiny camera", 1),
    (295, "Sapphire", 6),
    (400, "Assembly", 6),
    (576, "Temple to hinge", 4),
    (960, "Open", 5),
    (1104, "Five finishes", 6),
    (1272, "Frost", 6),
    (1404, "Regroup", 6),
    (1440, "LOOK", 5),
    (1632, "Glass", 1),
)
CUES = (
    (96, "Arrival"),
    (264, "Crystal"),
    (480, "Click"),
    (600, "Rail"),
    (645, "Control"),
    (696, "Circuitry"),
    (768, "Driver"),
    (864, "Pull back"),
    (960, "Hinge"),
    (1104, "Colors"),
    (1296, "Frost"),
    (1440, "One"),
    (1536, "LOOK"),
    (1632, "Glass"),
)
SOUND = ("Music", "Sound Design")
MOVIE = "Apple-Glass-Extended-6K-ProRes-4444-XQ.mov"
REVIEW = "Apple-Glass-Extended-1080p.mp4"


def setup(width: int) -> object:
    scene = bpy.context.scene
    scene.name = "Apple Glass   •   Look closer"
    scene.frame_start = 1
    scene.frame_end = END
    scene.sync_mode = "AUDIO_SYNC"
    scene.use_audio_scrub = True
    scene.use_audio = True
    r = scene.render
    r.fps = FPS
    r.fps_base = 1.0
    r.resolution_percentage = 100
    r.resolution_x = width
    r.resolution_y = width * 9 // 16
    r.use_sequencer = True
    r.filepath = "//scratch/Revision-"
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format = "MPEG4"
    r.ffmpeg.codec = "H264" if width == 1920 else "H265"
    r.ffmpeg.constant_rate_factor = "PERC_LOSSLESS"
    r.ffmpeg.audio_codec = "AAC"
    r.ffmpeg.audio_mixrate = 48_000
    r.ffmpeg.audio_bitrate = 320
    r.ffmpeg.audio_channels = "STEREO"
    scene.view_settings.view_transform = "Standard"
    scene.sequencer_colorspace_settings.name = "sRGB"
    for f, label in CUES:
        scene.timeline_markers.new(label, frame=1 + f)
    return scene


def add_cut(editor: object, name: str, index: int) -> None:
    start, label, tag = REELS[index]
    stop = REELS[index + 1][0] if index + 1 < len(REELS) else END
    clip = editor.strips.new_movie(
        f"{index + 1:02}  {label}", f"//masters/{name}", 3, 1
    )
    if clip.frame_duration != END or clip.fps != FPS:
        raise ValueError(
            f"Expected {END} frames at {FPS} fps, received {clip.frame_duration} at {clip.fps}"
        )
    clip.frame_offset_start = start
    clip.frame_offset_end = END - stop
    clip.color_tag = f"COLOR_{tag:02}"
    clip.select = False


def add_sounds(editor: object) -> None:
    for i, name in enumerate(SOUND, 1):
        stem = editor.strips.new_sound(name, f"//mix/{name}.wav", i, 1)
        if stem.frame_duration != END:
            raise ValueError(f"Incorrect duration for {name}")
        stem.color_tag = f"COLOR_{7 if i == 1 else 4:02}"
        stem.show_waveform = True
        stem.volume = 1.0
        stem.select = False
        editor.channels[i].name = name
    editor.channels[3].name = "Picture"


def layout(scene: object, name: str) -> None:
    note = bpy.data.texts.new("Editor notes")
    note.write(
        "APPLE GLASS\nLook closer\n\n"
        "50 fps    125 BPM\n"
        "One beat = 24 frames\n\n"
        "3    Picture\n2    Sound design\n1    Music\n\n"
        "Home fits the timeline.\nScrub or press Space.\n"
        "The markers follow the score.\n"
        "Audio is split at unity.\n\n"
        "Sources stay beside this file.\n"
        "Open EXTENDED.md to relight\n"
        "the individual Cycles shots.\n\n"
        f"{name}\n"
    )
    scene.frame_set(153)
    for area in bpy.context.screen.areas:
        if area.type == "FILE_BROWSER":
            browser = area.spaces.active
            if browser.params:
                # Blender stores the entire file browser buffer, even after its NUL.
                browser.params.directory = b"/" * 1089
                browser.params.directory = b"//masters/"
            area.type = "TEXT_EDITOR"
            view = area.spaces.active
            view.text = note
            view.show_line_numbers = False
            view.show_word_wrap = True
            view.show_syntax_highlight = False
            note.cursor_set(0)


def build(path: Path, name: str, width: int) -> None:
    if not (ROOT / "masters" / name).is_file():
        raise FileNotFoundError(ROOT / "masters" / name)
    scene = setup(width)
    bpy.context.preferences.filepaths.save_version = 0
    # Set the project directory before the importer caches the sound-strip paths.
    with NamedTemporaryFile(dir=path.parent, suffix=".blend") as base:
        bpy.ops.wm.save_as_mainfile(filepath=base.name, compress=True)
        editor = scene.sequence_editor_create()
        add_sounds(editor)
        for i in range(len(REELS)):
            add_cut(editor, name, i)
        layout(scene, name)
        bpy.ops.file.make_paths_relative()
        bpy.ops.wm.save_as_mainfile(
            filepath=str(path), compress=True, relative_remap=False
        )


def verify(path: Path, width: int) -> dict:
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False)
    scene = bpy.context.scene
    editor = scene.sequence_editor
    movie = sorted(
        (s for s in editor.strips if s.type == "MOVIE"),
        key=lambda s: s.frame_final_start,
    )
    audio = sorted(
        (s for s in editor.strips if s.type == "SOUND"), key=lambda s: s.channel
    )
    assert (scene.frame_start, scene.frame_end, scene.render.fps) == (1, END, FPS)
    assert scene.render.resolution_x == width
    assert len(movie) == len(REELS) and len(audio) == 2
    sources = set(bpy.utils.blend_paths(absolute=False, packed=False))
    expected = {f"//mix/{stem}.wav" for stem in SOUND}
    expected.add(f"//masters/{MOVIE if width == 6144 else REVIEW}")
    assert sources == expected, (
        f"Unexpected media paths in {path.name}: {sources ^ expected}"
    )
    assert sorted((m.frame - 1, m.name) for m in scene.timeline_markers) == list(CUES)
    edges = []
    for clip in movie:
        assert (
            clip.filepath.startswith("//masters/")
            and Path(bpy.path.abspath(clip.filepath)).is_file()
        )
        assert clip.elements[0].orig_width == width and clip.fps == FPS
        assert clip.frame_start == 1 and clip.channel == 3 and not clip.mute
        edges.append((clip.frame_final_start - 1, clip.frame_final_end - 1))
    starts = [i[0] for i in REELS]
    assert edges == list(zip(starts, starts[1:] + [END]))
    for stem in audio:
        assert (
            stem.sound.filepath.startswith("//mix/")
            and Path(bpy.path.abspath(stem.sound.filepath)).is_file()
        )
        assert stem.frame_final_start == 1 and stem.frame_final_end == END + 1
        assert not stem.mute and stem.volume == 1
    return {
        "timeline": path.name,
        "width": width,
        "frames": END,
        "fps": FPS,
        "picture": movie[0].filepath,
        "cuts": edges,
        "cues": CUES,
        "audio": [s.sound.filepath for s in audio],
    }


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--edit", action="store_true")
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args(
        sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    )
    name, width = (MOVIE, 6144) if args.edit else (REVIEW, 1920)
    path = ROOT / ("Edit-6K.blend" if args.edit else "Edit.blend")
    if not args.check:
        build(path, name, width)
    data = verify(path, width)
    report = ROOT / "review" / ("timeline_6K.json" if args.edit else "timeline.json")
    report.parent.mkdir(exist_ok=True, parents=True)
    report.write_text(json.dumps(data, indent=2) + "\n")
    print("Verified", path.name, width, len(data["cuts"]), len(data["cues"]))


if __name__ == "__main__":
    main()
