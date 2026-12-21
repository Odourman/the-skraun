from pathlib import Path
import sys,json,numpy as np
from front import start
m=start(Path(sys.argv[1]),Path(sys.argv[2]),Path('.'))
for _ in range(10):m.tick()
m.tick(1)
for _ in range(3):m.tick()
for _ in range(4):m.set(0xbe,0xc0);m.tick()
out=[]
for lev in (1,2,3):
 for left in (0,1):
  for pose in ('walk','warn','strike'):
   # Keep physical frame state aligned to ROM-selected knight mask.
   # The two characters are separate: compute silhouettes before comparing
   # practical forward facing hit limits (not an overlap at this distance).
   for a,v in {0x80:80+(1-2*left)*23,0x81:88,0x82:lev,0xa0:0,0x9e:0,0x9f:0,0xaf:80,0xb0:5 if pose=='warn' else 0,0xb1:8 if pose=='strike' else 0,0xb3:20,0xbe:0,0xac:1,0xd0:80,0xd1:88,0xd2:5 if pose=='warn' else 0,0xd3:8 if pose=='strike' else 0,0xd4:10 if pose=='walk' else 0,0xd5:12,0xd6:8*left,0xdc:0,0xe3:0,0xe4:0,0xe5:0,0xe8:82}.items():m.set(a,v)
   f=m.tick()
   a=np.array(m.img())
   def rows(rgb,minx,maxx):
    zs=np.all(a==rgb,axis=2);v=[]
    for y in range(75,168):
     x=(np.flatnonzero(zs[y,minx:maxx])+minx).tolist()
     if x:v.append((y,x))
    return v
   sk=rows((234,234,233),40,130)
   boss=rows((186,186,185),63,97)
   if lev==1:m.img().save(f'boss-pixels-{left}-{pose}.png')
   out.append(dict(L=lev,left=left,pose=pose,boss=boss,skraun=sk,ram=f.hex(),scanlines=m.raster[-1]))
m.close()
print(json.dumps(out))
