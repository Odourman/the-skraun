from pathlib import Path
import sys,json
from front import start
c,r=map(Path,sys.argv[1:3])
expert=int(sys.argv[3])
m=start(c,r,Path('.'))
for _ in range(10):m.tick()
if expert:m.tick(8);m.tick()
m.tick(1)
for _ in range(3):m.tick()
for _ in range(4):m.set(0xbe,0xc0);m.tick()
assert m.ram()[0x35]==1
result=[]
for L,range_normal in enumerate((9,13,19),1):
 for left in (0,1):
  for distance in (0,range_normal-1,range_normal,range_normal+3,range_normal+4,range_normal+5):
   for struck in (False,True):
    # At centre of clear Dream arena, initialize the *visible* pose and
    # bank0 combat state, then run real cartridge; no write after arming.
    for a,v in {0x80:80+(1-2*left)*distance,0x81:88,0x82:L,0xa0:0,0x9e:0,0x9f:0,0xaf:76,0xb0:0,0xb1:(9 if struck else 0),0xb3:0,0xb8:0,0xb9:0,0xbe:0,0xac:1,0xd0:80,0xd1:88,0xd2:0,0xd3:(9 if struck else 0),0xd4:(0 if struck else 20),0xd5:12,0xd6:8*left,0xdc:0,0xe3:0,0xe4:0,0xe5:0,0xe8:82}.items():m.set(a,v)
    f=m.tick()
    hit=(not f[0x2c] if L==1 else f[2]!=L) or bool(f[0x33])
    expected=struck and distance<((11,15,22)[L-1] if left else range_normal+4)
    result.append(dict(level=L,left=left,distance=distance,struck=struck,hit=bool(hit),expected=expected,scanlines=m.raster[-1]))
m.close()
print(json.dumps(result))
assert all(a['hit']==a['expected'] and a['scanlines']==262 for a in result)
