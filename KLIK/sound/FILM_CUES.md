# House Keys  /  72-second launch film

**Use `LaunchMix.wav` for picture.** It carries the music, effects and 23 dialogue takes. Place the first sample on the first frame. `Launch.srt` has English dialogue subtitles. The name and tagline get separate captions for the final hold.

| File | Contents | Integrated loudness | True peak |
|---|---|---:|---:|
| `LaunchMix.wav` | Full mix with synthetic scratch voices | −14.1 LUFS | −1.8 dBTP |
| `Extended.wav` | Clean music and effects for a dialogue recut | −12.2 LUFS | −1.6 dBTP |

Both use 24-bit PCM at 48 kHz, stereo. They run 72.000 seconds, or 3,456,000 sample frames. At 24 fps, the picture runs 1,728 frames. The music is in F♯ minor at 120 BPM, with a downbeat every two seconds. There are no external music or effects samples.

## Timing

The film opens on the hook, then gives the device the first word. Halfway through, the doorbell interrupts the pitch. KLIK turns the two chimes into a chord on the next pass. After the keyring reveal, the same metal clink joins the drums as percussion.

| Seconds | Frame from zero | Cue |
|---:|---:|---|
| 0.00 | 0 | Bright half-bar hook |
| 1.00 | 24 | Drop out for KLIK’s opening line |
| 2.00 | 48 | Hook resumes |
| 4.00 | 96 | Product name over the second chord |
| 8.00 | 192 | Kick alone |
| 9.50 | 228 | Add clap |
| 11.00 | 264 | Add hats |
| 12.50 | 300 | Add bass |
| 14.00 | 336 | Playback adds a bright call and response |
| 20.00 | 480 | Lose the kick. The bass makes a pitch dive |
| 23.00 | 552 | Restore the kick |
| 24.00 | 576 | Full groove under the recording demo |
| 30.00 | 720 | Hard stop. Isolated E5 and C♯5 chimes at 30.00 and 30.55 |
| 32.00 | 768 | Dialogue alone |
| 36.00 | 864 | Chop the bell into a riff, then harmonize the sample |
| 40.00 | 960 | Four spring clicks as the layers separate |
| 42.00 | 1008 | Ratchet faster as the unit closes |
| 44.00 | 1056 | Lock on Paprika |
| 46.00 | 1104 | Poolside, rising by a whole tone |
| 48.00 | 1152 | Butter, rising another whole tone |
| 50.00 | 1200 | Three full bars of the short film’s hook |
| 56.00 | 1344 | Snare roll and flywheel |
| 57.50 | 1380 | Cut to silence |
| 58.00 | 1392 | Isolated keyring and two keys |
| 60.00 | 1440 | Key clinks join the beat |
| 66.00 | 1584 | Two-bar brand hold |
| 70.00 | 1680 | Short sting and the device’s last word |
| 71.75 | 1722 | Key click |

## Rebuild

1. Run `python3 extended.py` in this folder to generate `Extended.wav` and `extended_hits.json`. The script uses NumPy and SciPy with the local physical models in `bell.py` and `metal.py`. Use `python3 extended.py --timing` for pad events alone.
2. Run `python3 mix.py` with FFmpeg on the path. It reads `../voice/cues.json` and the WAV takes beside it, mixes the dialogue, checks loudness and writes the stereo master and subtitles. When replacing the scratch voices, revisit the short tail fades on takes 15 and 23 and the timing of the two final brand captions.

The event list has 576 triggers in the format `[seconds, pad, strength]`. Each event marks a pad at full depression. Pads run 0 kick, 1 clap, 2 hat and 3 bass. Keep fractional times for music and use the picture rate for animation. The 24-second teaser uses the separate `HouseKeys.wav` and `hits.json` files.
