"""HOUSE KEYS • KLIK–04, 24 s at 120 BPM.
Run python3 score.py to print stereo PCM and frame-independent pad events.
All oscillators, envelopes, impulse responses and percussion are generated here or in metal.py.
Dependencies: NumPy and SciPy. No samples or plug-ins required.
"""
from pathlib import Path
import json, sys
import numpy as np
from scipy import signal, ndimage

HOME = Path(__file__).resolve().parent
SR = 48000
END = 24
N = END*SR
KICK, CLAP, HAT, BASS = range(4)
events = []

def pad(t, idx, strength=1., *extra):
    events.append((round(t, 6), idx, strength, extra))

def b(t, note, length, strength=1., glide=0):
    pad(t, BASS, strength, note, length, glide)

for t in np.arange(.5, 4., .5):
    pad(t,KICK,1 if t in (.5, 1.5) else .94)
for t in [2.,2.5,3.5]:
    pad(t,CLAP,1 if t==2 else .87)
for t in [3.25,3.75]:
    pad(t,HAT,1. if t==3.25 else .80,'open')

def groove(t,style,weight=1.0):
    for i in range(4):
        pad(t+.5*i,KICK,(1 if i%2==0 else .94)*weight)
        if i % 2: pad(t+.5*i,CLAP,.95*weight)
        pad(t+.5*i+.25,HAT,(.87 if i%2==0 else .78)*weight,'open')
        if style and (i!=0):
            pad(t+.5*i+.138,HAT,(.46 if i==3 else .30)*weight,'closed')
    if style==2:
        pad(t+1.89,HAT,.45,'closed')
        pad(t+.888,CLAP,.28)
    if style==3:
        pad(t+1.875,KICK,.68)

def riff(t, root=30, variant=0):
    # MIDI F#1, D2 or B1. Slightly late sixteenths for the bass.
    if variant==0:
        steps=[(0,0,.296,1.,0),(.386,0,.091,.75,0),(.636,12,.10,.82,0),
               (.757,10,.207,.9,0),(1.137,7,.204,.86,0),(1.383,3,.094,.7,0),
               (1.636,5,.281,.9,2)]
    elif variant==1:
        steps=[(0,0,.344,1.,0),(.383,0,.093,.68,0),(.638,7,.174,.89,0),
               (.887,5,.094,.73,0),(1.0,4,.295,.88,0),(1.38,2,.09,.73,0),
               (1.64,-3,.116,.87,0),(1.779,-1,.173,.8,0)]
    elif variant==2:
        steps=[(0,0,.283,1.,0),(.384,0,.084,.65,0),(.635,12,.088,.85,0),
               (.75,10,.235,.97,0),(1.136,7,.19,.86,0),(1.386,10,.09,.69,0),
               (1.638,12,.102,.82,0),(1.773,15,.143,.74,0)]
    for offset, delta, duration, intensity, slide in steps:
        b(t+offset,root+delta,duration,intensity,slide)

groove(4.,0)
riff(4.)
pad(6.,KICK)
b(6.,38,.44,.9)
for t,style in [(8.,1),(10.,2),(12.,3)]:
    groove(t,style)
riff(8.)
riff(10.,38,1)
riff(12.,35,2)
for t in [14.,14.5,15.]:
    pad(t,KICK)
    pad(t+.25,HAT,.8,'open')
for dt,nt in [(0,37),(.388,37),(.636,44),(.884,40),(1.125,41),(1.25,44),(1.375,49)]:
    b(14.+dt,nt,.21 if dt==0 else .092,.92)
for i,t in enumerate([14.,14.25,14.5,14.75,14.875,15.,15.125,15.25,15.3125,15.375,15.4375]):
    pad(t,CLAP,round(.48+.048*i,3),'roll',i)

pad(17.5,KICK)
pad(17.5,CLAP,.93)
pad(17.75,HAT,.86,'open')
b(17.5,37,.18)
b(17.75,40,.095,.86)
b(17.887,37,.083,.78)
groove(18.,2)
groove(20.,1)
riff(18.)
riff(20.,38,1)
pad(22.,KICK)
pad(22.,CLAP,.9)
pad(22.,HAT,.81,'open')
b(22.,30,.54)
events.sort()
(HOME/'hits.json').write_text('[\n'+',\n'.join('  '+json.dumps([float(t),i,s]) for t,i,s,_ in events)+'\n]\n')
if '--timing' in sys.argv:
    print(len(events), 'events')
    sys.exit(0)

import metal

rng = np.random.default_rng(7411)
tau = 2*np.pi
timeline = np.arange(N)/SR
drums, bass, music, foley, reverb, echoes = [np.zeros((N,2)) for _ in range(6)]
duck = np.ones(N)

def clock(length):
    return np.arange(round(length*SR))/SR

def filt(x, cutoff, kind='lowpass', order=2):
    return signal.sosfilt(signal.butter(order,cutoff,kind,fs=SR,output='sos'),x,axis=0)

def band(x, f, upper, order=2):
    return filt(x,[f,upper],'bandpass',order)

def noise(t):
    return rng.normal(size=len(t))

def norm(x):
    return x/max(1.e-12,np.max(np.abs(x)))

def env(t,a=.002,d=.05,r=.005):
    return (1-np.exp(-t/a))*np.exp(-t/d)*np.minimum(1,(t[-1]-t)/r)

def gate(t,hold,a=.004,r=.02):
    return (1-np.exp(-t/a)) * np.exp(-np.maximum(0,t-hold)/r) * np.minimum(1,(t[-1]-t)/.005)

def pitch(n):
    return 440*2**((n-69)/12)

def place(bus, at, x, gain=1., pan=0):
    start = round(at*SR)
    end = min(N,start+len(x))
    target = max(start,0)
    if end<=target: return
    y = x[:,None] if x.ndim==1 else x
    bus[target:end] += y[target-start:end-start]*gain*np.sqrt([1-pan,1+pan])

def sine(phase):
    return np.sin(tau*phase)

def kickdrum():
    t=clock(.50)
    fundamental=48.9*t+1.77*(1-np.exp(-t/.039))+1.38*(1-np.exp(-t/.0076))+.46*(1-np.exp(-t/.0014))
    transient=band(noise(t),1450,8200)*env(t,.00005,.0024)
    body=(sine(fundamental)+.07*sine(2*fundamental-.18))*env(t,.0004,.148)
    punch=.31*sine(fundamental*2.09)*env(t,.0003,.026)
    dry=np.tanh(1.87*(body+punch+.24*transient))
    return norm(dry+.23*transient)

def handclap(scale=1):
    t = clock(.395)
    x = np.zeros(len(t))
    for i,delay in enumerate([0,.008,.0176,.029]):
        d=t-delay/scale
        e=env(np.maximum(d,0),.00024,.009/scale if i<3 else .047/scale)*(d>0)
        n=noise(t)
        palm=.32*band(n,620*scale,1850*scale)+.30*band(n,1110*scale,1430*scale)+.18*band(n,2800,9900)
        x+=e*palm
    x+=.085*env(t,.00025,.053)*sine(scale*(181*t+1.2*(1-np.exp(-t/.012))))
    x+=.030*env(t,.00024,.035)*sine(scale*(287*t+.7*(1-np.exp(-t/.013))))
    return norm(np.tanh(x*4.4))

def cymbal(open_hat):
    t=clock(.35 if open_hat else .11)
    phases=[(328,1.0),(562,.97),(744,.9),(897,.7),(1078,.81),(1159,.7)]
    # A bank of free-running square oscillators under a noise burst.
    brass=sum(lvl*np.sign(sine(f*t+rng.random())) for f,lvl in phases)
    n=noise(t)
    metallic=band(brass,7130,12300)+.82*band(n,5200,15300)
    metal_env = env(t,.001,.080 if open_hat else .017)
    x=metallic*metal_env + .79*band(n,2560,11410)*env(t,.00007,.0057)
    return norm(np.tanh(x*1.65))

def bassline(note, length, shift):
    t=clock(length+.12)
    hz=pitch(note)
    drift=2**((1.1*np.exp(-t/.012) + shift*np.clip((t-length+.086)/.068,0,1))/12)
    ph=np.cumsum(hz*drift)/SR
    # Harmonic rolloff tracks a resonant low-pass sweep over the first 80 ms.
    cut=249+1380*np.exp(-t/.063)
    x=.93*sine(ph)+.35*sine(2*ph+.045)
    for h in range(3,29):
        fr=h*hz/cut
        color=(.8+.58*np.exp(-((fr-.88)/.23)**2))/(1+fr**4)
        x+=1.63/h*color*sine(h*ph+.05*h)
    env1=gate(t,length,.0014,.022)*(.75+.25*np.exp(-t/.14))
    x=np.tanh(x*1.56)+.33*sine(ph)
    return norm(filt(x*env1,30,'highpass'))

def press(tune):
    t=clock(.109)
    ring=(sine(525*t*tune)+.42*sine(1321*t*tune)+.35*sine(3177*t*tune))*env(t,.00012,.0061)
    rattle=.58*band(noise(t),1100,7800)*env(t,.00006,.0037)
    bottom=sine((274*t+.38*(1-np.exp(-t/.001)))*tune)*env(t,.00012,.018)
    return norm(np.tanh(1.41*(ring+rattle+bottom)))

kick=kickdrum()
clap=handclap()
for at,idx,vel,params in events:
    if idx==KICK:
        place(drums,at,kick,.865*vel)
        d=clock(.42)
        curve=1-.78*vel*(np.cos(np.clip((d-.038)/.25,0,1)*np.pi)*.5+.5)**1.45
        start=round(at*SR)
        duck[start:start+len(d)]=np.minimum(duck[start:start+len(d)],curve)
    elif idx==CLAP:
        x=handclap(.88+.049*params[1]) if params else clap
        place(drums,at,x,.655*vel)
        place(drums,at+.009,handclap(1.01),.167*vel,-.66)
        place(drums,at+.014,handclap(1.033),.18*vel,.71)
        place(reverb,at,x,.145*vel)
    elif idx==HAT:
        x=cymbal(params[0]=='open')
        p=-.145 if params[0]=='open' else .32
        place(drums,at,x,.305*vel,p)
        place(reverb,at,x,.044*vel,-p)
    elif idx==BASS:
        place(bass,at,bassline(*params),.590*vel)
    if at<6. or 10<=at<12. or 14<=at<15.5 or at==22:
        prominent = at in [.5,2,3.25,4] and idx==[.5,2,3.25,4].index(at)
        amp=.44 if prominent else .134
        p=[-.2,.23,-.18,.23][idx]
        place(foley,at,press([.89,1.22,1.83,1][idx]),amp*vel,p)
        if prominent:
            place(foley,at-.031,press(1.57),.124,p)
            place(foley,at+.095,press(1.93),.125,p)

# Pitched chords, softened by the record-style low pass, triggered like slices.
voicings = {
 'F#m9':[57,61,64,68,73],
 'Dmaj9':[57,61,64,66,69],
 'Bm11':[57,61,62,66,73],
 'C#m7':[56,59,64,68,71],
 'C#7':[56,59,65,68,73],
}
def stab(notes, duration, cutoff, filt_fall=.21, reverse=False):
    t=clock(duration+.145)
    x=np.zeros((len(t),2))
    for i,n in enumerate(voicings[notes]):
        fr=pitch(n)
        for c in range(2):
            wow=.87*np.sin(tau*(3.1+rng.uniform(-.1,.1))*t+rng.random())
            ph=fr*t*(1+(c-.5)*.005)+(fr*.00015)*wow+rng.random()
            y=np.zeros(len(t))
            for h in range(1, min(16,int(15000/fr))):
                y+=sine(h*ph)/h
            y+=.71*sine(ph+.063*sine(3*ph)*np.exp(-t*12))
            x[:,c]+=y
    # Smoothly interpolate between two versions of the chord.
    bright=filt(x,cutoff)
    dull=filt(x,cutoff*.23)
    x=dull+(bright-dull)*np.exp(-t[:,None]/filt_fall)
    x=norm(np.tanh(x*.33))*gate(t,duration,.0021,.033)[:,None]
    x*=.68+.32*np.exp(-t[:,None]/.147)
    x=filt(x,185,'highpass')
    if reverse:
        x=x[::-1]
    return x

def chord(at,name,length,peak,cut=4900,reverse=False):
    x=stab(name,length,cut,reverse=reverse)
    place(music,at,x,peak)
    place(reverb,at,x,peak*.48)
    place(echoes,at,x,peak*.20)

# Single-voice chopped formants. The two open pitches are answered an octave lower.
def vowel(midi, length, shape):
    formants=[
        [(770,128,1.),(1210,151,.82),(2480,174,.40),(3660,318,.14)],
        [(402,142,1.),(1890,175,.69),(2680,205,.46),(3870,221,.13)],
        [(460,144,1.),(872,141,.88),(2240,238,.26),(3540,355,.22)],
    ][shape]
    t=clock(length+.08)
    f=pitch(midi)
    ph=f*(t-.00098*(1-np.exp(-t/.011))+.00021*sine(5*t)-.000067*sine(11*t))
    x=signal.sawtooth(tau*ph,width=.9)+.32*signal.sawtooth(tau*ph*1.007,width=.83)
    x+=.082*noise(t)+.095*band(noise(t),1620,11900)*np.exp(-t/.009)
    y=sum(amp*band(x,freq-bw*.5,freq+bw*.5,1) for freq,bw,amp in formants)
    y+=.038*sine(ph)
    return norm(np.tanh(3.55*y)*gate(t,length,.006,.017))

def chop(at,midi,length,shape,vol):
    x=vowel(midi,length,shape)
    place(music,at,x,vol)
    place(echoes,at,x,vol*.96,-.53)
    place(reverb,at,x,vol*.57)

# A recurring cut-and-answer in F# minor. Earlier bars use fewer slices.
def chorus(t,key,hot=0):
    chord(t,key,.302,.295,6400)
    chord(t+.38,key,.100,.183,4020)
    chord(t+.757,key,.173,.260,5400)
    chord(t+1.14,key,.258,.305,6100)
    chord(t+1.64,key,.173,.25,4950)
    if hot==0:
        melody=[(.13,73,.111,0),(.264,69,.095,1),(.644,68,.081,2),
                (.75,66,.237,0),(1.387,61,.093,2),(1.63,64,.246,1)]
    elif hot==1:
        melody=[(.13,73,.111,0),(.264,69,.095,1),(.644,68,.085,2),
                (.75,66,.12,0),(1.14,69,.20,1),(1.505,68,.083,2),(1.641,66,.174,0)]
    else:
        melody=[(.13,73,.111,0),(.264,69,.095,1),(.644,68,.081,2),
                (.75,66,.16,0),(1.13,69,.081,1),(1.38,71,.113,0),
                (1.64,73,.095,1),(1.773,76,.127,1)]
    for dt,n,l,v in melody:
        chop(t+dt,n,l,v,.212)

chord(3.495,'F#m9',.354,.187,2300,True)
chord(4.139,'F#m9',.165,.188,1630)
chord(4.755,'F#m9',.141,.201,2190)
chord(5.138,'F#m9',.264,.227,2860)
chord(5.638,'F#m9',.225,.221,3210)
chord(6.,'Dmaj9',1.34,.278,3800)
chord(6.75,'C#m7',1.045,.185,3100,True)
chorus(8.,'F#m9')
chorus(10.,'Dmaj9',1)
chorus(12.,'Bm11',2)
for i,(dt,length) in enumerate([(0,.355),(.50,.203),(.75,.196),(1.,.103),(1.125,.09),(1.25,.1),(1.375,.117)]):
    chord(14.+dt,'C#m7' if i<2 else 'C#7',length,.26,3400+480*i)
    chop(14.+dt,[68,68,68,70,71,72,73][i],length*.85,0,.174)
chord(17.5,'C#7',.205,.29)
chord(17.75,'C#7',.18,.23)
chorus(18.,'F#m9')
chorus(20.,'Dmaj9',1)
chord(22.,'F#m9',.28,.413,8400)
chop(22.,66,.28,0,.22)

def rush(start, stop, amp, reverse=False, bright=1.):
    t=clock(stop-start)
    u=t/(stop-start)
    if reverse: u=1-u
    envelope=u**1.6*np.minimum(1,t/.016)*np.minimum(1,(t[-1]-t)/.018)
    x=[]
    for side in range(2):
        n=noise(t)
        tone=band(n,141,612) + u*band(n,615,1710)*.38 + u**2*band(n,2850,9400)*.15*bright
        x.append(norm(tone*envelope)*amp)
    place(foley,start,np.stack(x,axis=1))

def servo(start,dur,up,amp,pan):
    t=clock(dur)
    q=t/dur
    ph= dur*(123*q+586*q**2) if up else dur*(1120*q-516*q**2)
    sw=band(noise(t),650,8200)*.22+.46*sine(ph)+.25*sine(ph*2.014)+.095*sine(ph*4.04)
    place(foley,start,norm(sw*np.sqrt(np.maximum(0,np.sin(q*np.pi)))),amp,pan)

def airstrike(at,amt):
    t=clock(1.3)
    boom=sine(36*t+.91*(1-np.exp(-t/.033)))*env(t,.0015,.227)
    place(foley,at,boom,amt)
    for side in (-.87,.87):
        fizz=band(noise(t),1700,13100)*env(t,.003,.31)
        place(foley,at,norm(fizz),amt*.62,side)

def key(at,seed,amp,pan=0.,rate=1.):
    x=metal.hit(seed)
    if rate!=1:
        x=signal.resample(x,round(len(x)/rate))
    place(foley,at,x,amp,pan)
    place(reverb,at,x,amp*.25,-pan)

# Metallic contact followed by the barely audible pull of a spring.
key(0,16,.372,-.18,.72)
place(foley,0,press(.77),.273)
rush(.056,.49,.149,bright=.52)
servo(.23,.20,True,.041,.15)
for start,stop,amp in [(1.3,1.5,.094),(1.75,2.,.15),(3.,3.25,.081),(3.58,4.,.195)]:
    rush(start,stop,amp)
airstrike(4.,.143)
# Separate the layers of the unit. Let the room ring between metal stops.
airstrike(6.,.235)
rush(5.63,5.999,.162)
rush(6.,6.63,.147,True)
servo(6.02,.376,False,.088,-.5)
for i,t in enumerate([6.093,6.264,6.52,6.765]):
    place(foley,t,press(1.-i*.09),.39,(-.52,.35,-.14,.48)[i])
    key(t+.015,i+61,.132,(-1)**i*.24,.56+i*.06)
for i,t in enumerate([7.,7.25,7.5,7.625,7.75,7.825]):
    place(foley,t,press(.9+.13*i),.32,(-1)**i*.233)
servo(7.365,.54,True,.082,.31)
rush(6.925,7.944,.265,bright=1.31)
key(8.,41,.315,.14,.69)
place(foley,8.,press(.84),.32)
airstrike(8.,.261)
airstrike(12.,.145)
rush(11.69,12.,.126)
rush(13.875,15.507,.307)
# A tightening flywheel leads into a near-vacuum.
t=clock(1.51)
q=t/t[-1]
flywheel=1.8**q*sine(94*t+78*t*t+66*t**3+188*t**4)
place(foley,14.,flywheel*(.038+.021*q)*q)
servo(15.245,.237,True,.102,-.255)
# Spotlight the real scale in isolation. No music under the first clinks.
place(foley,16.,metal.jingle(),.822)
rush(17.225,17.494,.209,bright=.76)
airstrike(17.5,.218)
for i,t in enumerate([17.5,17.75,18.25,18.881,19.25,19.638,19.75,20.25,20.881,21.25,21.64,21.75,22.]):
    key(t,70+i,.265 if t<22 else .475,.38*(-1)**i,1.0 if i%3==0 else .875)
rush(21.672,21.997,.129)
airstrike(22.,.20)
place(foley,23.75,press(1.14),.236)
key(23.754,85,.189,.12)

# Stereo slap returns. Small plate generated once from decorrelated noise.
def tails():
    for i,delay in enumerate([.1875,.375,.5625,.75]):
        x=band(echoes,500,6700-985*i)
        place(music,delay,x,.256*(.59**i),.62*(-1)**i)
    for ch in (0,1):
        t=clock(2.1)
        ir=band(noise(t),280,9100)*env(t,.028,.29)
        ir+=band(noise(t),355,3600)*env(t,.044,.45)
        ir[:round(.012*SR)]=0
        ir/=np.linalg.norm(ir)
        music[:,ch]+=signal.oaconvolve(ir,reverb[:,ch])[:N]*.53

tails()
def fadeout(a,b):
    return .5+.5*np.cos(np.pi*np.clip((timeline-a)/(b-a),0,1))

bass*=((.13+.87*duck)[:,None])
music*=((.3+.7*duck)[:,None])
bed=drums+bass+music
bed*=((fadeout(7.861,7.959)+1-fadeout(7.998,8.))[:,None])
cut=fadeout(15.468,15.506)
bed*=((cut+1-fadeout(17.43,17.49))[:,None])
foley*=((cut+1-fadeout(15.965,15.998))[:,None])
mix=bed+foley
mix=filt(mix,24,'highpass')
# The tiny speakers on phones benefit from a little extra low-mid drive.
mix+=.121*band(mix,138,886)
mix+=.075*filt(mix,3800,'highpass')
mix=np.tanh(mix*.661)
# Stereo-linked lookahead peak limiter. Leave headroom for AAC reconstruction.
peak=ndimage.maximum_filter1d(np.max(np.abs(mix),axis=1),size=round(.018*SR))
envelope=ndimage.uniform_filter1d(np.maximum(peak,.835),size=round(.006*SR))
mix*=.818/envelope[:,None]
mix*=fadeout(23.939,23.997)[:,None]
# 24 bit stereo PCM using an ordinary WAV header for editors.
import wave
dither=(rng.random(mix.shape)-rng.random(mix.shape))
frames=np.round(mix*(2**23-1)+dither).astype('<i4')
packed=frames.reshape(-1).view(np.uint8).reshape(-1,4)[:,:3].tobytes()
cache=HOME/'.HouseKeys.wav.part'
with wave.open(str(cache),'wb') as out:
    out.setparams((2,3,SR,N,'NONE','not compressed'))
    out.writeframes(packed)
cache.replace(HOME/'HouseKeys.wav')
print('Max abs',np.abs(mix).max(),'RMS',np.mean(mix**2)**.5,'L/R',np.corrcoef(mix.T)[0,1])
