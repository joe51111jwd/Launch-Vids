"""Regenerate KLIK-04 scratch performances and cue timing. See VOICES.md for setup."""
import argparse
import json
from pathlib import Path
from math import gcd
import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter, sosfilt, resample_poly
import onnxruntime as rt
from kokoro_onnx import Kokoro

ROOT = Path(__file__).resolve().parent
RATE = 48000
# Start and latest end in seconds, role, lines as printed, reading speed.
CUES = [
    (1.00, 1.95, "D", "You up?", .86),
    (4.05, 7.75, "N", "Meet KLIK-04. A drum machine with opinions.", .98),
    (8.00, 8.95, "O", "Kick.", .94),
    (9.50, 10.45, "O", "Clap.", .94),
    (11.00, 11.98, "O", "Hats.", .94),
    (12.50, 13.70, "O", "Bass.", .88),
    (14.20, 16.80, "N", "Tap a beat. It loops.", .95),
    (17.00, 19.65, "O", "Okay, lose the kick.", .92),
    (20.15, 21.60, "D", "I live there.", .82),
    (21.75, 22.95, "O", "Fine.", .83),
    (24.05, 27.65, "N", "Hold a pad to record any sound.", .94),
    (28.05, 29.70, "O", "Like what?", .88),
    (32.00, 33.30, "D", "That.", .84),
    (33.45, 35.65, "O", "That's my doorbell.", .86),
    (36.18, 37.75, "D", "Now it's a chord.", .89),
    (40.03, 43.85, "N", "Four pads. A mic. A very small speaker.", 1.00),
    (44.10, 45.75, "N", "In Paprika.", .97),
    (46.05, 47.60, "N", "Poolside.", .92),
    (48.08, 49.75, "N", "And Butter.", .94),
    (58.50, 59.85, "O", "Where are my keys?", 1.00),
    (60.10, 61.75, "D", "You're playing them.", .87),
    (66.05, 69.82, "N", "KLIK-04. House keys.", .90),
    (70.20, 71.70, "D", "Lock the door.", .85),
]

# Voice preset mixtures, phonemization locale, playback pitch multiplier.
CAST = {
    'N': ({'am_michael': 1.0}, 'en-us', 1.0),
    'O': ({'af_kore': .75, 'af_heart': .25}, 'en-us', 1.0),
    'D': ({'bf_alice': .8, 'bf_emma': .2}, 'en-gb', 1.08)
}

def prepare(x, hz, pitch):
    """Release silence at the edges, keep transients, match active speech levels."""
    src = round(hz * pitch)
    factor = gcd(RATE, src)
    x = resample_poly(x, RATE // factor, src // factor)
    x = sosfilt(butter(2, 70, btype='highpass', fs=RATE, output='sos'), x)
    active = np.flatnonzero(np.abs(x) > np.max(np.abs(x)) * .006)
    x = x[max(0,active[0]-864):active[-1]+1920]
    fade = np.sin(np.linspace(0, np.pi/2, 240))**2
    x[:240] *= fade
    x[-240:] *= fade[::-1]
    chunk = RATE//50
    power = np.mean(x[:len(x)//chunk*chunk].reshape(-1,chunk)**2,axis=1)
    rms = np.sqrt(np.mean(power[power>np.max(power)*.008]))
    x *= min(10**(-18.5/20)/rms, .88/np.max(np.abs(x)))
    return x

def edit(i, x):
    # These trims remove slight extra breath sounds on the little speaker.
    trims = {9: (.098, 1.086), 13: (.145, .615), 15: (0, 1.206), 21: (0,1.085), 23: (0,1.143)}
    if i in trims:
        start, end = trims[i]
        x = x[round(start * RATE):round(end * RATE)].copy()
        fade = np.sin(np.linspace(0, np.pi/2, 864))**2
        x[:864] *= fade
        x[-864:] *= fade[::-1]
    if i == 7:
        # Leave the loop room to answer.
        x = np.insert(x, round(.73*RATE), np.zeros(round(.28*RATE)))
    return x

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('model_dir', type=Path)
    parser.add_argument('--out', default=ROOT, type=Path)
    opts = parser.parse_args()
    opts.out.mkdir(parents=True, exist_ok=True)
    cfg = rt.SessionOptions()
    cfg.intra_op_num_threads = 2
    cfg.inter_op_num_threads = 1
    session = rt.InferenceSession(str(opts.model_dir/'kokoro-v1.0.onnx'), cfg, providers=['CPUExecutionProvider'])
    k = Kokoro.from_session(session, str(opts.model_dir/'voices-v1.0.bin'))
    scripts = []
    for i, (start, stop, speaker, text, speed) in enumerate(CUES, 1):
        role, lang, pitch = CAST[speaker]
        style = sum(weight*k.get_voice_style(v) for v,weight in role.items())
        line = text.replace('KLIK-04', 'Click oh four')
        for _ in range(4):
            raw, hz = k.create(line, style, speed=speed, lang=lang, trim=False)
            x = prepare(raw, hz, pitch)
            if len(x) / RATE < stop-start-.01:
                break
            speed *= (len(x) / RATE) / (stop - start - .05)
        if i == 22:
            # Each phrase gets a separate read on its own downbeat.
            def phrase(words):
                raw, hz = k.create(words, style, speed=.9, lang=lang, trim=False)
                return prepare(raw, hz, pitch)
            a, b = phrase('Click oh four.'), phrase('House keys.')
            x = np.concatenate([a, np.zeros(RATE*2-len(a)), b])
        x = edit(i, x)
        end = start + len(x)/RATE
        assert end <= stop, f'Cue {i} needs a new take'
        name = f'{i:02}.wav'
        print(name, speaker, f'{start:.3f} to {end:.3f} of {stop:.3f}', f'{speed:.2f}x', text, flush=True)
        write(opts.out/name, RATE, np.rint(x*32767).astype('<i2'))
        scripts.append(dict(id=i, start=start, end=round(end,6), stop=stop, speaker=speaker, text=text, file=name))
    (opts.out/'cues.json').write_text(json.dumps(scripts, indent=2)+'\n', encoding='utf-8')
if __name__=='__main__':
    main()
