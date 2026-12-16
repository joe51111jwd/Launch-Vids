"""Run the final Cycles pass from the current saved Blender file. See README.md."""
import subprocess,sys,os,argparse,shutil
from pathlib import Path
root=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument('--teaser',action='store_true')
p.add_argument('--device',default='OPTIX',choices=['OPTIX','CUDA','METAL','HIP','ONEAPI','CPU'])
p.add_argument('--samples',type=int,default=96)
p.add_argument('--width',type=int,choices=[480,640,960,1280,1920,2560,3840],default=1920)
p.add_argument('--raw',action='store_true',help='Disable Blender denoiser for builds without OIDN')
p.add_argument('--test',action='store_true',help='Produce only nine representative frames and estimate runtime')
p.add_argument('--manifest',action='store_true',help='Only update the camera sheet')
p.add_argument('--version',default='v01',help='Use a new version after changes to the 3D scene')
p.add_argument('--edit-only',action='store_true',help='Recompose completed plates')
p.add_argument('--blender',default='blender')
a=p.parse_args()
name='Teaser' if a.teaser else 'Launch'
base=root/'output'/name/a.version/('%dw-%ds-%s'%(a.width,a.samples,'raw' if a.raw else 'denoised'))
if a.manifest:base=root/'plan'
plates=base if a.manifest else base/'plates'
checks='12,48,94,164,252,298,393,430,500' if a.teaser else '30,150,490,738,988,1124,1312,1412,1650'
if not a.edit_only:
    cmd=[a.blender,'-b','--factory-startup',str(root/(name+'.blend')),'--python-exit-code','1','-P',str(root/'scene/render.py'),'--',
         '--gpu',a.device,'--dir',str(plates),'--width',str(a.width),'--samples',str(a.samples)]
    if a.raw:cmd+=['--raw']
    if a.test:cmd+=['--select',checks]
    if a.manifest:cmd+=['--manifest']
    subprocess.run(cmd,check=True)
if a.manifest:sys.exit()
dst=base/'test' if a.test else base/(name+'.mp4')
edit=[sys.executable,str(root/'edit/cut.py'),'--plates',str(plates),'--width',str(a.width),'--output',str(dst)]
if not a.teaser:edit+=['--long']
if a.test:edit+=['--stills',checks]
subprocess.run(edit,check=True)
print('Created',dst)
