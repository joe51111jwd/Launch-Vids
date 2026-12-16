"""Dialogue cut. Camera tuples have the same meaning as in film.py."""
import bpy,device
from math import radians,cos,sin,pi
def shotlist(short):
    st=[(0,'WAKE',(-1.259,.462,1.26,.905,0,0,-5,95),(-1.258,.462,1.26,1.85,1,-1,0,91)),
        (48,'PULL',(-1.258,.462,1.26,1.85,1,-1,0,91),(0,0,.33,16.3,20,-34,12,67)),
        (96,'MEET',(0,0,.33,16.3,20,-34,12,67),(.03,0,.37,15.7,9,14,-4,76)),
        (192,'KICK',(-1.23,.36,1.18,4.35,48,-26,14,69),(-1.25,.36,1.21,3.78,9,0,0,85)),
        (228,'CLAP',(1.15,.38,1.13,4.06,36,26,-18,76),(1.18,.24,1.13,3.8,13,2,-6,76)),
        (264,'HAT',(-1.3,-1.77,1.15,4.17,43,-43,15,71),(-1.21,-1.75,1.15,3.88,15,3,0,70)),
        (300,'BASS',(1.26,-1.8,1.18,3.56,24,14,-9,60),(1.1,-1.66,1.15,4.77,54,-20,20,75)),
        (336,'LOOP',(0,-.63,.57,10.18,12,-11,-3,89),(0,.0,.33,16.6,0,0,0,89)),
        (408,'MUTE',(0,0,.33,16.6,0,0,0,89),(0,0,.37,15.18,14,14,-10,67)),
        (480,'HOME',(-1.258,.463,1.26,1.99,6,0,-8,79),(-1.258,.463,1.26,1.63,0,0,0,93)),
        (522,'FINE',(-1.258,.463,1.26,1.63,0,0,0,93),(-1.258,.38,1.21,4.32,27,-17,-23,67)),
        (576,'RECORD',(1.28,.315,1.21,3.38,51,24,-19,72),(1.28,.315,1.21,4.97,32,-22,16,69)),
        (624,'MIC',(.41,1.845,.69,1.53,19,-18,14,92),(.72,1.96,.69,3.21,31,12,-12,77)),
        (672,'WHAT',(0,0,.4,15.6,14,-29,7,77),(0,0,.31,16.8,8,10,-5,78)),
        (720,'DING',(0,0,.71,6.25,16,-25,-14,70),(0,0,.56,9.82,7,-4,-3,82)),
        (768,'THAT',(-1.258,.463,1.26,2.19,0,0,0,90),(-1.258,.463,1.26,1.75,0,0,0,90)),
        (804,'DOORBELL',(0,0,.24,16.1,19,18,-12,78),(0,0,.24,16.67,3,14,-3,77)),
        (864,'CHORD',(-1.258,.463,1.22,2.03,0,0,0,90),(-1.258,.463,1.24,1.74,2,-2,5,90)),
        (912,'CHOP',(0,-.51,.41,11.56,31,-11,-16,64),(0,0,.31,15.94,15,-36,9,63)),
        (960,'INSIDE',(0,0,.31,14.53,5,-54,-20,61),(0,0,.31,16.78,4,-62,3,74)),
        (1056,'PAPRIKA',(0,.02,.32,16.57,13,-69,7,73),(0,.02,.32,16.57,9,40,0,78)),
        (1104,'POOLSIDE',(0,.02,.32,16.57,9,40,0,78),(0,.02,.32,16.57,9,-42,-3,73)),
        (1152,'BUTTER',(0,.02,.32,16.57,9,-42,-3,73),(0,.02,.32,16.57,15,23,10,74))]
    st.extend((a+1008,n,A,B) for a,n,A,B in short if 192<=a<420)
    st.extend([(1428,'KEYS',(3.68,.0,.1,16.75,4,-5,-3,75),(3.74,0,.1,17.4,7,-8,-4,69)),
               (1440,'NICKEL',(6.43,1.93,.0,5.9,49,-12,10,80),(7.77,1.56,0,7.12,34,18,-10,78)),
               (1464,'BRASS',(6.33,-1.68,.0,5.41,34,-25,-12,72),(4.94,.43,.13,4.63,49,8,-23,71)),
               (1488,'PACK',(3.48,.06,.16,18.75,26,-11,-7,67),(3.58,.02,.16,17.25,7,4,3,80)),
               (1584,'SIGNATURE',(0,0,.32,16.78,7,-23,2,97),(0,0,.32,16.15,0,0,0,107)),
               (1680,'LOCK',(-1.258,.463,1.26,2.23,7,0,-7,85),(-1.258,.463,1.26,2.05,2,-2,-1,90))])
    return st
def props(root,pads):
    # An original dot display under the kick key. Slab coordinates measured in cm.
    face=device.empty('DOT | display',pads[0],(0,.126,1.264))
    led=device.mat('Phosphor','FF7A14',.31)
    bs=led.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Emission Color'].default_value=(1,.3,.015,1)
    bs.inputs['Emission Strength'].default_value=2.1
    eyes=[]
    for i in [-1,1]:
        eyes.append(device.slab('Eye',face,(i*.139,.057,0),(.067,.147,.004),.031,0,led,10))
    mouth=device.slab('Voice',face,(0,-.105,0),(.111,.04,.004),.014,0,led,7)
    bell=device.empty('Ding dong',root)
    porcelain=device.mat('Milk glass','F9F0D7',.26)
    metal=device.mat('Bell | satin','FCCC77',.245,.88)
    blue=device.mat('Enamel | navy','202136',.265)
    device.slab('Bakelite',bell,(0,0,.08),(3.22,4.56,.52),.83,.209,blue,13,6)
    device.slab('Brushed plate',bell,(0,0,.335),(2.82,4.17,.16),.66,.066,metal,13)
    device.disc('Recess',bell,(0,0,.432),1.165,.17,.06,blue,20)
    device.annulus('Brass bezel',bell,(0,0,.514),.89,1.06,.194,metal)
    switch=device.disc('Push',bell,(0,0,.70),.86,.52,.23,porcelain,20)
    device.label(bell,(0,1.526,.426),'P U S H',.325,blue)
    for x in [-.83,.83]:
        device.disc('Screw',bell,(x,-1.53,.425),.127,.055,.024,blue)
        z=device.slab('Slot',bell,(x,-1.53,.453),(.17,.035,.006),.016,0,metal)
        z.rotation_euler.z=x*.45
    basecols=[]
    for name in ['Poppy | stippled ABS','Persimmon | lower shell','Signal | yellow']:
        socket=bpy.data.materials[name].node_tree.nodes.get('Principled BSDF').inputs['Base Color']
        basecols.append((socket,tuple(socket.default_value)))
    return face,eyes,mouth,bell,switch,basecols
def animate(f,write,extra,parts,pads,leds,accessories):
    face,eyes,mouth,bell,switch,cols=extra
    def k(o,key):
        if write:o.keyframe_insert(key,frame=f+1)
    def visible(a,ok):
        a.scale=(1,1,1) if ok else (0,0,0)
        k(a,'scale')
    def intensity(o,y):
        o.default_value=y;k(o,'default_value')
    # A cutaway to the door button. Frame zero is the first music transient.
    inbell=720<=f<768
    for part in parts:visible(part,not inbell)
    visible(bell,inbell)
    switch.location.z=.70-.295*max(0,1-max(0,f-724)/6);k(switch,'location')
    if 576<=f<768:
        if f<624:
            pads[1].location.z=-.216;k(pads[1],'location')
        intensity(leds[1],9.5)
    intervals=[(0,84),(456,563),(674,720),(768,904),(1584,1728)]
    visible(face,any(a<=f<b for a,b in intervals))
    for i,eye in enumerate(eyes):
        blink=min(abs(f-a) for a in (0,19,42,476,514,543,691,784,855,894,1646,1712))
        eye.scale.y=(.17 if blink<2 or f<6 else .58 if blink<3 else 1)
        eye.location.x=(-1 if not i else 1)*.139+(.036 if 775<=f<791 or 455<=f<476 else 0)
        k(eye,'scale');k(eye,'location')
    talk=any(a<=f<b for a,b in [(24,41),(484,510),(768,777),(868,897),(1685,1714)])
    mouth.scale=(1.05+.29*sin(f*.92),1.05+1.6*(1+sin(f*1.04)),1) if talk else (1,.7,1)
    k(mouth,'scale')
    var=['34C9FF','1245C7','AFFF45'] if 1104<=f<1152 else ['FFCE44','FB851C','F25237'] if 1152<=f<1200 else []
    for i,(socket,orig) in enumerate(cols):
        val=tuple((int(var[i][j:j+2],16)/255)**2.2 for j in [0,2,4])+(1,) if var else orig
        intensity(socket,val)
