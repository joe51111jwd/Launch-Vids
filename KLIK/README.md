# KLIK-04  /  House Keys

A fictional keychain drum machine with a tiny opinionated roommate in the kick pad. The 72-second film lets it talk. The 24-second teaser lets it play.

## Start here

Play `previs/Launch.mp4` with sound. For the teaser, play `previs/Teaser.mp4`. Both are 960 × 540 review exports at 24 fps. The low-sample 3D plates are animated mostly on twos and cleaned with Open Image Denoise. The typography and audio run at full rate. Final production uses every frame and higher-quality lighting, motion blur, focus and sampling.

- `plan/House-Keys.pdf` contains the creative treatment, boards, script and finishing plan.
- `plan/Launch.csv` and `plan/Teaser.csv` list camera cuts, durations and lens ranges from the actual saved scenes. The CSV timecode is minutes, seconds and frames from zero. The out point is exclusive. Blender frame numbers start at 1.
- `Launch.blend` and `Teaser.blend` contain the staged animation, camera, lights, models, materials, packed type and cut markers. Use the camera view and rendered shading in Blender. The transparent 3D pass gets its backgrounds, graphic elements, text, contact shadows, audio and final framing in `edit/cut.py`. Blender alone will show the uncomposited plates.
- `sound/LaunchMix.wav` is the full stereo print. `sound/Extended.wav` is the music and effects without dialogue. `sound/HouseKeys.wav` is the teaser print. The launch MP4 has a selectable English subtitle track. `sound/Launch.srt` is the sidecar.
- The 23 dry synthetic takes in `voice/` can be replaced individually. Preserve filenames and 48 kHz mono PCM. Adjust `voice/cues.json` for new timing. Run `python3 sound/mix.py`, then recompose with `--edit-only`. See the voice credit sheet and the two sound cue sheets for regeneration details.

## Final render

Use an official Blender 4.3.x build with Cycles and Open Image Denoise, Python 3.11 or 3.12, and FFmpeg with libx264 and AAC on PATH. The scene build and CPU spot checks used Blender 4.3.2. Python outside Blender needs NumPy and Pillow. SciPy is only needed to change the music or mix. Run commands from the unzipped KLIK folder.

```sh
python3 -m pip install -r requirements.txt
python3 produce.py --device OPTIX --test
python3 produce.py --device OPTIX --teaser --test
```

These commands read the saved Blender files. Each test creates nine 1080p composites and reports plate time. Use the GPU's supported backend, such as CUDA, HIP, METAL or ONEAPI, if appropriate. The script stops if that GPU is missing. No GPU timings were assumed during preproduction. Budget at least 25 GB free space for frames and encodes at 1080p. Measure actual disk use on the test frames before a longer run.

Check the shadow edges, the tiny display, the key swing and the pad legends. Inspect fast cuts for blur. On the default pass, Cycles renders 16-bit RGBA plates using AgX, 96 samples maximum, adaptive sampling, OIDN and a 0.32-frame shutter. The edit converts the plates to 8-bit for the H.264 viewing master. For a higher-end grade retain the original PNGs. Keep the master and teaser in separate output folders.

```sh
python3 produce.py --device OPTIX
python3 produce.py --device OPTIX --teaser
```

Output goes under `output/Launch/v01/1920w-96s-denoised/` or the corresponding Teaser folder. The job resumes completed plates and writes new frames atomically. A second run at the same settings reuses test plates. Use `--version v02` after changing any 3D animation, mesh, camera, lighting or sampling behavior. Use `--edit-only` for caption or audio changes with existing plates. `--width 3840` is an optional UHD pass. A raw low-res CPU smoke test is `python3 produce.py --device CPU --width 480 --samples 3 --raw --test`.

The launch uses 1,728 unique 3D frames. The teaser uses 528 plus 48 graphic frames. Delivery is 24 fps, progressive 16:9, Rec. 709 H.264 with stereo 48 kHz AAC. Check the final frames on a phone and on speakers. Verify that both masters decode completely and that the launch has 1,728 frames and the teaser 576. Listen at 30, 36, 58 and 70 seconds for the bell, chord, keyring and sign-off.

## Changing the design

Use the saved .blend projects for direct changes. The procedural sources are supplied separately. The following commands rebuild and overwrite the saved scenes, so keep a separate copy if you edited them by hand.

```sh
blender -b --factory-startup --python-exit-code 1 -P scene/film.py -- --long --bake --width 1920 --samples 96
blender -b --factory-startup --python-exit-code 1 -P scene/film.py -- --bake --width 1920 --samples 96
python3 produce.py --manifest
python3 produce.py --manifest --teaser
```

`scene/device.py` defines the industrial design. `keys.py` makes both keys and the split ring. `longform.py` holds the display, bell, finish changes and long camera list. `film.py` drives both scenes and bakes pad hits. `studio.py` supplies lights and camera math. The small LED pulses and pad travel come from the two JSON music event files. The key swing is a damped, art-directed animation. The wall of instruments and reflection are compositing effects. This is a visual concept with illustrative internals.

## Credits and usage

All animation, design marks, dialogue and music in these films were created for this concept. The linked reference informs the pacing and voice interplay. No reference video, audio, characters or logos are packaged. Fonts are Outfit and DejaVu, with licenses in `assets/`. Synthetic dialogue details are in `voice/VOICES.md`. The name and availability of a commercial product have not been cleared. Before publishing, confirm name clearance and decide whether to replace the scratch voices.
