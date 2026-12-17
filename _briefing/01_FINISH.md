# Picture and sound handoff

The owner approved the cut with the uninterrupted temple shot and the square-on LOOK ending. Keep the type scale, camera path and timing fixed for a master replacement. The frame and electronics are an independent concept.

## What to inspect

| Time | Image | Check |
| --- | --- | --- |
| 00.00 | Look closer. | The highlight moves through the letters. All three animated titles use masks drawn at delivery size. |
| 09.60 | Camera seats | The barrel enters the cavity. A small recoil coincides with the click. |
| 11.52–18.72 | Hardware | Follow a single camera over the top control, circuit and speaker as the hinge turns. The two-pixel seam at the control has been repaired. |
| 25.92 | Finishes | Count Graphite, Sky, Frost, Lilac and Coral. The title sits clear of the five frames. |
| 28.80–32.64 | Closing shot | The glasses stay square to the viewer. The lit letters arrive at 30.72 and the Glass wordmark follows at 32.64. |

## Delivery checks

- 1,728 pictures in each export. All presentation timestamps are 20 ms apart. The full decodes passed. Continuity checks flagged no isolated jumps or unexpected repeated runs. The final hold is intentional.
- 934 additional native 6K exposures rendered in Blender 4.5.17 LTS with Cycles, adaptive sampling up to 384 and threshold 0.007. The XQ master reuses 644 unchanged ProRes pictures bit for bit. Titles, the clean plate and the last hold account for the other 150.
- [The comparison log](06_quality.json) has 57 measurements at 19 positions. The XQ results run from 64.13 to 66.08 dB. A second comparison uses the seven 16-bit PNG stills. The speaker rim is the most demanding HEVC detail. Preserve fine reflections by grading from the XQ file.
- The 6K and 4K viewing prints are 10-bit HEVC. The 1080p print is H.264. The XQ encoder received 10-bit 4:4:4 Rec. 709 video. A decoder may expose a 12-bit pixel format.
- Each published music or effects stem contains 1,658,880 stereo sample frames at 48 kHz, 24 bit. Two unity-gain stems reproduce the full mix to one quantization step. The XQ audio equals that mix. Loudness is −14.0 LUFS with a true peak of −1.7 dBTP.
- Blender reopened 16 Cycles scenes plus both edits from the extracted source after placing the XQ master alongside the review movie. In the editor, the opener, speaker and LOOK matched independent decodes to two 8-bit values per channel or better. The source tree passed 69 tests, Ruff and compilation. Pyright passed on the delivery and download helpers and their tests.

## Restore a working copy

1. Extract [Apple-Glass-Source.zip](https://github.com/joe51111jwd/Launch-Vids/releases/download/apple-glass-1/Apple-Glass-Source.zip). Open `Apple-Glass/extended/Edit.blend` in Blender. The included 1080p film and WAV files are enough to review the timing.
2. For the full-resolution edit, save all eight Extended XQ segments and [SHA256SUMS.txt](https://github.com/joe51111jwd/Launch-Vids/releases/download/apple-glass-1/SHA256SUMS.txt) together. Allow at least 16 GB for the segments and the assembled movie. Run `python3 18_reassemble.py --folder /path/to/downloads` from this pack. Use `--check` for verification only.
3. Move the completed movie to `Apple-Glass/extended/masters/`. Open `Apple-Glass/extended/Edit-6K.blend`. The 7,724,732,189-byte public master has SHA-256 `f445d2945672817004dcd9522ba1c305920f35b60525a1b7f6e19de61f8f10e1`.
4. Save a variant before editing. Start from [the shot guide](02_EXTENDED.md) for relighting, animation or changes to the product. Rebuilding the full print also needs the five-part earlier ProRes source.
