"""Mix the 72-second KLIK launch. Inputs are Extended.wav and ../voice/cues.json + WAVs.
Requires NumPy, SciPy and FFmpeg. Writes LaunchMix.wav and Launch.srt.
"""
from pathlib import Path
import json, re, subprocess, wave
from math import pi
import numpy as np
from scipy import signal, ndimage
from scipy.io.wavfile import read

ROOT=Path(__file__).resolve().parent
VOICE=ROOT.parent/'voice'
RATE=48000
N=72*RATE
cues=json.loads((VOICE/'cues.json').read_text(encoding='utf-8'))
hz,bed=read(ROOT/'Extended.wav')
assert (hz,bed.shape)==(RATE,(N,2)) and bed.dtype==np.int32
bed=bed.astype(np.float64)/(2**31)
speech=np.zeros_like(bed)
duck=np.zeros(N)
rng=np.random.default_rng(432)

def sample(seconds):
    return round(seconds*RATE)

def ramp(n):
    return .5-.5*np.cos(np.linspace(0,pi,n))

def window(a,b,preroll,release,depth):
    start=sample(a)
    end=sample(b)
    x=max(0,start-sample(preroll))
    y=min(N,end+sample(release))
    curve=depth*np.concatenate((ramp(start-x),np.ones(end-start),ramp(y-end)[::-1]))
    duck[x:y]=np.maximum(curve,duck[x:y])

def eq(s,low,high):
    sos=signal.butter(2,[low,high],btype='bandpass',fs=RATE,output='sos')
    return signal.sosfiltfilt(sos,s,axis=0)

def active_rms(x):
    count=(len(x)//960)*960
    p=(x[:count].reshape(-1,960)**2).mean(axis=1)
    return np.sqrt(np.mean(p[p>np.max(p)*.008]))

def vocal(x,part):
    # Keep consonants clear above the rhythm. Compress slowly enough to keep the attack.
    x=eq(x,138 if part=='D' else 73,10900 if part=='D' else 16900)
    x+=.235*eq(x,1420,4220)
    level=np.sqrt(np.maximum(1.e-10,ndimage.uniform_filter1d(x*x,sample(.057))))
    gain=np.minimum(1.,(.093/level)**.361)
    x*=ndimage.uniform_filter1d(gain,sample(.031))
    y=np.column_stack((x,x))
    if part=='D':
        # A touch of metallic ring and a short stereo doubler on the device alone.
        t=np.arange(len(x))/RATE
        narrow=eq(x,360,5100)
        ring=narrow*np.sin(2*pi*t*53.4)
        for i in [0,1]:
            delay=.009+i*.005+.00052*np.sin(2*pi*t*3.05+pi*i)
            y[:,i]+=.154*ring+.116*np.interp(t-delay,t,narrow,left=0)
    # Keep all three at the same perceived distance.
    target={'D':-17.0,'N':-16.85,'O':-16.92}[part]
    y*=10**(target/20)/active_rms(np.mean(y,axis=1))
    y[:144]*=ramp(144)[:,None]
    y[-288:]*=ramp(288)[::-1,None]
    return .845*np.tanh(y/.845)

def stamp(sec):
    total=round(sec*1000)
    return f'{total//3600000:02d}:{(total//60000)%60:02d}:{(total//1000)%60:02d},{total%1000:03d}'

subs=[]
def caption(a,b,line):
    subs.append(f'{len(subs)+1}\n{stamp(a)} --> {stamp(b)}\n{line}\n')

for c in cues:
    role=c['speaker']
    start,end,stop=c['start'],c['end'],c['stop']
    fs,raw=read(VOICE/c['file'])
    assert fs==RATE and raw.ndim==1 and raw.dtype==np.int16
    at=sample(start)
    assert abs(at+len(raw)-sample(end))<=1 and end<=stop
    x=raw.astype(np.float64)/32768.
    # Feather two breaths at the ends of these particular scratch performances.
    if c['id'] in (15,23):
        a,b=(1.086,1.12) if c['id']==15 else (.904,1.021)
        if len(x)>sample(b):
            x[sample(a):sample(b)]*=ramp(sample(b)-sample(a))[::-1]
            x[sample(b):]=0
    speech[at:at+len(x)]+=vocal(x, role)
    # Full duck on sung and chord-heavy bars, lighter duck over the drum demo.
    depth=.74 if 8<=start<14 or 40<=start<44 else 1.
    if c['id']==20: depth=.28
    window(start-.019,end-.035,.219,.369,depth)
    until=min(stop,max(end+.185,start+.9))
    if c['id']==22 and end>68.3:
        caption(start,67.95,'KLIK-04.')
        caption(68.05,until,'House keys.')
    elif c['id']==2:
        caption(start,until,c['text'].replace('. A drum','.\nA drum'))
    else:
        caption(start,until,c['text'])

# Dialogue stays in the centre. The pulse continues beneath it while the
# competing midrange retracts a little further than the bass and stereo sides.
centre=np.mean(bed,axis=1)
mid=eq(centre,264,7110)
bed-=.376*(duck*mid)[:,None]
bed*=10**(-6.55*duck[:,None]/20)
combined=bed+speech

# Stereo-linked limiter followed by an EBU R128 measurement of the actual print.
def print_mix(gain,ceiling):
    x=combined*10**(gain/20)
    p=ndimage.maximum_filter1d(np.max(np.abs(x),axis=1),size=sample(.022))
    smoothed=ndimage.uniform_filter1d(np.maximum(p,ceiling),size=sample(.011))
    x*=ceiling/smoothed[:,None]
    dither=rng.random(x.shape)-rng.random(x.shape)
    data=(np.round(x*(2**23-1)+dither).astype('<i4')
          .reshape(-1).view(np.uint8).reshape(-1,4)[:,:3].tobytes())
    tmp=ROOT/'.mix.wav'
    with wave.open(str(tmp),'wb') as out:
        out.setparams((2,3,RATE,N,'NONE','not compressed'))
        out.writeframes(data)
    cmd=['ffmpeg','-nostdin','-hide_banner','-i',str(tmp),'-af','ebur128=peak=true','-f','null','-']
    log=subprocess.run(cmd,check=True,capture_output=True,text=True).stderr
    lufs=float(re.findall(r'I:\s+(-?[0-9.]+) LUFS',log)[-1])
    dbtp=float(re.findall(r'Peak:\s+(-?[0-9.]+) dBFS',log)[-1])
    print(f'{lufs:.1f} LUFS integrated, {dbtp:.1f} dBTP',flush=True)
    return lufs,dbtp

gain=-.85
ceiling=.817
for i in range(4):
    integrated,peak=print_mix(gain,ceiling)
    if abs(integrated+14.)<.16 and peak<=-1.5: break
    gain+=-14.-integrated
    if peak>-1.5: ceiling*=10**((-1.62-peak)/20)
assert abs(integrated+14.)<.35 and peak<=-1.5
(ROOT/'.mix.wav').replace(ROOT/'LaunchMix.wav')
(ROOT/'Launch.srt').write_text('\n'.join(subs),encoding='utf-8')
