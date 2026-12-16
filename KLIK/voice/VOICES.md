# KLIK-04 dialogue

The 72-second animatic uses 23 original lines read by synthetic scratch voices. These are timing and performance guides. The three roles use stock Kokoro voice presets without cloning an actor. For a live recording, give the reader a clean reference mix and the timing sheet in `cues.json`. Pronounce KLIK-04 as “Click oh four.”

| Code | Direction | Voice settings |
| --- | --- | --- |
| N | Warm, dry American commercial read. Give the final two phrases their own downbeats. | am_michael |
| O | Conversational American owner. Let the short percussion names hit with the pads. | 75% af_kore, 25% af_heart |
| D | A tiny British voice with a straight face. The joke is funnier if the device means it. | 80% bf_alice, 20% bf_emma, 1.08× pitch and playback |

Each numbered WAV is a dry mono 48 kHz, 16-bit PCM file. Place it at its `start` time in seconds from the start of the long edit. `end` marks the actual tail. `stop` gives the latest allowed tail for replacements. Cue 07 gives the beat a short pause before “It loops.” The last narrator cue lands “KLIK-04” at 66.05 seconds and “House keys” at 68.05 seconds.

## Optional regeneration

All dialogue is supplied as audio. The steps below are only needed to synthesize new takes. Run in a Python 3.12 virtual environment from this directory. The model files occupy about 337 MiB. They are external to this project.

```sh
python3 -m pip install kokoro-onnx==0.6.1 onnxruntime==1.32.0 numpy==2.5.5 scipy==1.18.1
mkdir -p models
curl --fail --location https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx --output models/kokoro-v1.0.onnx
curl --fail --location https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin --output models/voices-v1.0.bin
python3 dialogue.py models --out alternate
```

`dialogue.py` uses ONNX Runtime on the CPU. It trims edge noise, levels the lines, and checks the allowed windows. A few device takes have manual breath trims in `edit()`. Review these when changing the text or voices. With a replacement actor or new take, align their audio to the same start, then update the corresponding end time before mixing.

## Credits

- [Kokoro-82M by hexgrad](https://huggingface.co/hexgrad/Kokoro-82M) and [stock voice list](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md). Model released under Apache 2.0.
- [Kokoro ONNX by thewh1teagle](https://github.com/thewh1teagle/kokoro-onnx), MIT. [Model files v1.0](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0).
- Phoneme conversion uses the eSpeak NG library via the Python phonemizer package.

The reference files have these SHA-256 digests.

```
7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5  kokoro-v1.0.onnx
bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d  voices-v1.0.bin
```
