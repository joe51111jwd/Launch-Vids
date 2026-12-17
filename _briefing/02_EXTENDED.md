# Look closer

Apple Glass is an independent concept. The frame, control layout and electronics are speculative. The film uses a single camera module, a translucent temple and five finishes.

This version runs 34.56 seconds. Its 1,728 frames at 50 fps cover 72 beats at 125 BPM. A beat lasts 24 frames. The frame numbers here start at zero. Add one in Blender.

## Picture and sound

| Seconds | Frame | Action |
| ---: | ---: | --- |
| 0.00 | 0 | A stripe of light crosses “Look closer.” |
| 1.92 | 96 | The glasses settle in midair on the first low pulse. |
| 4.32 | 216 | The rim clears the frame for “One tiny camera.” |
| 5.28 | 264 | A sapphire surface rises edge-on. The optics converge along its axis. |
| 9.60 | 480 | The barrel seats with a click. The frame gives slightly under the impact. |
| 11.52 | 576 | The camera passes the hinge and climbs over the top control. |
| 12.86 | 643 | The narrow top surface turns toward us. The same button leads into the circuitry. |
| 15.36 | 768 | A low pulse lands as we follow the wiring into the speaker. |
| 18.72 | 936 | The camera has pulled clear of the brow. The next movement opens the hinge. |
| 22.08 | 1104 | Graphite, Sky, Frost, Lilac and Coral fan out. |
| 25.92 | 1296 | The camera eases away for “Five shades of frost.” |
| 28.80 | 1440 | The five silhouettes meet. The front holds square while a flag travels across the camera glass. |
| 30.72 | 1536 | The glasses darken to graphite. Two metal letters and the rims spell LOOK. |
| 32.64 | 1632 | A clean cut to the Glass wordmark resolves the music. |

## Download the editing master

Open the [release files](https://github.com/joe51111jwd/Launch-Vids/releases/tag/apple-glass-1). Use the files with `Extended` in their names for the 34.56-second cut. The three MP4s play individually. For the 7.72 GB editing master, save all eight numbered parts of `Apple-Glass-Extended-6K-ProRes-4444-XQ.mov`, `SHA256SUMS.txt` and `reassemble.py` in one folder. Open a terminal in that folder. Allow space for both the parts and the assembled movie. Run Python 3.10 or later.

```bash
python3 reassemble.py
```

The tool checks each part and the complete movie against SHA-256. It leaves the parts intact. Add `--check` to verify the parts without writing a movie. Move the verified movie to `extended/masters/` to open the full-resolution timeline.

To rebuild the extended film from the original optics and hinge footage, also download the numbered parts of `Apple-Glass-6K-ProRes-4444-XQ.mov` and run `python3 reassemble.py --short`. Put that movie in `masters/`. Neither set of parts is needed to watch the included 1080p movie or scrub the lightweight edit.

## Where to edit

Open `extended/Edit.blend` in Blender 4.5.17 LTS. Use Home in the sequencer to fit the timeline. Picture is on track 3. Sound design and music are on tracks 2 and 1. Keep `extended/masters/` and `extended/mix/` alongside the file. The relative paths make the project portable. This timeline uses the 1080p print to keep edits light. For a full-resolution edit, place the XQ master in `extended/masters/` and open `extended/Edit-6K.blend`.

The supplied WAVs each contain 1,658,880 stereo sample frames. To keep a revised soundtrack aligned, use the stems directly. Blender 4.5.17 can append one audio buffer to a standalone WAV mixdown. For an edit that still runs 34.56 seconds at 48 kHz, trim that buffer with the following command.

```bash
ffmpeg -i Revision.wav -af atrim=end_sample=1658880 -c:a pcm_s24le Trimmed.wav
```

| Cycles scene | Blender frames | Where the motion lives |
| --- | --- | --- |
| 01_Descent | 66–214 | Product entrance and approach to the empty field |
| 02_Elements | 253–400 | Front optical element and the convergence of the internal rings |
| 03_Tracking | 577–936 | One camera, one pair, one continuous 7.2-second move over the arm, through the speaker close-up and back to the hinge |
| 04_Palette | 1273–1404 | Five linked frames and the camera easing away |
| 05_Look | 1441–1585 | The head-on product, titanium L and K, and moving reflection cards |

The five files live in `extended/scenes/`. The 11 original shots live in `scenes/`. The extended negative adds 934 Cycles renders. The XQ print copies 644 unaffected source frames directly from the earlier print. The balance is the opening title, the empty background behind the optical title and the last 47 frames of the LOOK hold.

The outer inlay and the chip remain on their respective surfaces. The 3D camera moves around the arm. At the speaker the camera follows the hinge in space, keeping the grille registered as the frame moves. The shutter covers 0.18944 of a frame through the tracking shot. The lens stops down over the button and grille. The frosted material still scatters light from the components below it.

The end of the fan supplies the final turn. The camera moves along its axis for LOOK. The letterforms are extruded profiles in the same light rig as the glasses. The compositor does not mix different product views. Its only two-source operation is on empty backgrounds at frames 214–251.

## Rebuild

Start in `Apple-Glass/` using the environment in [README.md](https://github.com/joe51111jwd/Launch-Vids/blob/0a42f3bf8a781f2a90f0d4a45242209d1b686f2f/Apple-Glass/README.md). Set `BLENDER` to the Blender 4.5.17 LTS executable. Install the earlier 6K ProRes master in `masters/`. A lower-resolution motion proof can use the included earlier 1080p movie alone.

Use a separate working copy for changes. Keep the frame sequence on a writable file system that supports hard links. The encoder creates temporary links to just the frames in each section and removes the links at the end of that section. The builder can overwrite scene files. It resumes existing frames, so move any affected PNGs and encoded sections aside first.

```bash
python src/long_sound.py
"$BLENDER" -b --factory-startup -t 10 --python-exit-code 1 \
    -P src/long_direct.py -- --save --takes 1,2,3,4,5
python src/long_print.py
python src/verify_extended.py
"$BLENDER" -b --factory-startup --python-exit-code 1 \
    -P src/check_scenes.py -- --extended
```

For the 1152 × 648 motion proof, keep the sound command and replace the full render and verification steps with the following.

```bash
python src/plates.py --proof
"$BLENDER" -b --factory-startup -t 6 --python-exit-code 1 \
    -P src/long_direct.py -- --quality proof --width 1152 --pass-name motion \
    --samples 40 --threshold 0.018
python src/long_print.py --stage proof
```

Rebuild a single editable shot with `--only-scene --takes 3`. To assemble the edit, use the command below. Append `--edit` after the final double dash for the 6K version. Use `--check` to reopen an existing timeline without overwriting it.

```bash
"$BLENDER" -b --factory-startup --app-template Video_Editing \
    --python-exit-code 1 -P src/edit_timeline.py --
```

## Source map

- `src/longform.py` specifies the performance and motion curves. `src/long_direct.py` sets the lights and keys the scene. `src/bookend.py` builds the last two metal letters and shapes the reflection across the lens.
- `src/conform.py` assembles the frames. `src/supers.py` places the three animated lines using supplied 6K masks. Rendering and playback require no font installation.
- `src/long_print.py` encodes the changed sections, copies clean XQ packets and assembles all outputs. `src/verify_extended.py` checks the decoded frames, duration, audio alignment and packet identity.
- `extended/mix/` contains the original score, the mechanical sounds and the full mix as 48 kHz, 24-bit stereo WAVs. With embedded audio muted, align the two stems at zero and set both gains to unity.
- For a private review only, `python src/long_sound.py --source /path/to/recording.mp3` uses the director's 130 BPM arrangement. Follow with `python src/long_print.py --stage listen --targets share uhd full`. Varispeed brings the track to 125 BPM and lowers pitch slightly. The recording and listening copies stay outside version control.
