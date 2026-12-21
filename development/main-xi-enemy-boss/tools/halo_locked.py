"""Frame-level native A/B halo-core witness. Forced inputs are diagnostics."""
import sys,json,hashlib
from pathlib import Path
from front import start
c,r=map(Path,sys.argv[1:3])
expert=int(sys.argv[3])
m=start(c,r,Path('.'))
for _ in range(12):m.tick()
if expert:m.tick(8);m.tick()
m.tick(1)
for _ in range(4):m.tick()
for _ in range(4):m.set(0xbe,0xc0);m.tick()
assert m.ram()[0x35]==1
rows=[]
for l in (1,2,3):
 for q in range(4):
  parity=q&1; facing=(q>>1)*8
  for dy in (-15,-10,-6,0,6,10,15):
   for dx in range(-36,37):
    for adr,val in {0x80:80+dx,0x81:88+dy,0x82:l,0x8d:parity,0x9e:8,0x9f:0,0xa0:0,0xaf:80,0xb0:0,0xb1:0,0xb3:0,0xbe:0,0xac:1,0xd0:80,0xd1:88,0xd2:3,0xd3:0,0xd4:18,0xd5:12,0xd6:facing,0xdc:0,0xe3:0,0xe4:0,0xe5:0,0xe8:82}.items():m.set(adr,val)
    a=m.tick()
    assert m.raster[-1]==262,(l,parity,dx,dy,m.raster[-1])
    rows.append([l,q,dy,dx,a[85]<12,a[82],a[83],a[84],a[0x74],a[2]])
m.close()
print(json.dumps(dict(sha=hashlib.sha256(r.read_bytes()).hexdigest(),expert=expert,rows=rows)))
