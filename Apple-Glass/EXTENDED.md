# Look closer

**Apple Glass** is an original concept. The product proportions, controls and electronics are speculative. This release uses a moving studio camera, a translucent frame, one front-facing camera and five finishes.

The extended cut has 1,728 frames at 50 fps. Its 72 beats at 125 BPM last 34.56 seconds. A beat is exactly 24 frames. Time below is measured from zero. In Blender add one to the frame number.

## Picture and sound

| Seconds | First frame | What to watch or listen for |
| ---: | ---: | --- |
| 0.00 | 0 | A stripe of spectral light crosses “Look closer.” |
| 1.92 | 96 | The floating glasses settle briefly on the first low pulse. |
| 4.32 | 216 | “One tiny camera.” The last rim leaves the composition. |
| 5.28 | 264 | One sapphire surface rises edge-on and turns. The rings arrive on its optical axis. |
| 9.60 | 480 | The barrel closes into the empty socket. A dry click and a small reaction in the frame share the beat. |
| 12.00 | 600 | The polished inlay fills the frame. The viewpoint changes inside the silver and pulls back to the processor. |
| 15.36 | 768 | A short bass figure lands on the speaker. The camera follows the real folded arm past the button to the hinge. |
| 19.20 | 960 | The temple swings open and the pair turns to profile. |
| 22.08 | 1104 | The music opens out. Graphite, Sky, Frost, Lilac and Coral separate and turn. |
| 25.92 | 1296 | The camera eases away to leave room for “Five shades of frost.” |
| 28.80 | 1440 | All five silhouettes coincide. Light through the stacked lenses resolves to a single clear pair. |
| 32.64 | 1632 | The final head-on view clears and the product name appears. |

### Changes after the first assembly

The 22.08-second assembly changed viewpoint abruptly at the optic, the electronics and the opening hinge. Its frame clock was regular. This edit gives the lens room to turn, tracks the grille through the change in framing and holds the full lineup. Three short exposure adjustments use the same projected geometry on both sides.

The first extended proof superimposed both sides of the arm. The revised move has **no dissolve at the logo**. The mesh test projects the actual outside and inside faces over the camera rectangle at frames 599 and 600. Each face covers every corner at the change. The spectrum leaves the outer mark just before the switch. Scrub 11.52–12.70 seconds to inspect it.

The Cycles scene cache could briefly omit a temple when five closely aligned models were present. The palette and final stacked-light pass rebuild the rendering data on every frame.

## Rebuild

Use the setup and short assembly instructions in [README.md](README.md). Start in `Apple-Glass/`. The edit requires the short 6K ProRes master in `masters/`. To work offline at lower resolution, use the bundled 1080p assembly instead.

Keep a separate working copy if you have edited the scenes. The scripts below regenerate files. A scene can be rebuilt independently with `--only-scene --takes 7`. A render resumes completed frames. Move affected PNGs and their encoded sections aside when changing a shot.

```bash
python src/long_sound.py
python src/plates.py
"$BLENDER" -b --factory-startup -t 10 --python-exit-code 1 \
    -P src/long_direct.py -- --save --takes 1,2,7,3,4,5,6
python src/long_print.py
```

Set `BLENDER` to your Blender 4.5.17 LTS executable. For a motion proof use these commands in place of the last three above.

```bash
python src/plates.py --proof
"$BLENDER" -b --factory-startup -t 6 --python-exit-code 1 \
    -P src/long_direct.py -- --quality proof --width 1152 --pass-name motion \
    --samples 40 --threshold 0.017
python src/long_print.py --stage proof
```

### Source map

- `src/longform.py` defines the clock, lens path, hinge rotation and exposure handles. `src/long_direct.py` builds seven additional animated scenes. Shot 7 sits just before shot 3.
- `src/conform.py` and `src/supers.py` place the photographed frames and composite the type. The three used masks are supplied at 6K. No system fonts are needed for playback or reconstruction.
- `src/plates.py` decodes just the portions of the 4444 XQ master that require new picture work. `src/long_print.py` copies 835 unchanged ProRes frames directly, section by section, and reassembles the 50 fps timeline. Playback copies are encoded separately.
- `extended/mix/` contains the original score, the mechanical sounds and their full mix. Align the two stems at zero with the embedded audio muted. All deliverables are 48 kHz stereo. The WAV files are 24-bit.
- `src/long_sound.py --source` accepts a locally supplied recording for the editor’s private review. Follow with `python src/long_print.py --stage listen --targets share uhd full`. The private cue sheet assumes the supplied 130 BPM recording. Varispeed brings it to 125 BPM and lowers the pitch slightly. The recording, private stems and listening exports stay outside version control.

The delivery clock is constant throughout. The title intentionally holds at the end. The shot order and optical tests are in `src/test_longform.py`, `src/test_conform.py` and `src/test_long_print.py`.
