# House Keys  /  KLIK–04

The four pads build the track one sound at a time. The keys get a beat of their own in the silence, then their clink joins the groove as a fifth instrument.

**Master**  ·  `HouseKeys.wav`  ·  24.000 seconds  ·  48 kHz stereo  ·  24-bit PCM  
**Music**  ·  F♯ minor  ·  120 BPM  ·  4/4  ·  12 frames per beat at 24 fps  
**Measured**  ·  −12.5 LUFS integrated  ·  −1.6 dBTP

| Seconds | Frame from zero | Sound |
|---:|---:|---|
| 0.000 | 0 | One metal tap and the pull of a spring |
| 0.500 | 12 | Kick starts the pulse |
| 2.000 | 48 | Clap strikes, then settles onto the backbeat |
| 3.250 | 78 | Open hat catches the offbeat |
| 4.000 | 96 | Bass riff opens the first full bar |
| 6.000 | 144 | Drums fall away, leaving a hanging chord and four mechanical stops |
| 8.000 | 192 | Parts lock together on the drop. Chopped synth hook comes in |
| 10.000 | 240 | D major ninth chord and extra pad clicks |
| 12.000 | 288 | Higher answer over B minor eleventh |
| 14.000 | 336 | Clap roll doubles in speed under a rising mechanical whine |
| 15.500 | 372 | Abrupt stop |
| 16.000 | 384 | Ring latches. The two keys clatter and swing to rest |
| 17.500 | 420 | Three bass pickups. Key clinks join the drums |
| 22.000 | 528 | Short F♯ minor ninth sting with a stereo tail |
| 23.750 | 570 | One last click |

Align the WAV with frame zero. The pad animation source is `hits.json`, with 173 entries of the form `[seconds, pad, strength]`. Pad 0 is kick, 1 clap, 2 hat, 3 bass. Each event marks the bottom of a pad press. Preserve fractional timing in the music.

Run `python3 score.py` from this folder to regenerate the WAV and pad events. Use `python3 score.py --timing` for events alone. The score and the key sounds in `metal.py` are synthesized from scratch using NumPy and SciPy. No external samples.
