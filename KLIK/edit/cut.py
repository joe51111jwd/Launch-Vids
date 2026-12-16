"""KLIK-04 edit, moving type, lighting backplates & delivery.
The source files are straight-alpha 16:9 Cycles plates at 24 fps.
"""
import argparse,json,math,subprocess,sys
from pathlib import Path
from functools import lru_cache
from math import pi,sin,cos,exp
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance,ImageOps
import numpy as np
HOME=Path(__file__).resolve().parent.parent
INK='#191921';BONE='#FFF5DF';RED='#FF541E';YELLOW='#FFBF27';SKY='#74CDFF'
gradients={
    'night':('#08080C','#353341'),'hot':('#F4420C','#FF9948'),
    'day':('#E3D9C8','#FFFEF5'),'blue':('#4EA5E5','#DFF6FF'),
    'pool':('#0540BD','#3983F4'),'yellow':('#FFA516','#FFF3AD'),
    'silver':('#9CA8BE','#F3FAFF'),'rest':('#050508','#141217'),
    'lilac':('#A897EF','#E2DFFF')}
def sat(v):return max(0,min(1,v))
def ease(u):
    u=sat(u);return u*u*(3-2*u)
def easeout(u):return 1-(1-sat(u))**3
def hexrgb(h):return np.array([int(h[j:j+2],16) for j in (1,3,5)],dtype=np.float32)
@lru_cache(maxsize=7)
def back(kind,w,h):
    lo,hi=map(hexrgb,gradients[kind]);Y,X=np.ogrid[0:1:144j,0:1:256j]
    t=np.exp(-((X-.405)**2/.318+(Y-.375)**2/.49))
    a=lo+(hi-lo)*t[:,:,None]
    return Image.fromarray(np.uint8(a)).resize((w,h),Image.Resampling.BICUBIC)
@lru_cache(maxsize=130)
def font(px,b=440):
    fn='DejaVuSansMono-Bold.ttf' if b=='mono' else 'Outfit.ttf'
    a=ImageFont.truetype(str(HOME/'assets'/fn),size=px)
    if b!='mono':a.set_variation_by_axes([b])
    return a
def logo(draw,x,y,h,color,scale=1):
    k=[(0,0),(.32,0),(.32,.36),(.38,.36),(.61,0),(.99,0),(.64,.51),(.99,1),(.61,1),(.36,.65),(.32,.65),(.32,1),(0,1)]
    l=[(0,0),(.74,0),(.74,.27),(.32,.27),(.32,1),(0,1)]
    i=[(0,0),(.32,0),(.32,1),(0,1)]
    for a,path in [(0,k),(1,l),(1.81,i),(2.215,k)]:
        draw.polygon([((x+(u+a+.17*v)*h)*scale,(y+(1-v)*h)*scale) for u,v in path],color)
    draw.text(((x+3.48*h)*scale,(y-.016*h)*scale),'04',font=font(round(h*.408*scale),'mono'),anchor='lt',fill=color)
def plate_path(opts,f):
    if opts.proxy and opts.long and 1200<=f<1428:
        return opts.shared/('%04d.png'%((f-1008)//2*2))
    if opts.proxy and not opts.long and f==93:return opts.plates/'0093.png'
    if opts.proxy:f=f//2*2
    return opts.plates/('%04d.png'%f)
@lru_cache(maxsize=8)
def get(p):
    a=Image.open(p).convert('RGBA')
    # Mild saturation protection for broadcast/sRGB graphics on AgX plates.
    a=ImageEnhance.Color(a).enhance(1.14)
    a=ImageEnhance.Contrast(a).enhance(1.035)
    return a
@lru_cache(maxsize=10)
def shadow(w,h):
    size=(w,h);X,Y=np.meshgrid(np.linspace(-1,1,128),np.linspace(-1,1,32))
    a=Image.new('RGBA',(128,32),(33,18,18,0))
    a.putalpha(Image.fromarray(np.uint8(92*np.exp(-4.8*X**2-6.7*Y**2))))
    return a.resize(size,Image.Resampling.BILINEAR)
def compose(opts,f):
    W=opts.width;H=round(W*9/16);K=W/960
    full=opts.long
    h=f-1008 if full and 1200<=f<1428 else f if not full else -1
    sh=0;ground=False;kind='day';reflect=False
    if h>=0:
        kind='night' if h<144 else 'silver' if h<192 else 'hot' if h<240 else 'night' if h<288 else 'day' if h<336 else 'hot' if h<372 else 'rest' if h<384 else 'blue' if h<420 else 'night' if h<456 else 'day' if h<528 else 'hot'
        ground=456<=h<528
    elif f<192:
        kind='hot'
        sh=-211*ease((f-85)/29)
        ground=f>=94
    elif f<336:kind='day'
    elif f<480:
        kind='blue';sh=200*easeout((f-341)/31);ground=f>=367
    elif f<624:kind='day'
    elif f<672:kind='hot'
    elif f<720:kind='hot';sh=-205;ground=True
    elif f<768:kind='pool'
    elif f<804:kind='day'
    elif f<864:kind='blue';sh=205;ground=True
    elif f<912:kind='day'
    elif f<960:kind='pool'
    elif f<1056:kind='silver'
    elif f<1200:
        kind=['hot','blue','yellow'][(f-1056)//48];sh=195;ground=True
    elif f<1440:kind='blue'
    elif f<1488:kind='night'
    elif f<1584:kind='day';ground=True
    elif f<1680:kind='hot';sh=192;ground=True;reflect=True
    canvas=back(kind,W,H).copy()
    draw=ImageDraw.Draw(canvas)
    def txt(x,y,msg,sz=50,weight=450,color=INK,anchor='lt'):
        draw.text((round(x*K),round(y*K)),msg,font=font(round(sz*K),weight),anchor=anchor,fill=color)
    def lines(x,y,L,sz=50,weight=430,cc=INK,onset=None,delta=7):
        for i,line in enumerate(L):
            if onset is None or f>=onset+i*delta:
                offset=0 if onset is None else 9*(1-easeout((f-onset-i*delta)/4))
                txt(x,y+sz*1.03*i+offset,line,sz,weight,cc)
    def rect(x,y,w,height,r,col):
        draw.rounded_rectangle((x*K,y*K,(x+w)*K,(y+height)*K),r*K,col)
    def dot(x,y,r,col):
        draw.ellipse(((x-r)*K,(y-r)*K,(x+r)*K,(y+r)*K),col)
    def past(im,centerx,centery,width):
        size=(round(width*K),round(width*K*9/16))
        v=im.resize(size,Image.Resampling.LANCZOS)
        canvas.paste(v,(round(centerx*K-size[0]/2),round(centery*K-size[1]/2)),v)
    if 240<=h<288:
        # Four symbols become a mirrored live level display.
        for i,col in enumerate([BONE,RED,SKY,YELLOW]):
            v=max([0]+[k*exp(-.33*(h-round(24*t))) for t,j,k in beatlist if j==i and 0<=h-round(24*t)<14])
            for sgn in (-1,1):
                for k in range(9):
                    xp=480+sgn*(262+20*k)
                    rect(xp-6,165+i*63,12,25,6,col if k<=round(v*8) else '#423D47')
    if h<528:
        source=get(plate_path(opts,f))
        if 288<=h<336:
            r=(h-288)/48
            pitch=247-44*sin(r*pi);gap=pitch*1.038
            for i in range(-2,3):
                for j in range(-4,5):
                    px=480+j*pitch+((i%2)*.5-.25)*pitch+1.14*pitch*(r-.5)
                    py=270+i*gap+.14*pitch*j+13*sin(2*pi*r+i*.8+j*.8)
                    if px<-125 or px>1085 or py<-106 or py>646:continue
                    scale=1+.06*cos(2*pi*(h-288)/12+j*1.6-i)
                    past(source,px,py,pitch*1.81*scale)
        else:
            if ground:
                box=source.getchannel('A').getbbox()
                if box:
                    by=round(H*box[3]/source.height)
                    sw=443 if sh else 725
                    v=shadow(round(sw*K),round(62*K))
                    canvas.paste(v,(round((480+sh-sw/2)*K),by-round(24*K)),v)
                    if reflect:
                        refl=ImageOps.flip(source.crop(box)).resize((round((box[2]-box[0])*W/source.width),max(1,round((box[3]-box[1])*H/source.height*.85))))
                        alpha=np.array(refl.getchannel('A'))
                        refl.putalpha(Image.fromarray(np.uint8(alpha*np.linspace(.25,0,refl.height)[:,None])))
                        canvas.paste(refl,(round(sh*K+W*box[0]/source.width),by),refl)
            past(source,480+sh,270,960)
    if not full:
        if h>=528:
            y=164+6*(1-easeout((h-528)/4))
            logo(draw,295,y,92,INK,K)
            if h>=531:txt(480,297,'HOUSE KEYS.',57,780,INK,'mt')
            if h>=538:txt(480,379,'KEYCHAIN DRUM MACHINE',18,'mono',INK,'mt')
            if h>=570:dot(706,171,6,BONE)
        return canvas
    if 24<=f<46:lines(55,229,['you','up?'],54,460,onset=24,delta=4)
    if 106<=f<192:
        logo(draw,535,170+12*(1-easeout((f-106)/7)),79,INK,K)
        if f>122:lines(540,284,['a drum machine','with opinions.'],43,420,onset=123,delta=21)
    if 348<=f<408:
        lines(67,157,['tap a beat.','it loops.'],56,460,onset=348,delta=18)
        for j in range(16):
            x=72+j*18+(j//4)*11;y=333
            a=((f-336)//3)%16
            dot(x,y,6 if j%4==0 else 4,INK if j<=a else BONE)
    if 408<=f<480:
        lines(65,175,['okay,','lose the kick.'],57,450,onset=408,delta=9)
        if f>=449:
            x=66;y=293;w=314*easeout((f-449)/8)
            draw.line((x*K,y*K,(x+w)*K,(y-19)*K),RED,round(K*5))
    if 484<=f<521:lines(39,227,['i live','there.'],51,460,onset=484,delta=14)
    if 522<=f<544:txt(63,259,'fine.',48,440)
    if 576<=f<672:
        rect(52,48,259 if f<624 else 208,54,27,INK)
        dot(81,75,9,RED if (f//8)%2 else BONE)
        txt(103,75,'hold to record' if f<624 else 'listening…',28,480,BONE,'lm')
    if 672<=f<720:lines(525,220,['like what?'],68,460,onset=673)
    if 720<=f<768:
        txt(46,247,'ding',78,470,BONE)
        if f>=733:txt(708,247,'dong',78,470,BONE)
    if 768<=f<804:txt(50,238,'that.',60,480)
    if 804<=f<864:lines(63,193,["that's my","doorbell."],62,440,onset=804,delta=13)
    if 868<=f<911:lines(38,231,["now it's","a chord."],44,470,onset=868,delta=12)
    if 1056<=f<1200:
        j=(f-1056)//48
        for i,name in enumerate(['paprika','poolside','butter']):
            if i<=j:
                txt(75,158+74*i,name,66,610 if i==j else 370,INK if i==j else '#514848')
                if i==j:dot(51,191+74*i,8,INK)
    if 1404<=f<1440:
        lines(722,306,['where are','my keys?'],40,480,onset=1404,delta=10)
    if 1443<=f<1488:
        rect(48,431,382,61,30,INK)
        txt(78,460,"you're playing them.",34,470,BONE,'lm')
    if 1584<=f<1680:
        logo(draw,74,171,85,INK,K)
        if f>=1633:txt(77,294,'house keys.',60,550)
        if f>=1648:txt(80,376,'KEYCHAIN DRUM MACHINE',17,'mono')
    if 1685<=f<1722:
        lines(42,222,['lock','the door.'],45,460,onset=1685,delta=9)
    return canvas
beatlist=json.loads((HOME/'sound/hits.json').read_text())
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--long',action='store_true')
    p.add_argument('--proxy',action='store_true')
    p.add_argument('--plates',type=Path,required=True)
    p.add_argument('--shared',type=Path,help='Shared proxy sequence for the dance break')
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--stills',help='Comma-separated frames to check; output is a folder')
    a=p.parse_args()
    if a.stills:
        a.output.mkdir(parents=True,exist_ok=True)
        for f in map(int,a.stills.split(',')):
            compose(a,f).save(a.output/('%04d.png'%f))
        return
    audio=HOME/'sound'/('LaunchMix.wav' if a.long else 'HouseKeys.wav')
    assert audio.is_file(),audio
    dest=a.output.resolve();dest.parent.mkdir(exist_ok=True,parents=True)
    w=a.width;h=round(w*9/16)
    cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-r','24','-s',f'{w}x{h}','-i','pipe:0','-i',str(audio)]
    sub=HOME/'sound/Launch.srt'
    if a.long and sub.is_file():cmd+=['-i',str(sub),'-c:s','mov_text','-metadata:s:s:0','language=eng','-disposition:s:0','0']
    cmd+=['-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
          '-c:v','libx264','-preset','veryfast' if a.proxy else 'slow','-crf','15' if a.proxy else '14',
          '-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=KLIK-04 | House Keys','-threads','3',str(dest)]
    pipe=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for f in range(1728 if a.long else 576):
            if f%144==0:print('Edit',f,flush=True)
            pipe.stdin.write(compose(a,f).tobytes())
    finally:
        pipe.stdin.close()
        if pipe.wait()!=0:raise RuntimeError('Encode failed')
if __name__=='__main__':main()
