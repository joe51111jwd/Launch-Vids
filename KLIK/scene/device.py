"""KLIK-04 | industrial design. Front is +Z, dimensions in cm."""
import bpy, math, os
from math import sin,cos,pi
from pathlib import Path
here=Path(__file__).resolve().parent
C=bpy.context.collection
def empty(name,parent=None,xyz=(0,0,0)):
    a=bpy.data.objects.new(name,None)
    C.objects.link(a); a.parent=parent; a.location=xyz
    a.empty_display_type='PLAIN_AXES'; a.empty_display_size=.12
    return a

def mat(name,h,rough=.32,metal=0,texture=0):
    def col(j):
        return tuple((int(j[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
    a=bpy.data.materials.new(name); a.use_nodes=True
    n=a.node_tree.nodes; l=a.node_tree.links
    bs=n.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=a.diffuse_color=col(h)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if texture:
        noise=n.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=69; noise.inputs['Detail'].default_value=2
        co=n.new('ShaderNodeTexCoord'); l.new(co.outputs['Object'],noise.inputs['Vector'])
        b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=texture
        b.inputs['Distance'].default_value=.004
        l.new(noise.outputs['Fac'],b.inputs['Height']); l.new(b.outputs['Normal'],bs.inputs['Normal'])
    return a

def obj(name,me,material,parent,xyz):
    a=bpy.data.objects.new(name,me); C.objects.link(a)
    a.parent=parent; a.location=xyz
    if material:me.materials.append(material)
    return a
def mesh(name,V,F,material,parent,xyz,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.update()
    a=obj(name,me,material,parent,xyz)
    if smooth:
        for p in me.polygons:p.use_smooth=True
    return a
def slab(name,p,xyz,whd,r,bev,m,n=9,steps=4):
    w,h,d=whd; r=min(r,w/2-.00001,h/2-.00001); b=min(bev,r-.00001,d/2-.00001)
    V=[]; F=[]; N=(n+1)*4
    levels=[(-d/2,0),(d/2,0)]
    if b>0:
        levels=[]
        for s in [-1,1]:
            for j in range(steps+1):
                t=pi/2*((j/steps) if s>0 else 1-j/steps)
                levels.append((s*(d/2-b+b*sin(t)),b*(1-cos(t))))
    for i,(z,dr) in enumerate(levels):
        for k,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(n+1):
                t=(k+j/n)*pi/2
                V.append((sx*(w/2-r)+(r-dr)*cos(t),sy*(h/2-r)+(r-dr)*sin(t),z))
        if i:
            for j in range(N):
                u=(i-1)*N+j; v=(i-1)*N+(j+1)%N; F.append((u,v,v+N,u+N))
    F.extend([tuple(reversed(range(N))),tuple(range(len(V)-N,len(V)))])
    a=mesh(name,V,F,m,p,xyz,True)
    for f in a.data.polygons[-2:]:f.use_smooth=False
    return a
def disc(name,p,xyz,r,d,b,m,n=10):
    return slab(name,p,xyz,(2*r,2*r,d),r,b,m,n)
def annulus(name,p,xyz,r1,r2,d,m):
    V=[];F=[]; N=64
    for j in range(N):
        t=2*pi*j/N
        for r,z in [(r1,-d/2),(r2,-d/2),(r2,d/2),(r1,d/2)]:
            V.append((r*cos(t),r*sin(t),z))
        for i in range(4):
            u=j*4; v=(j+1)%N*4; h=(i+1)%4
            F.append((u+i,v+i,v+h,u+h))
    a=mesh(name,V,F,m,p,xyz)
    for i,f in enumerate(a.data.polygons): f.use_smooth=i%2==1
    b=a.modifiers.new('Edge polish','BEVEL'); b.width=min(.021,(r2-r1)*.28); b.segments=3
    return a
fonts={}
def label(p,xyz,s,size,m,bold=True):
    if bold not in fonts:
        fn='DejaVuSansMono'+('-Bold' if bold else '')+'.ttf'
        fonts[bold]=bpy.data.fonts.load(str(here.parent/'assets'/fn))
    cv=bpy.data.curves.new(s,'FONT'); cv.body=s; cv.align_x='CENTER'; cv.align_y='CENTER'
    cv.size=size; cv.font=fonts[bold]; cv.resolution_u=5;cv.space_character=1.1
    return obj(s,cv,m,p,xyz)
def flat(p,xyz,path,m):
    return mesh('Logotype',[(x,y,0) for x,y in path],[tuple(range(len(path)))],m,p,xyz)
def wordmark(p,xyz,h,m):
    k=[(0,0),(.32,0),(.32,.36),(.38,.36),(.61,0),(.99,0),(.64,.51),(.99,1),(.61,1),(.36,.65),(.32,.65),(.32,1),(0,1)]
    l=[(0,0),(.74,0),(.74,.27),(.32,.27),(.32,1),(0,1)]
    i=[(0,0),(.32,0),(.32,1),(0,1)]
    for a,path in [(0,k),(1,l),(1.81,i),(2.215,k)]:
        flat(p,xyz,[((x+a+.17*y)*h,y*h) for x,y in path],m)
def build():
    root=empty('KLIK-04 | origin')
    back=empty('01 | back',root);pcb=empty('02 | board',root); top=empty('03 | cover',root)
    keys=empty('04 | pad assembly',root)
    orange=mat('Poppy | stippled ABS','FF4909',.3,0,.17)
    scarlet=mat('Persimmon | lower shell','D02A04',.32,0,.1)
    rubber=mat('Graphite | TPU','24242A',.39,0,.22)
    ink=mat('Ink | black','13131A',.36)
    bone=mat('Oat | PBT','F7EFDC',.35,0,.16)
    white=mat('Ink | white','FFF7E1',.37)
    dark=mat('Deep recess','090809',.52)
    grey=mat('Gunmetal','4F5055',.24,.9)
    metal=mat('Satin steel','C5CCD1',.26,.93)
    gold=mat('Solder mask | gold','F8B94E',.24,.85)
    board=mat('Solder mask | petrol','094238',.42,.35)
    amber=mat('Signal | yellow','FFAB06',.34,0,.17)
    slab('Lower housing',back,(0,0,-.415),(5.8,6.6,.77),.87,.285,scarlet,15,8)
    slab('Parting line',back,(0,0,-.031),(5.72,6.52,.077),.85,.03,ink,12)
    slab('Cavity',back,(0,0,.005),(5.49,6.29,.044),.78,.016,dark)
    slab('Molded face',top,(0,0,.344),(5.8,6.6,.685),.87,.19,orange,15,8)
    slab('Shadow reveal',top,(0,-.756,.68),(5.22,4.58,.103),.56,.04,ink)
    slab('Keybed',top,(0,-.756,.726),(5.14,4.50,.068),.525,.025,rubber)
    slab('Lug',top,(2.93,2.15,.0),(.51,.30,.32),.11,.063,metal)
    ring=annulus('Steel eye',top,(3.20,2.15,0),.196,.332,.3,metal); ring.rotation_euler.x=pi/2
    # Side encoder with real ribs
    wheel=empty('Volume | roller',top,(-2.87,1.97,.135))
    wheel.rotation_euler.y=pi/2
    slab('Volume seat',wheel,(0,0,0),(.72,1.58,.129),.24,.057,dark)
    slab('Wheel recess',wheel,(0,0,-.071),(.61,1.38,.1),.20,.03,grey)
    a=disc('Encoder',wheel,(0,0,-.026),.24,1.13,.04,ink);a.rotation_euler.x=pi/2
    for i in range(18):
        a=disc('Knurl',wheel,(0,(i-8.5)*.06,-.026),.261,.031,.01,metal,6);a.rotation_euler.x=pi/2
    # Speaker, silk screen and hardware
    wordmark(top,(-2.29,1.99,.69),.704,ink)
    label(top,(-1.09,1.737,.69),'MICRO DRUM MACHINE',.207,ink)
    label(top,(.43,2.52,.69),'04',.39,ink)
    for i,h in enumerate([.47,.80,1.07,1.22,1.22,1.07,.80,.47]):
        x=.925+.174*i
        slab('Speaker • bevel',top,(x,2.16,.686),(.125,h,.028),.065,.012,scarlet,7)
        slab('Speaker • vent',top,(x,2.16,.7),(.095,h-.035,.012),.047,.005,dark,7)
    for x in (-2.52,2.52):
        for y in (-2.868,2.888):
            disc('Inset',top,(x,y,.674),.114,.031,.013,scarlet)
            disc('M1.6',top,(x,y,.695),.075,.027,.012,metal)
            a=slab('Slot',top,(x,y,.709),(.109,.022,.004),.009,0,grey,4); a.rotation_euler.z=x*y*.37
    for j in range(3):
        disc('Mic port',top,(.43+(j-1)*.103,1.817,.688),.034,.01,0,ink,6)
    # PCB and switch gear
    slab('Logic board',pcb,(0,0,.071),(5.48,6.26,.086),.73,.023,board)
    for x in (-2.24,2.24):
        for y in (-2.73,2.73): annulus('Mount',pcb,(x,y,.122),.076,.145,.035,gold)
    for i in range(12):
        for s in (-1,1):
            slab('Trace',pcb,(s*(.43+i*.151),.78,.116),(.023,2.8+.036*i,.008),.008,0,gold,2)
    for x,y in [(-1.48,2),(-.12,2),(1.48,2)]:
        slab('Processor',pcb,(x,y,.19),(.77,.83,.151),.052,.024,rubber,4)
        for v in [-1,1]:
            for j in range(8):
                slab('Pin',pcb,(x+v*.424,y+(j-3.5)*.095,.145),(.143,.05,.055),.008,.005,metal,1,1)
        wordmark(pcb,(x-.247,y-.066,.269),.146,white)
    pads=[]; leds=[]; positions=[]
    for i,title in enumerate(['KICK','CLAP','HAT','BASS']):
        x=(-1 if i%2==0 else 1)*1.258; y=.337-(i//2)*2.183
        positions.append((x,y))
        disc('Contact',pcb,(x,y,.132),.625,.044,.019,gold)
        slab('Socket',pcb,(x,y,.226),(1.02,1.02,.195),.14,.044,rubber)
        for w,h in [(.47,.149),(.149,.47)]: slab('Switch',pcb,(x,y,.406),(w,h,.22),.041,.022,amber)
        slab('Gasket',top,(x,y,.758),(2.43,2.1,.074),.44,.027,dark)
        pad=empty('Pad %d | %s'%(i+1,title),keys,(x,y,0)); pads.append(pad)
        cap=[bone,rubber,rubber,amber][i]; graphic=[ink,white,white,ink][i]
        slab('Plunger',pad,(0,0,.881),(2.18,1.88,.378),.34,.11,grey)
        slab(title,pad,(0,0,1.055),(2.322,1.992,.396),.388,.155,cap,14,8)
        # Four unique glyphs, screenprinted above the legends
        z=1.255
        if i==0:
            disc('Impact',pad,(0,.126,z),.402,.005,0,graphic,19)
        if i==1:
            for j in range(2):
                a=slab('Clap',pad,((j-.5)*.442,.13,z),(.31,.827,.006),.04,0,graphic,6);a.rotation_euler.z=-.33
        if i==2:
            for j in range(3):
                a=slab('Hat',pad,((j-1)*.324,.131,z),(.209,[.53,.857,.53][j],.006),.105,0,graphic)
        if i==3:
            path=[]
            for j in range(61):
                q=(j/60-.5)
                path.append((1.15*q,.256*sin(2*pi*q)))
            flat(pad,(0,.121,z+.002),[(x0,y0-.118) for x0,y0 in path]+[(x0,y0+.118) for x0,y0 in path[::-1]],graphic)
        label(pad,(0,-.55,z+.004),title,.279,graphic)
        led=mat('Pulse | '+title,'342E25',.24,.12)
        e=led.node_tree.nodes.get('Principled BSDF')
        e.inputs['Emission Color'].default_value=(.82,1,.094,1)
        leds.append(e.inputs['Emission Strength'])
        slab('LED mount',pad,(.76,.627,z),(.294,.118,.012),.06,.004,ink)
        slab('Light pipe',pad,(.76,.627,z+.008),(.24,.073,.012),.04,.005,led)
    return root,(back,pcb,top,keys),pads,leds,positions
