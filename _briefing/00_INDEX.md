# Apple Glass · Look closer

**The approved 34.56-second film runs at 6144 × 3456 and 50 fps.** The camera follows the speaker through the turn in a single take. The five colors converge to face the viewer. The two rims complete LOOK before the closing wordmark.

[Watch in 1080p](https://github.com/joe51111jwd/Launch-Vids/releases/download/apple-glass-1/Apple-Glass-Extended-1080p.mp4) · [Watch in 6K](https://github.com/joe51111jwd/Launch-Vids/releases/download/apple-glass-1/Apple-Glass-Extended-6K.mp4) · [Download editable sources](https://github.com/joe51111jwd/Launch-Vids/releases/download/apple-glass-1/Apple-Glass-Source.zip) · [All releases](https://github.com/joe51111jwd/Launch-Vids/releases/tag/apple-glass-1)

## Fast path

Read [01](01_FINISH.md), inspect [03](03_Frames.jpg) and use [02](02_EXTENDED.md) to open the edit. Consult [08](08_timeline_6K.json) for a frame-accurate change.

## Before changing the film

- The [production folder](https://github.com/joe51111jwd/Launch-Vids/tree/0a42f3bf8a781f2a90f0d4a45242209d1b686f2f/Apple-Glass) is pinned to `0a42f3b`. Open `Apple-Glass/extended/Edit.blend` for light playback. Install the XQ master before opening `Edit-6K.blend`. Keep the sibling `masters` and `mix` folders together.
- Count from zero in the reports and one in Blender. Each beat lasts 24 frames at 125 BPM. A 20 ms frame carries 960 stereo sample frames at 48 kHz.
- The public soundtrack is original. The 22.08-second assembly is retained for reuse. Continue from the files named **Extended**.
- The brief is locked at version 2. Follow [CR-001](https://github.com/joe51111jwd/Launch-Vids/blob/0a42f3bf8a781f2a90f0d4a45242209d1b686f2f/BRIEF_CHANGES.md) for the airborne direction. Preserve the approved cut when making variants.
- These are numbered reading copies. Run production scripts from the full source archive with their original filenames. The standalone download helper works under its numbered name too.

## Reading order

| File | Purpose |
| --- | --- |
| [00_INDEX.md](00_INDEX.md) | Start with the accepted cut, the edit location and the scope of this pack. |
| [01_FINISH.md](01_FINISH.md) | Review the picture decisions, test results and delivery limits. |
| [02_EXTENDED.md](02_EXTENDED.md) | Find the timing table, Linux build directions and Blender edit instructions. |
| [03_Frames.jpg](03_Frames.jpg) | Read twenty moments from the public cut in order, across each row. |
| [04_PROJECT_BRIEF.md](04_PROJECT_BRIEF.md) | Check the approved version 2 requirements before changing a shot. |
| [05_delivery.json](05_delivery.json) | Check the four formats, their hashes, clock and sound. |
| [06_quality.json](06_quality.json) | Compare the three high-resolution encodes and the seven original PNG stills. |
| [07_scenes.json](07_scenes.json) | See the five new scene ranges, object counts and render settings. |
| [08_timeline_6K.json](08_timeline_6K.json) | Locate the 12 picture sections, 14 cues and relative media paths. |
| [09_frames.json](09_frames.json) | Trace each of the 934 additional Cycles exposures to its take. |
| [10_longform.py](10_longform.py) | Adjust the performance, camera curves and source-frame mapping. |
| [11_long_direct.py](11_long_direct.py) | Find the Blender animation, focus, lights and shot builder. |
| [12_conform.py](12_conform.py) | See how the two cuts, titles and holds are assembled. |
| [13_bookend.py](13_bookend.py) | See how the metal L and K share the final product lighting. |
| [14_long_print.py](14_long_print.py) | Find the XQ passthrough and MP4 encoding paths. |
| [15_long_sound.py](15_long_sound.py) | Follow the rhythm and place a tactile cue. |
| [16_verify_extended.py](16_verify_extended.py) | Inspect timing, PCM, frame changes and packet identity. |
| [17_edit_timeline.py](17_edit_timeline.py) | Recreate or validate the two portable Blender edits. |
| [18_reassemble.py](18_reassemble.py) | Verify and join the downloaded XQ parts with Python 3.10 or later. |

## Exclusions

The pack omits movies, Blender binaries, full-resolution plates, audio, setup environments, external dependencies, private listening material, reference media, machine details and working logs. The [release](https://github.com/joe51111jwd/Launch-Vids/releases/tag/apple-glass-1) provides the public masters, stills and full production sources. See [the short cut](https://github.com/joe51111jwd/Launch-Vids/blob/0a42f3bf8a781f2a90f0d4a45242209d1b686f2f/Apple-Glass/TREATMENT.md) for the original shot breakdown.
