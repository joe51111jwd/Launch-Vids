"""Optional CPU proxy cleanup using Open Image Denoise after the Blender pass."""
import pyoidn
import numpy as np
from PIL import Image
import argparse,time,os
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('source',type=Path)
p.add_argument('dest',type=Path)
p.add_argument('--watch',type=int,default=0,help='number of plates expected')
p.add_argument('--quality',default='fast')
a=p.parse_args()
a.dest.mkdir(parents=True,exist_ok=True)
start=time.monotonic()
count=0
while True:
    files=sorted(a.source.glob('[0-9][0-9][0-9][0-9].png'))
    for file in files:
        target=a.dest/file.name
        if target.exists() and target.stat().st_mtime>=file.stat().st_mtime:continue
        im=Image.open(file)
        pix=np.array(im.convert('RGB'),np.float32)/255
        smooth=pyoidn.denoise(pix,hdr=False,quality=a.quality)
        rgb=np.clip(.915*smooth+.085*pix,0,1)
        out=Image.fromarray(np.uint8(255*rgb+.5))
        out.putalpha(im.getchannel('A'))
        part=target.with_suffix('.part.png')
        out.save(part,compress_level=1);os.replace(part,target)
        count+=1
        if count%25==1: print(file.name, count, round(time.monotonic()-start,3),flush=True)
    if len(files)>=a.watch:break
    time.sleep(1.2)
