"""HOUSE KEYS • KLIK–04, 72 s film score at 120 BPM.
Run python3 extended.py to print stereo PCM and frame-independent pad events.
All oscillators, envelopes, impulse responses and percussion are generated here or in metal.py and bell.py.
Dependencies: NumPy and SciPy. No samples or plug-ins required.
"""
from pathlib import Path
import json, sys
import numpy as np
from scipy import signal, ndimage

HOME = Path(__file__).resolve().parent
SR = 48000
END = 72
N = END*SR
KICK, CLAP, HAT, BASS = range(4)
events = []

def pad(t, idx, strength=1., *extra):
    events.append((round(t, 6), idx, strength, extra))

def b(t, note, length, strength=1., glide=0):
    pad(t, BASS, strength, note, length, glide)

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

def fill(t):
    for i,offset in enumerate([0,.25,.5,.75,.875,1,1.125,1.25,1.3125,1.375,1.4375]):
        pad(t+offset,CLAP,round(.48+.048*i,3),'roll',i)

# 00–08. Tease half a bar, pull back for a line and cut in on the downbeat.
for t in [0.,.5]:
    pad(t,KICK)
    pad(t+.25,HAT,.86,'open')
pad(.5,CLAP,.9)
b(0.,30,.27)
b(.385,30,.091,.77)
b(.637,42,.091,.83)
b(.757,40,.174,.87,-6)
for at,style in [(2.,1),(4.,2),(6.,1)]:
    groove(at,style)
riff(2.)
riff(4.,38,1)
riff(6.,35,2)

# 08–14. One pad enters every three beats.
for at in np.arange(8.,14.,.5): pad(at,KICK)
for at in [9.5,10.5,11.5,12.5,13.5]: pad(at,CLAP)
pad(11.,HAT,.92,'open')
for at in np.arange(11.25,14.,.50): pad(at,HAT,.79,'open')
for at,n,len_ in [(12.5,30,.307),(12.887,30,.096),(13.135,42,.091),
                  (13.257,40,.173),(13.638,37,.221)]:
    b(at,n,len_)

# 14–24. Overdubs, playback, then a missing kick.
for at,style in [(14.,0),(16.,1),(18.,2)]:
    groove(at,style)
riff(14.)
riff(16.,38,1)
riff(18.,35,2)
b(20.,37,.15,.79,-11)
for t in [20.5,21.5,22.5,23.5]:
    pad(t,CLAP,.62 if t<22 else .85)
for t in np.arange(20.25,24.,.5):
    pad(t,HAT,.63 if t<22 else .81,'open')
for dt,nt in [(0,37),(.38,37),(.635,44),(.886,40),(1.,41),(1.387,44),(1.638,49),(1.771,44)]:
    b(22.+dt,nt,.23 if dt in (0,1.) else .10,.88)
for t in [23.,23.5]: pad(t,KICK)

# 24–30. Full hook to the doorbell interruption.
for at,style in [(24.,1),(26.,2),(28.,1)]:
    groove(at,style)
riff(24.)
riff(26.,38,1)
riff(28.,35,2)
for i,t in enumerate([29.125,29.25,29.625,29.75,29.875]):
    pad(t,CLAP,.5+.08*i,'roll',i+2)

# 36–44. Chop up the bell, pull the hardware apart and stack it.
groove(36.,1)
groove(38.,2)
riff(36.)
riff(38.,38,1)
pad(40.,KICK)
b(40.,35,.43,.91)
for i,t in enumerate([42.,42.5,43.,43.25,43.5,43.625,43.75]):
    pad(t,CLAP,.3+.063*i,'roll',i)

# 44–50. Three colours, three rising bass roots.
groove(44.,0)
groove(46.,1)
groove(48.,2)
riff(44.,33,0)
riff(46.,35,2)
for dt,nt in [(0,37),(.388,37),(.636,44),(.884,40),(1.125,41),(1.25,44),
              (1.375,49),(1.639,49),(1.767,53)]:
    b(48.+dt,nt,.26 if dt==0 else .095,.92)
for i,t in enumerate([49.,49.25,49.625,49.75,49.875]):
    pad(t,CLAP,.53+.085*i,'roll',i+2)

# 50–58. The central drop from the short cut.
for t,style in [(50.,1),(52.,2),(54.,3)]:
    groove(t,style)
riff(50.)
riff(52.,38,1)
riff(54.,35,2)
for t in [56.,56.5,57.]:
    pad(t,KICK)
    pad(t+.25,HAT,.8,'open')
for dt,nt in [(0,37),(.388,37),(.636,44),(.884,40),(1.125,41),(1.25,44),(1.375,49)]:
    b(56.+dt,nt,.21 if dt==0 else .092,.92)
fill(56.)

# 60–72. Last chorus, with keys as a fifth instrument.
for t,style in [(60.,2),(62.,1),(64.,2),(66.,1),(68.,2)]:
    groove(t,style)
riff(60.)
riff(62.,38,1)
riff(64.,35,2)
riff(66.)
riff(68.,38,1)
pad(70.,KICK)
pad(70.,CLAP,.9)
pad(70.,HAT,.81,'open')
b(70.,30,.224)
events.sort()
(HOME/'extended_hits.json').write_text('[\n'+',\n'.join('  '+json.dumps([float(t),i,s]) for t,i,s,_ in events)+'\n]\n')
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
    if 8<=at<18 or 20<=at<24 or 56<=at<57.5 or at in (0,2,4,24,36,44,46,48,50,60,66,70):
        prominent = at in [8.,9.5,11.,12.5] and idx==[8.,9.5,11.,12.5].index(at)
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
 'Amaj9':[56,59,61,64,69],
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


# A second, brighter figure answers the formant lead in each new section.
def pop(at, midi, duration=.138, vol=.174, pan=0.):
    t=clock(duration+.135)
    p=pitch(midi)*(t-.000085*sine(5.71*t))
    mellow=sine(p+.15*np.exp(-t/.108)*sine(2*p))+.38*sine(p*1.004+.06)
    attack=.34*sine(2.005*p+.21)*np.exp(-t/.061)+.27*sine(3.01*p)*np.exp(-t/.078)
    x=norm((mellow+attack)*gate(t,duration,.0011,.033)*np.exp(-t/.31))
    place(music,at,x,vol,pan)
    place(echoes,at,x,vol*.82,-pan)
    place(reverb,at,x,vol*.65)

def sparkle(at, notes, vol=.139):
    for i,n in enumerate(notes):
        pop(at+.0625*i,n,.113,vol,(-1)**i*.385)

def disco(at,name,cut=4300,vol=.231):
    for dt,d,amp in [(.127,.17,.94),(.39,.083,.68),(.63,.11,.89),
                     (1.,.25,.97),(1.385,.098,.69),(1.637,.186,.93)]:
        chord(at+dt,name,d,vol*amp,cut)

def answer(t,variant=0):
    pitches = [[73,76,73,76,78,73,69],[73,76,73,78,80,78,76],
               [76,78,76,81,80,78,73]][variant]
    for i,(dt,l) in enumerate([(.13,.142),(.383,.19),(.757,.094),
                                (.888,.138),(1.142,.251),(1.51,.098),(1.638,.285)]):
        pop(t+dt,pitches[i],l,.184,.165*(-1)**i)

chord(0.,'F#m9',.306,.318,7400)
chord(.38,'F#m9',.108,.196,4900)
chord(.75,'F#m9',.136,.261,6300)
for dt,n in [(.13,73),(.264,69),(.644,68),(.75,66)]:
    chop(dt,n,.104,0,.193)
sparkle(0.,[69,73,76,81],.11)
chorus(2.,'F#m9')
chorus(4.,'Dmaj9',1)
disco(6.,'Bm11')
answer(6.,2)

# The demo leaves audible space for each new pad.
chord(12.135,'F#m9',.22,.124,1400,True)
chord(12.633,'F#m9',.218,.162,1600)
chord(13.135,'F#m9',.156,.163,1960)
chord(13.644,'F#m9',.207,.186,2560)
disco(14.,'F#m9',2750,.198)
pop(14.75,73,.179,.139,-.27)
pop(15.39,69,.136,.127,.27)
disco(16.,'Dmaj9',3820)
answer(16.)
chorus(18.,'Bm11',2)
chord(20.,'C#m7',.095,.238,1780)
pop(20.25,61,.132,.126)
pop(20.51,56,.087,.109)
chord(21.13,'C#m7',.17,.132,970)
chord(21.64,'C#m7',.155,.147,1380)
chord(22.13,'C#m7',.188,.178,2120)
chord(22.64,'C#m7',.165,.193,3100)
chord(23.,'C#7',.241,.247,4920)
chord(23.38,'C#7',.11,.212,5150)
chord(23.638,'C#7',.19,.285,5830)
sparkle(23.638,[68,71,73,77])
chorus(24.,'F#m9')
disco(26.,'Dmaj9',5250)
answer(26.,1)
chorus(28.,'Bm11',2)
sparkle(29.5,[69,73,76,78],.105)

# The same two doorbell notes which interrupt the film now become a new riff.
import bell
ding=bell.chime(pitch(76))
dong=bell.chime(pitch(73))
place(foley,30.,ding,.655)
place(foley,30.55,dong,.597)
# Once the voice says “chord”, add two pitched copies of the sampled plates.
low_a = signal.resample_poly(dong,126,100,axis=0)
low_fs = signal.resample_poly(dong,150,100,axis=0)
for bar,name in [(36.,'F#m9'),(38.,'Dmaj9')]:
    disco(bar,name,3720,.198)
    rhythm=[(0,ding,.338),(.5,dong,.215),(.76,dong,.115),
            (1.133,ding,.222),(1.39,ding,.098),(1.647,dong,.259)]
    if bar==38.:
        rhythm=[(0,ding,.189),(.25,ding,.123),(.50,dong,.318),
                (1.,dong,.197),(1.25,ding,.107),(1.393,dong,.185),(1.75,ding,.171)]
    for i,(dt,sound,length) in enumerate(rhythm):
        t=clock(length+.057)
        clip=sound[:len(t)]*gate(t,length,.00042,.012)[:,None]
        if bar+dt>=37.6:
            upper = dong if sound is ding else ding
            harmony = (.76*upper[:len(t)] + .91*low_a[:len(t)] + .59*low_fs[:len(t)])
            clip = (.72*clip + .51*harmony*gate(t,length,.002,.012)[:,None])
        place(foley,bar+dt,clip,.472 if dt<1 else .367,.14*(-1)**i)
        place(echoes,bar+dt,clip,.28,(-1)**i*.36)
        place(reverb,bar+dt,clip,.184)
chord(40.,'Bm11',1.84,.281,3800)
chord(41.46,'C#m7',1.282,.198,3300,True)
chord(42.55,'C#7',1.14,.224,5200,True)
for i,midi in enumerate([61,66,69,73]):
    pop(40.138+.37*i,midi,.584,.115,(-1)**i*.462)
for i,(bar,name) in enumerate([(44.,'Amaj9'),(46.,'Bm11'),(48.,'C#m7')]):
    sparkle(bar,[[64,69,73,76],[66,69,73,78],[68,71,76,80]][i],.167)
    chord(bar,name,.335,.264,4350+1220*i)
    chord(bar+.641,name,.267,.22,3500+940*i)
    chord(bar+1.134,name if i<2 else 'C#7',.219,.252,4200+1060*i)
    chord(bar+1.639,name if i<2 else 'C#7',.225,.276,4700+1220*i)
    for j,n in enumerate([[64,69,73],[66,69,73,76],[68,71,73,77,80]][i]):
        chop(bar+1.125+.167*j,n,.116,j%3,.178)

# Short-cut motif, ratchet and final refrain.
for t in [50.,60.]:
    chorus(t,'F#m9')
    chorus(t+2.,'Dmaj9',1)
    chorus(t+4.,'Bm11',2)
for i,(dt,length) in enumerate([(0,.355),(.50,.203),(.75,.196),(1.,.103),(1.125,.09),(1.25,.1),(1.375,.117)]):
    chord(56.+dt,'C#m7' if i<2 else 'C#7',length,.26,3400+480*i)
    chop(56.+dt,[68,68,68,70,71,72,73][i],length*.85,0,.174)
disco(66.,'F#m9',5800,.257)
answer(66.)
chorus(68.,'Dmaj9',1)
sparkle(69.63,[66,69,73,76])
chord(70.,'F#m9',.169,.43,8400)
chop(70.,66,.18,0,.22)
pop(70.,78,.157,.192)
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


# Contacts, speed ramps and mechanical details.
key(0.,16,.286,-.143,.86)
airstrike(0.,.142)
servo(.818,.174,False,.127,.15)
airstrike(2.,.173)
rush(3.657,3.994,.138)
airstrike(4.,.174)
rush(7.45,7.948,.174)
for at in [9.5,11.,12.5,14.,16.,18.,23.,24.,26.,28.]:
    rush(at-.192,at,.126)
airstrike(14.,.157)
airstrike(18.,.166)
# Bass line falls down the stairs as the kick disappears.
servo(20.,.169,False,.108,-.127)
place(foley,20.,press(.89),.318)
place(foley,20.209,press(.57),.224)
place(foley,23.,press(1.31),.365)
airstrike(23.,.183)
rush(23.569,24.,.192)
airstrike(24.,.183)
rush(28.726,29.988,.193)
airstrike(36.,.137)

# Four spring detents, then a series of locks as the layers return.
airstrike(40.,.235)
rush(39.63,39.999,.162)
rush(40.,40.74,.147,True)
servo(40.02,.466,False,.088,-.5)
for i,t in enumerate([40.139,40.509,40.879,41.249]):
    place(foley,t,press(1.-i*.09),.39,(-.52,.35,-.14,.48)[i])
    key(t+.015,i+61,.132,(-1)**i*.24,.56+i*.06)
for i,t in enumerate([42.,42.5,43.,43.25,43.5,43.75]):
    place(foley,t,press(.9+.13*i),.32,(-1)**i*.233)
servo(43.257,.623,True,.082,.31)
rush(42.187,43.944,.265,bright=1.31)
key(44.,41,.315,.14,.69)
place(foley,44.,press(.84),.32)
for i,t in enumerate([44.,46.,48.]):
    airstrike(t,.205)
    place(foley,t,press(.75+i*.167),.283,-.215+.215*i)
    if i: rush(t-.37,t,.157)
rush(48.641,49.932,.246,bright=1.24)
airstrike(50.,.261)
airstrike(54.,.145)
rush(53.69,54.,.126)
rush(55.875,57.507,.307)
t=clock(1.51)
q=t/t[-1]
flywheel=1.8**q*sine(94*t+78*t*t+66*t**3+188*t**4)
place(foley,56.,flywheel*(.038+.021*q)*q)
servo(57.245,.237,True,.102,-.255)
place(foley,58.,metal.jingle(),.822)
airstrike(60.,.218)
for j,bar in enumerate([60.,62.,64.,66.,68.]):
    for i,offset in enumerate([.25,.881,1.25,1.638,1.75]):
        key(bar+offset,70+5*j+i,.263,.38*(-1)**i,1.0 if i%3==0 else .875)
    if j in (0,3,4):
        key(bar,100+j,.31)
rush(65.689,66.,.148)
airstrike(66.,.182)
rush(69.672,69.997,.129)
key(70.,91,.396)
airstrike(70.,.20)
place(foley,71.75,press(1.14),.236)
key(71.754,85,.189,.12)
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

# Only the two bell strikes, the keyring and the final click survive these cuts.
def pause(bus, end, start, release=.027):
    a=int(round((end-release)*SR))
    b=int(round(end*SR))
    c=int(round((start-.001)*SR))
    d=int(round(start*SR))
    bus[a:b]*=(.5+.5*np.cos(np.linspace(0,np.pi,b-a)))[:,None]
    bus[b:c]=0
    bus[c:d]*=(.5-.5*np.cos(np.linspace(0,np.pi,d-c)))[:,None]
for bus in [bed,foley]:
    pause(bus,1.,2.)
    pause(bus,7.965,7.969,.019)
    pause(bus,57.5,58. if bus is foley else 60.)
    pause(bus,70.47,71.75 if bus is foley else 71.96,.161)
pause(bed,30.,36.,.011)

pause(bed,43.95,44.,.065)
pause(bed,49.95,50.,.047)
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
mix*=fadeout(71.939,71.997)[:,None]
# 24 bit stereo PCM using an ordinary WAV header for editors.
import wave
dither=(rng.random(mix.shape)-rng.random(mix.shape))
frames=np.round(mix*(2**23-1)+dither).astype('<i4')
packed=frames.reshape(-1).view(np.uint8).reshape(-1,4)[:,:3].tobytes()
cache=HOME/'.Extended.wav.part'
with wave.open(str(cache),'wb') as out:
    out.setparams((2,3,SR,N,'NONE','not compressed'))
    out.writeframes(packed)
cache.replace(HOME/'Extended.wav')
print('Max abs',np.abs(mix).max(),'RMS',np.mean(mix**2)**.5,'L/R',np.corrcoef(mix.T)[0,1])
