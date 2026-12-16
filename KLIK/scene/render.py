"""Called by produce.py inside Blender, after loading the artist-editable .blend."""
import bpy,sys,os,time,csv,argparse,pathlib
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--dir',type=Path,required=True)
p.add_argument('--gpu',required=True)
p.add_argument('--samples',type=int,required=True)
p.add_argument('--width',type=int,required=True)
p.add_argument('--select')
p.add_argument('--raw',action='store_true')
p.add_argument('--manifest',action='store_true')
o=p.parse_args(sys.argv[sys.argv.index('--')+1:])
s=bpy.context.scene
assert s.camera and s.render.fps==24 and s.frame_start==1 and s.frame_end in (576,1728)
ends=1728 if s.frame_end==1728 else 528
cuts=sorted((m.frame-1,m.name) for m in s.timeline_markers)
boundaries=[i for i,n in cuts]+[s.frame_end]
o.dir.mkdir(exist_ok=True,parents=True)
if o.manifest:
    def tc(f):return '%02d:%02d:%02d'%(f//1440,f//24%60,f%24)
    with (o.dir/('Launch.csv' if ends==1728 else 'Teaser.csv')).open('w',newline='') as handle:
        out=csv.writer(handle)
        out.writerow(['Shot','Start MM:SS:FF','Out exclusive MM:SS:FF','Length frames','Blender first','Blender last','Lens in mm','Lens out mm','Camera in cm XYZ','Camera out cm XYZ','Technique'])
        for j,(start,name) in enumerate(cuts):
            end=boundaries[j+1]
            def info(frame):
                s.frame_set(frame+1)
                return round(s.camera.data.lens,2),' '.join('%0.3f'%x for x in s.camera.location)
            m1,v1=info(start);m2,v2=info(end-1)
            art=start>=ends
            out.writerow([name,tc(start),tc(end),end-start,start+1,end,
                         '' if art else m1,'' if art else m2,'' if art else v1,'' if art else v2,
                         'Title in cut.py' if art else 'Cycles + cut.py'])
    print('Verified frame count, markers and lens data',len(cuts))
else:
    if o.gpu!='CPU':
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type=o.gpu;prefs.refresh_devices()
        for dev in prefs.devices:dev.use=dev.type==o.gpu
        enabled=[d.name for d in prefs.devices if d.use and d.type==o.gpu]
        if not enabled:raise RuntimeError('No visible Cycles '+o.gpu+' device. Check the host GPU driver and Blender build.')
        print('Enabled Cycles devices',enabled,flush=True)
        s.cycles.device='GPU'
    else:s.cycles.device='CPU'
    s.cycles.use_denoising=not o.raw
    if not o.raw:s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.samples=o.samples;s.cycles.adaptive_min_samples=min(o.samples,12)
    s.render.resolution_x=o.width;s.render.resolution_y=o.width*9//16
    s.render.resolution_percentage=100
    s.render.film_transparent=True;s.render.use_persistent_data=True
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='16'
    s.render.image_settings.compression=20
    starttime=time.time();count=0
    frames=range(ends) if not o.select else list(map(int,o.select.split(',')))
    for frame in frames:
        assert 0<=frame<ends
        path=o.dir/('%04d.png'%frame)
        if path.is_file() and path.stat().st_size>100:continue
        s.frame_set(frame+1)
        s.render.use_motion_blur=frame not in boundaries and frame+1 not in boundaries
        s.render.filepath=str(path.with_suffix('.part.png'))
        bpy.ops.render.render(write_still=True)
        os.replace(s.render.filepath,path)
        count+=1
    elapsed=time.time()-starttime
    if count:print('Seconds per new plate %.3f, %.1f min for %d plates at that rate'%(elapsed/count,elapsed/count*ends/60,ends))
