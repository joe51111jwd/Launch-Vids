"""Contact sounds of a spring ring and two loose keys. Synthesized at 48 kHz."""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
# Each row is one body, with (mode Hz, relative coupling, decay seconds).
# A soft shoulder, two resonances of the blade, then shorter torsional modes.
_MODELS = [
    [(682,.20,.012), (1631,.86,.047), (2965,.54,.026), (4437,1,.065),
     (5242,.34,.025), (7636,.57,.033), (10020,.32,.021), (12462,.23,.012)],
    [(873,.19,.015), (2128,.81,.041), (3627,.57,.035), (5171,.82,.058),
     (6533,.56,.029), (8313,.45,.027), (10843,.46,.023), (12930,.19,.012)],
    [(516,.34,.021), (1160,.38,.014), (2387,.74,.057), (2522,.38,.04),
     (3938,.76,.041), (7132,.32,.032), (9195,.32,.015), (11825,.23,.01)]
]


def _band(x, low, high):
    return sosfilt(butter(2, [low, high], btype="bandpass", fs=SR, output="sos"),x)


def _strike(rng, pair, tuning, pinch, lock=False):
    """Contact force followed by damped, inharmonic modes of each rigid part."""
    n = int(.32*SR)
    t = np.arange(n)/SR
    impulse = _band(rng.normal(size=n),1750,14900) * np.exp(-t/.0016)
    impulse *= .87 if lock else .57
    # The plastic bracket conducts a short, lower thock on the latch.
    impulse += (1.18 if lock else .25)*np.exp(-t/.0042) * (
        np.sin(2*np.pi*(453*t+.56*(1-np.exp(-t/.0016)))) +
        .76*np.sin(2*np.pi*1187*t) + .5*np.sin(2*np.pi*2086*t))
    ring = np.zeros(n)
    for body, level in zip(pair,(1,.74)):
        for f, weight, tau in _MODELS[body]:
            # The angular contact point selects a new mixture on each strike.
            coeff = weight*level*rng.uniform(.25,1.1)*rng.choice([-1,1])
            freq = f*tuning[body]*rng.normal(1,.0015)
            sustain = tau*pinch*rng.uniform(.82,1.13)
            ring += coeff*np.sin((2*np.pi*freq)*t)*np.exp(-t/sustain)
    return (impulse + (.14 if lock else .235)*ring)*(1-np.exp(-t/.000051))


def _render(seed, contacts, seconds):
    rng = np.random.default_rng(seed)
    tuning = rng.uniform(.974,1.026,3)
    n = round(seconds*SR)
    y = np.zeros((n,2))
    for start, pair, gain, pan, pinch, lock in contacts:
        x = gain*_strike(rng, pair, tuning, pinch, lock)
        for ch, side in enumerate((-1,1)):
            at = round(start*SR+max(0,-pan*side)*26)
            k = min(n-at,len(x))
            y[at:at+k,ch] += x[:k]*np.sqrt(1+.66*pan*side)
    # A close stereo pair in a small, soft room.
    for ch in range(2):
        ir_t = np.arange(round(.23*SR))/SR
        ir = .0022*_band(rng.normal(size=len(ir_t)),650,7800)*np.exp(-ir_t/.039)
        for ms, amp in [(3.3,.075),(6.7,-.05),(13.1,.041),(19.8,-.03)]:
            ir[round((ms+rng.uniform(-.6,.6))*.001*SR)] += amp
        y[:,ch] += fftconvolve(y[:,ch],ir)[:n]
    y *= np.minimum(1,np.arange(n)[::-1]/(SR*.025))[:,None]
    y = np.tanh(y*1.6/np.max(np.abs(y)))
    return y/np.max(np.abs(y))


def hit(seed=1):
    """An isolated tap and its tiny rebound, ready to place on the beat."""
    return _render(seed, [
        (0, (seed%2,1-seed%2), 1, 0, 1.02, False),
        (.0128,(2,1), .28, .23, .64, False),
    ], .34)


def _contacts(seed):
    """A latch clicks shut, then two keys swing and chatter to rest."""
    return _render(seed, [
        (0,    (2,1), 1.0,  .00, .61, True),
        (.009, (2,0), .51, -.08, .86, False),
        (.043, (1,2), .48, -.17, .68, False),
        (.061, (0,1), .98, -.22, .92, False),
        (.073, (1,0), .47, -.22, .62, False),
        (.102, (2,1), .39, -.18, .71, False),
        (.139, (1,0), .56, -.12, .86, False),
        (.165, (0,2), .27, -.06, .77, False),
        (.225, (1,2), .21,  .10, .57, False),
        (.284, (0,1), .69,  .26, 1.1, False),
        (.291, (1,2), .39,  .27, .75, False),
        (.317, (0,1), .36,  .29, .68, False),
        (.361, (2,0), .16,  .27, .51, False),
        (.544, (1,0), .36, -.12, .84, False),
        (.562, (0,2), .24, -.13, .53, False),
        (.607, (1,2), .13, -.12, .72, False),
        (.796, (0,1), .20,  .06, .89, False),
        (.814, (2,1), .09,  .07, .66, False),
        (1.04, (0,1), .072, .00, .70, False),
    ], 1.40)


def jingle(seed=101):
    """Metal impacts played against the quieter rubbing of the split ring."""
    dry = _contacts(seed)
    n = len(dry)
    rng = np.random.default_rng(seed+1)
    x = np.zeros_like(dry)
    for at,level,pan in [
        (0,1.,-.03),(.042,.48,-.06),(.061,.94,-.22),(.082,.42,-.14),
        (.138,.66,-.165),(.174,.32,-.13),(.283,.78,.27),(.342,.36,.22),
        (.544,.52,-.13),(.602,.28,-.07),(.796,.36,.15),(1.04,.16,.06)
    ]:
        start = round(at*SR)
        t = np.arange(n-start)/SR
        # Short body sound, then a split group of upper partials beating against one another.
        tone = np.zeros(len(t))
        ratios = rng.uniform(.96,1.04,2)
        for f,g,d in [(347,.136,.023),(503,.128,.031),(1166,.10,.034),
                      (3462,.08,.05),(5940,.059,.094),(8640,.055,.087)]:
            freq = f*ratios[0 if f<800 else 1]
            detune = rng.uniform(.02,.042)
            a = g*np.exp(-t/d)
            tone += a*np.sin(2*np.pi*freq*t)*np.sin(2*np.pi*detune*freq*t + rng.uniform(0,2))
        # Each impact excites a very brief, broad flash as well.
        flash = _band(rng.normal(size=len(t)),1030,12600)*.56*np.exp(-t/.0033)
        flash += _band(rng.normal(size=len(t)),270,1380)*.34*np.exp(-t/.021)
        y = (flash+tone)*(1-np.exp(-t/.000067))
        x[start:] += y[:,None]*level*np.sqrt([1-pan,1+pan])
    t = np.arange(n)/SR
    for ch in [0,1]:
        sweep = sum(g*np.exp(-((t-at)/spread)**2) for at,g,spread in [
            (.030,.85,.040),(.211,.55,.104),(.434,.32,.138),(.748,.15,.080)])
        # Friction between the ring and the moving keys.
        slide = _band(rng.normal(size=n),1150,8520)*.021 + _band(rng.normal(size=n),260,1240)*.091
        x[:,ch] += sweep*slide*(1-np.exp(-t/.001))
    mix=np.tanh(dry*1.04 + x*1.18)
    return mix/np.max(np.abs(mix))
