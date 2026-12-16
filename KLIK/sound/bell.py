"""Mechanical two-bar doorbell. Each call strikes one plate, including its tail.

For a classic descending minor third, play chime(659.255) at zero and
chime(554.365) at 0.55 s. Output is peak-normalized stereo at 48 kHz.
"""
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000


def chime(frequency):
    """One pitched brass bar with a nylon striker and a short room response."""
    f = float(frequency)
    if not 0 < f < SR / 2:
        raise ValueError('Frequency must be positive and below Nyquist.')
    t = np.arange(round(1.45 * SR)) / SR
    # The return stroke of the spring is a little softer than the powered stroke.
    bright = np.clip((f - 554.) / 105., 0., 1.)
    rng = np.random.default_rng(78 if bright > .5 else 79)
    # Clunk of the stop, then the short contact on the bar, a few ms later.
    noise = sosfilt(butter(2, [760, 7800], fs=SR, btype='bandpass', output='sos'),
                    rng.standard_normal(len(t)))
    pulse = (.29 * np.sin(2*np.pi*327*t) + .24 * noise) * np.exp(-t/.0041)
    u = np.maximum(0., t-.003)
    clack = (.17*noise + .22*np.sin(2*np.pi*1351*u)) * np.exp(-u/.0028)
    pulse += clack * (1 - np.exp(-u/.00012))
    # Flexural modes of a free-ended rectangular chime, plus the sympathetic
    # resonator tube. The inharmonic upper partials die away first.
    modes = [
        (1., 1., .335, .00052),
        (.9979, .19, .166, .0080),
        (2.751, .25+.12*bright, .15, .00034),
        (5.386, .09+.08*bright, .064, .00014),
        (8.886, .045+.045*bright, .028, .00011),
        (13.185, .041, .012, .00008),
    ]
    for ratio, gain, decay, attack in modes:
        if f*ratio < .47*SR:
            envelope = (1 - np.exp(-u/attack))*np.exp(-u/decay)
            pulse += gain * np.sin(2*np.pi*f*ratio*u) * envelope
    # Shared room geometry for the two strikes. Use short, decorrelated tails.
    rng = np.random.default_rng(94)
    stereo = np.zeros((len(t), 2))
    for channel in range(2):
        room = np.zeros(int(.4*SR))
        room[0] = 1.
        for ms, amp in [(4.8,.102), (8.7,-.078), (14.1,.067), (24.6,.043)]:
            room[round((ms + rng.uniform(-.26, .26))*.001*SR)] += amp
        time = np.arange(len(room))/SR
        tail = sosfilt(butter(2, 5800, fs=SR, output='sos'),
                       rng.standard_normal(len(room)))
        room += .0034 * tail * (time>.014) * np.exp(-time/.082)
        stereo[:, channel] = fftconvolve(pulse, room)[:len(t)]
    stereo *= np.clip((1.45 - t)/.085, 0., 1.)[:,None]**2
    return stereo/np.max(np.abs(stereo))
