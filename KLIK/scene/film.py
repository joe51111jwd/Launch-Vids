"""Build animation, bake the editable production scene, or render selected plates.
Usage: blender -b --factory-startup --python-exit-code 1 -P scene/film.py -- --help
Plate numbers and hit map are zero-based. Blender frame = plate + 1.
"""
import sys, math, json, argparse, csv, os
from pathlib import Path
from math import sin, cos, pi, exp, radians
import bpy
HERE=Path(__file__).resolve().parent
HOME=HERE.parent
sys.path.insert(0,str(HERE))
from studio import start, point
P=argparse.ArgumentParser()
P.add_argument('--out',default=str(HOME/'plates'))
P.add_argument('--width',type=int,default=640)
P.add_argument('--samples',type=int,default=5)
P.add_argument('--select',default=None,help='Zero-based comma-separated numbers or Python ranges. Plate 528 starts the graphic end card.')
P.add_argument('--gpu',choices=['OPTIX','CUDA','HIP','METAL','ONEAPI'])
P.add_argument('--long',action='store_true',help='72 s narrated cut. Default is the 24 s teaser.')
P.add_argument('--bake',action='store_true')
P.add_argument('--finish',action='store_true',help='Enable full quality DOF, shutter, sampling, PNG output')
P.add_argument('--denoise',action='store_true',help='Requires Blender build with OIDN')
opt=P.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
s,cam,lights=start()
import device,keys
from mathutils import Vector
root,parts,pads,leds,positions=device.build()
accessories=device.empty('05 | scale reveal',root)
ring,silver,brass=keys.build_keys(accessories)
hits=json.loads((HOME/('sound/extended_hits.json' if opt.long else 'sound/hits.json')).read_text())
if opt.long:
    import longform
    extra=longform.props(root,pads)
s.frame_end=1728 if opt.long else 576
plate_count=1728 if opt.long else 528
energy=[l.data.energy for l in lights]
amb=s.world.node_tree.nodes['Background'].inputs[1]
s.unit_settings.system='METRIC'; s.unit_settings.scale_length=.01
s.render.resolution_x=opt.width;s.render.resolution_y=round(opt.width*9/16)
s.cycles.samples=opt.samples
s.cycles.use_denoising=opt.denoise
s.render.use_file_extension=True
s.cycles.seed=4
s.render.filepath='//plates/'
s.render.image_settings.color_depth='8'
if opt.finish or opt.bake:
    s.cycles.max_bounces=7;s.cycles.diffuse_bounces=3;s.cycles.glossy_bounces=4
    s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.019
    s.cycles.adaptive_min_samples=min(12,opt.samples)
    s.render.motion_blur_shutter=.32
    s.render.image_settings.color_depth='16'
    cam.data.dof.use_dof=True
if opt.gpu:
    addon=bpy.context.preferences.addons['cycles'].preferences
    addon.compute_device_type=opt.gpu; addon.refresh_devices()
    for d in addon.devices: d.use=d.type==opt.gpu
    enabled=[d.name for d in addon.devices if d.use]
    if not enabled:raise RuntimeError('Requested Cycles device missing: '+opt.gpu)
    print('Rendering on',enabled);s.cycles.device='GPU'
def sat(x):return max(0,min(1,x))
def ease(x):
    x=sat(x);return x*x*(3-2*x)
def out(x):return 1-(1-sat(x))**3
def mix(x,y,u):return x+(y-x)*u
def at(i):
    p=0; glow=0
    for t,j,v in hits:
        if i!=j:continue
        d=f-int(t*24+.5)
        if -2<=d<12:
            p=max(p,v*([1,.77,.34,.04,0,0][min(5,d)] if d>=0 else .44 if d==-1 else 0))
            if d>=0:glow=max(glow,v*max(0,1-d/7)**2)
    return p,glow
# Each row is a first frame, name, initial and final camera tuple. Coordinates are in cm.
# (target X, Y, Z, frame width at target, XYZ Euler angles in degrees, focal length in mm).
shots=[
(0,'CONTACT',(-1.62,.16,1.23,2.67,82,-20,21,91),(-1.21,.31,1.15,3.74,53,-26,11,77)),
(24,'KICK',(-1.24,.315,1.1,4.35,22,17,-36,68),(-1.24,.315,1.2,3.40,0,0,0,87)),
(42,'CLAP',(1.46,.42,1.15,3.88,47,43,-24,57),(1.11,.2,1.15,4.9,25,-10,13,67)),
(72,'HAT',(-1.55,-1.97,1.14,4.27,50,-42,27,77),(-.92,-1.69,1.2,3.62,18,-15,-4,76)),
(93,'BASS',(1.33,-1.76,1.14,3.3,22,11,-6,58),(1.05,-2,1.1,5.19,59,-20,13,71)),
(120,'SPEAKER',(1.8,2.24,.71,2.46,59,37,-25,83),(1.05,2.21,.72,4.35,31,2,-10,76)),
(144,'INSIDE',(0,0,.26,12.6,12,-59,-27,60),(0,0,.26,16.95,3,-60,4,74)),
(192,'DROP',(0,0,.22,15.65,33,-37,24,65),(0,0,.22,14.9,20,23,-13,74)),
(240,'LIVE',(0,0,.42,14.1,0,0,0,85),(0,0,.42,14.1,0,0,0,85)),
(288,'WALL',(0,0,.3,14.85,24,-22,12,92),(0,0,.3,14.85,24,22,-12,92)),
(336,'ROLL I',(-1.25,.34,1.19,4.2,48,31,-14,82),(-1.25,.34,1.19,3.3,32,10,-5,80)),
(348,'ROLL II',(1.25,.34,1.19,3.96,30,-30,18,67),(1.25,.34,1.19,3.15,14,-10,0,80)),
(354,'ROLL III',(-1.25,-1.85,1.2,3.52,29,25,-10,79),(-1.25,-1.85,1.2,2.68,9,0,0,85)),
(360,'ROLL IV',(1.25,-1.83,1.22,3.4,24,9,19,82),(1.25,-1.76,1.245,1.82,3,0,0,90)),
(366,'ROLL V',(-1.25,.4,1.23,2.75,7,-12,-13,88),(-1.25,.46,1.24,1.10,0,0,0,100)),
(372,'REST',(3.19,2.15,0,2.4,31,-11,-27,78),(3.31,2.15,0,2.98,42,14,-8,78)),
(384,'THE JINGLE',(3.62,.20,.12,12.25,12,2,6,61),(3.68,.0,.1,16.75,4,-5,-3,75)),
(420,'NICKEL',(6.43,1.93,.0,5.9,49,-12,10,80),(7.77,1.56,0,7.12,34,18,-10,78)),
(438,'BRASS',(6.33,-1.68,.0,5.41,34,-25,-12,72),(4.94,.43,.13,4.63,49,8,-23,71)),
(456,'PACK',(3.48,.06,.16,18.91,26,-11,-7,67),(3.58,.02,.16,16.96,15,4,3,80)),
(528,'HOUSE KEYS',(3.58,0,.16,17.6,13,4,1,80),(3.58,0,.16,17.6,13,4,1,80))]
if opt.long:shots=longform.shotlist(shots)
cuts=[i[0] for i in shots]+[s.frame_end]
for cut,name,*_ in shots:s.timeline_markers.new(name,frame=cut+1)
def pose(frame,write=False):
    global f
    f=frame
    idx=max(i for i,x in enumerate(cuts[:-1]) if x<=f)
    a,name,A,B=shots[idx]
    u=(f-a)/(cuts[idx+1]-a)
    if name=='THE JINGLE':u=out(u*3)*.87+u*.13
    if name=='PACK':u=ease(u)*.68+u*.32
    if name=='DROP':u=mix(out(u),ease(u),.6)
    if name=='INSIDE':u=.5*ease(u*3)+u*.5
    if name=='PULL':u=out(u)
    if name in ['FINE','WAKE','PAPRIKA','BUTTER','POOLSIDE','LOOP']:u=ease(u)
    x,y,z,w,rx,ry,rz,mm=[mix(k,l,u) for k,l in zip(A,B)]
    punch=0
    for i,(pad,led) in enumerate(zip(pads,leds)):
        p,g=at(i)
        pad.location.z=-.234*p
        led.default_value=18*g
        if i==0:punch=g
        if write:
            pad.keyframe_insert('location',index=2,frame=f+1)
            led.keyframe_insert('default_value',frame=f+1)
    h=f if not opt.long else (f-1008 if f>=1200 else 144+(f-960)/2 if 960<=f<1056 else -100)
    for i,part in enumerate(parts):
        travel=ease((h-144-1.25*(3-i))/15)*(1-ease((h-181-1.1*i)/7))
        part.location.z=travel*[-3.75,-1.20,1.1,3.48][i]
        if write:part.keyframe_insert('location',index=2,frame=f+1)
    accessories.location=(0,0,0 if h>=384 else -110)
    # The retractable props stay on a separate branch. Hide via scale and location.
    accessories.scale=(1,1,1) if h>=384 else (0,0,0)
    t=max(0,(h-384)/24)
    silver.rotation_euler.z=radians(-16+(16*exp(-2.16*t)*sin(14.3*t+1.34)+1.8*sin(7*t)))
    brass.rotation_euler.z=radians(-64+(-18*exp(-2.35*t)*sin(12*t+.79)+1.65*sin(5.7*t)))
    if write:
        accessories.keyframe_insert('scale',frame=f+1);accessories.keyframe_insert('location',frame=f+1)
        for k in (silver,brass):k.keyframe_insert('rotation_euler',index=2,frame=f+1)
    if 144<=h<192:
        w+=1.48*sin(u*pi)
        rx+=10*sin(u*pi)
    if 192<=h<240:
        w+=1.07*sin(pi*u);ry+=5*sin(2*pi*u)
    if 0<=h<144 or 336<=h<372 or name in ("KICK","CLAP","HAT","BASS"):w*=1-.055*punch
    if 192<=h<240:w*=1-.019*punch
    if 96<=h<120:w*=1-.04*at(3)[1]
    if opt.long:
        longform.animate(f,write,extra,parts,pads,leds,accessories)
        if name=='PULL':
            rz-=28*sin(pi*u)
        if name=='DING':
            w*=1-.04*exp(-((f-733)/2)**2)
    point(cam,(x,y,z),w,rx,ry,rz,mm)
    illum=1
    if 0<=h<12:illum=.054+.15*ease(f/11)
    elif 12<=h<24:illum=.87+.19*punch
    elif 372<=h<384:illum=.046+.033*u
    for i,l in enumerate(lights):
        e=energy[i]
        if (0<=h<12 or 372<=h<384) and i in [2,3]:
            l.data.energy=e*(.47+.44*u)
        else:l.data.energy=e*illum*(.83+.051*punch)
        if write:l.data.keyframe_insert('energy',frame=f+1)
    amb.default_value=.32*illum
    if write:
        amb.keyframe_insert('default_value',frame=f+1)
        for o,field in [(cam,'location'),(cam,'rotation_euler'),(cam.data,'lens'),(cam.data.dof,'focus_distance'),(cam.data.dof,'aperture_fstop')]:
            o.keyframe_insert(field,frame=f+1)
    return name
def bake():
    for f in range(s.frame_end):pose(f,True)
    for a in bpy.data.actions:
        for c in a.fcurves:
            for k in c.keyframe_points:k.interpolation='CONSTANT' if int(k.co.x) in cuts else 'LINEAR'
    s.frame_set(201)
    # All fonts are packed, the soundtrack is attached at the edit stage.
    bpy.ops.file.pack_all()
    s.render.use_motion_blur=False
    s.render.filepath='//plates/'
if opt.bake or opt.finish:bake()
if opt.bake:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HOME/('Launch.blend' if opt.long else 'Teaser.blend')),compress=True)
else:
    outdir=Path(opt.out).resolve();outdir.mkdir(parents=True,exist_ok=True)
    frames=[]
    for token in (opt.select or ('0:'+str(plate_count))).split(','):
        if ':' in token:frames.extend(range(*map(int,token.split(':'))))
        else:frames.append(int(token))
    for f in frames:
        if not 0<=f<plate_count:raise ValueError('Plate number outside render range')
        path=outdir/('%04d.png'%f)
        if path.exists() and path.stat().st_size>100: continue
        s.frame_set(f+1)
        if opt.finish:s.render.use_motion_blur=f not in cuts and (f+1) not in cuts
        else:pose(f)
        s.render.filepath=str(path.with_suffix('.part.png'))
        bpy.ops.render.render(write_still=True)
        os.replace(s.render.filepath,path)
