from pathlib import Path
import sys, numpy as np, json
from front import start
c,r=map(Path,sys.argv[1:3])
m=start(c,r,Path('.'))
for _ in range(10):m.tick()
m.tick(1)
for _ in range(5):m.tick()
for j in range(4):m.set(0xbe,0xc0);m.tick()
for _ in range(120):m.tick()
assert m.ram()[0x35]==1
colors={}
for center in (0,3,7,9,16,60,120,143,150,155,159):
 m.set(0xd0,center);m.set(0xd1,88);m.set(0xd4,25)
 m.set(0xd2,0);m.set(0xd3,0);m.set(0xd6,0)
 m.set(0xbe,0);m.set(0x80,80);m.set(0x81,116);m.set(0xb3,0)
 for _ in range(3): f=m.tick()
 p=np.array(m.img())
 cs=[]
 for col in np.unique(p.reshape(-1,3),axis=0):
  if not np.any(col):continue
  rows,xs=np.where(np.all(p[65:194]==col,axis=2))
  if len(xs)>20:cs.append([col.tolist(),len(xs),[int(xs.min()),int(xs.max()),int(rows.min()+65),int(rows.max()+65)]])
 colors[center]=cs
 if center in (3,7,120,150,159): m.img().save(f'boss-x{center}.png')
m.close(); print(json.dumps(colors,indent=2))
