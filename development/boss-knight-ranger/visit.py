from pathlib import Path
import sys,json
from front import start
core,rom=map(Path,sys.argv[1:3])
expert=int(sys.argv[3])
m=start(core,rom,Path('.'))
for _ in range(10): a=m.tick()
if expert:
 m.tick(8);m.tick()
m.tick(1)
for _ in range(3): a=m.tick()
assert not a[0x1f]&128 and bool(a[6]&32)==bool(expert)
log=[]
loop=list(range(1,9))+list(range(8,0,-1))
for visit in range(1,171):
 boss=visit%5==0
 if visit>1:
  m.set(0xbe,0xc0) # seed end of automatic exit; no other writes
  a=m.tick()
 assert a[0x2a]==loop[(visit-1)%16],(visit,list(a[0x2a:0x2c]))
 assert (a[0x2b]>>7)==((visit-1)%16>=8)
 if boss:
  assert (a[0x35],a[0x55],a[0x5c],a[0x63],a[0x65])==(1,min(120,8+4*(visit//5)),0,0,0),(visit,list(a))
 else:
  stage=a[0x2a];tier=(a[0x2b]>>5)&3
  hp=(2,2,3,3,3,3,4,4)[stage-1]+tier
  assert (a[0x55],a[0x5c])==(hp,hp),(visit, stage,tier,a[0x55],a[0x5c])
  assert a[0x35]==(5,6,7,9,10,11,13,15)[stage-1]+3*tier,(visit,a[0x35])
 assert m.raster[-1]==262,(visit,m.raster[-1])
 log.append([visit,a[0x2a],a[0x2b],a[0x71],a[0x35],a[0x55],a[0x5c],a[0x63],a[0x65]])
 for _ in range(3):a=m.tick()
 assert a[0x71]==log[-1][3],(visit,a[0x71],log[-1][3])
for k in (4,0,0):
 a=m.tick(k)
assert a[0x71]==1 and a[0x2a]==1
m.close()
print(json.dumps(log))
