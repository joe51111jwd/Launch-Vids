import bpy,sys,os,math
from math import sin,cos,pi
from mathutils import Vector,Euler
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
def start():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES';s.cycles.samples=6
    s.cycles.max_bounces=4; s.cycles.diffuse_bounces=1
    s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=False
    s.render.resolution_x=768;s.render.resolution_y=432;s.render.resolution_percentage=100
    s.render.film_transparent=True;s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA';s.render.image_settings.compression=12
    s.render.use_persistent_data=True
    s.render.fps=24;s.frame_start=1;s.frame_end=576
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.world=bpy.data.worlds.new('Cyclorama')
    s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.33,.355,.42,1)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.38
    def light(n,v,w,h,pow,c):
        l=bpy.data.lights.new(n,'AREA'); l.shape='RECTANGLE'; l.size=w;l.size_y=h
        a=bpy.data.objects.new(n,l);s.collection.objects.link(a)
        a.location=v;a.rotation_euler=(-Vector(v)).to_track_quat('-Z','Y').to_euler()
        l.energy=pow;l.color=c
        return a
    lights=[light('01 | softbox',(-5,7,9),7,6,1670,(1,.903,.801)),
      light('02 | strip',(8,1,5),1.45,10,1040,(.85,.9,1)),
      light('03 | red edge',(-8,-4,-1),2,7,1330,(1,.33,.105)),
      light('04 | back edge',(2,7,-7),9,3,2450,(.95,.963,1)),
      light('05 | eyelight',(0,-6,7),8,.8,280,(.98,.96,.9))]
    cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Prime'))
    s.collection.objects.link(cam);s.camera=cam
    return s,cam,lights
def point(cam,aim,width,rx=0,ry=0,rz=0,lens=70):
    cam.data.lens=lens
    d=width*lens/36
    rot=Euler(tuple(math.radians(i) for i in (rx,ry,rz)),'XYZ')
    cam.rotation_euler=rot;cam.location=Vector(aim)+rot.to_matrix()@Vector((0,0,d))
    cam.data.dof.focus_distance=d
    cam.data.dof.aperture_fstop=max(.18,2.8/width)
