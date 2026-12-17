# Apple Glass · Look closer

An independent concept film about a pair of frosted glasses. The lens assembly snaps into one camera. A single 7.2-second shot follows the flex cable past the chip and speaker. Five frames merge into one, and the rims complete the word LOOK.

[1080p](https://github.com/joe51111jwd/Launch-Vids/releases/download/apple-glass-1/Apple-Glass-Extended-1080p.mp4) · [4K](https://github.com/joe51111jwd/Launch-Vids/releases/download/apple-glass-1/Apple-Glass-Extended-4K.mp4) · [6K](https://github.com/joe51111jwd/Launch-Vids/releases/download/apple-glass-1/Apple-Glass-Extended-6K.mp4) · [ProRes, stills and source](https://github.com/joe51111jwd/Launch-Vids/releases/tag/apple-glass-1)

![The optical elements line up before insertion](extended/stills/Glass-0397.jpg)

## Watch or edit the film

The finished cut runs **34.56 seconds** at **50 fps**. The 1,728 frames span 72 beats. Each beat lasts 24 frames. See the [shot and timing guide](EXTENDED.md) for the motion, assembly, music and render commands.

| For | Start here |
| --- | --- |
| Local playback | [1080p H.264](extended/masters/Apple-Glass-Extended-1080p.mp4) |
| Timing changes | [Edit.blend](extended/Edit.blend) opens a lightweight picture track with separate music and effects. |
| Full-resolution edit | Install the [ProRes 4444 XQ master](EXTENDED.md#download-the-editing-master) in `extended/masters/` and open [Edit-6K.blend](extended/Edit-6K.blend). |
| Camera, materials and lighting | [Five new shots](extended/scenes/) and [eleven original shots](scenes/) in Blender 4.5.17 LTS |
| Sound | [24-bit stereo WAVs](extended/mix/) at 48 kHz. Both stems begin on the first frame. |
| Verification | [Checksums](extended/review/masters.sha256), [delivery report](extended/review/delivery.json), [scene checks](extended/review/scenes.json) and [picture comparisons](extended/review/quality.json) |

Both edit files use relative paths. Keep the `masters/` and `mix/` folders beside them. Use Home to fit the sequencer. The public edition uses an original composition. For stills, use the seven 16-bit PNGs in [the release](https://github.com/joe51111jwd/Launch-Vids/releases/download/apple-glass-1/Apple-Glass-6K-Stills.zip). The [gallery](extended/stills/) contains JPEG previews.

![Graphite, sky, frost, lilac and coral in the five-color reveal](extended/stills/Glass-1331.jpg)

## Earlier assembly

The [22.08-second first assembly](masters/Apple-Glass-1080p.mp4) supplies the camera insertion, hinge movement, part of the color sequence and the closing signature. See the [earlier shot guide](TREATMENT.md).

Each numbered file in `scenes/` is an animated shot. Open it in Blender 4.5.17 LTS, select the active camera and scrub the marked range. Frame numbers inside Blender start at one. The negative starts at zero. Meshes, physical shaders, lights, the floating camera, moving components and the title are embedded. The build tables in `build/` let you reconstruct the scenes without a system font. Regenerating a scene replaces local scene edits, so save variants separately.

The short assembly contains 1,104 native 6K frames at 50 fps. The source was rendered through Cycles in OptiX, with adaptive sampling up to 384 samples on product shots, 24 for the title. The delivery set includes H.264 at 1080p, Main 10 HEVC at UHD and 6144 × 3456, and an editing master in ProRes 4444 XQ. The delivery color space is Rec. 709. The original score, mechanical sound and full mix in `mix/` are stereo, 48 kHz, 24-bit PCM.

## Rebuild the short assembly

Use Python 3.12 on Linux with FFmpeg and FFprobe, a compatible NVIDIA driver and a GPU with OptiX. Install the packages in a clean environment. The optional setup script downloads and verifies Blender for Linux x86-64. It can install system libraries with apt on a minimal render host. To supply your own Blender executable, set `BLENDER` and skip that script.

```bash
cd Apple-Glass
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q src
ruff check src && ruff format --check src
bash setup-linux.sh
```

To rebuild the mesh, world-space hull and music from scratch, run the following in the project directory. The checked-in assets already include the geometry and three mastered WAVs.

```bash
python src/model.py
python src/optics.py
python src/preflight.py
python src/music.py
python src/foley.py
python src/mix.py
```

Reserve about 50 GB of working space. Run `bash render.sh 185` for one frame or `bash render.sh` for the full short negative. The script skips completed frames. For a revised camera path, use a fresh output folder or archive the existing negative first. Run `bash finish.sh` after the full sequence. It renders 12 alternate lighting exposures, matches the hinge, measures the sequence, makes the four exports and reopens all 11 scenes. Use `bash finish.sh --targets share` for just the smaller export.

## Edit and verify

- `src/model.py`, `inboard.py` and `optics.py` define the geometry. `assembly.py` creates the editable object hierarchy.
- `src/motion.py`, `insertion.py` and `chroma.py` specify the cameras, optical barrel, contact, recoil and five-product reveal. Control curves use a 25-unit clock sampled at two positions per unit.
- `src/direct.py`, `studio.py` and `finish.py` set the physical materials, camera focus, light cards and shutter. `light_match.py` operates on physically registered exposures in linear light.
- `src/delivery.py` supports shot-range exports. For example, after a change to the hinge, run `python src/delivery.py --shots 3-4 --force --stage encode` and then `python src/delivery.py --stage join`. Keep all other encoded parts in place.
- The optional `src/alternate.py` accepts `--source /path/to/recording.mp3` for a separate listening copy. It expects the director's 130 BPM arrangement, a local source, the dry effects from `python src/foley.py` and a rendered master. It leaves the master untouched. This repository contains only the original score.
- `review/` contains the per-frame render record, shot measurements, scene readback and transfer hashes. Large video masters are distributed as release assets. To check just the files present, run `sha256sum --check --ignore-missing review/sha256.txt` from this folder.

This project is an independent visualization. No product specification or affiliation with Apple is implied.
