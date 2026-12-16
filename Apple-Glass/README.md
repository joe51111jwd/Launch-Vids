# Apple Glass

An independent concept film about how a pair of glasses comes together. The film begins with a single piece of glass. An optical stack, the electronics behind the frost and five different finishes follow. The product, materials and hardware are speculative.

[Watch the 22-second assembly](masters/Apple-Glass-1080p.mp4) · [Production notes](TREATMENT.md) · [Release files](https://github.com/joe51111jwd/Launch-Vids/releases)

![Frost and four tints](stills/Glass-0743.jpg)

## Open the production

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
