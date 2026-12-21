"""Stepped native diagnostic A/B against calibrated P0 source mask origin."""
import json,re,sys,hashlib
from pathlib import Path
from front import start
c,r=map(Path,sys.argv[1:3])
expert=int(sys.argv[3])
s=Path('base/experiments/fullgame1_arrow_halo_20261125/bank3.asm').read_text()
art={(l,p):[int(z,16) for z in re.findall(r'\$([0-9A-Fa-f]{2})',re.search(r'^PlayL'+str(l)+r'P'+str(p)+r':\n((?: +dc\.b [^\n]+\n)+)',s,re.M)[1])] for l in (1,2,3) for p in range(4)}
m=start(c,r,Path('.'))
for _ in range(12):m.tick()
if expert:m.tick(8);m.tick()
m.tick(1)
for _ in range(4):m.tick()
for _ in range(4):m.set(0xbe,0xc0);m.tick()
assert m.ram()[0x35]==1
diff=[];count=0;nh=0;phantom=0;noblade=0;raster=[]
for l in (1,2,3):
 for left in (0,1):
  for face in (0,1):
   for move in (0,1):
    for dy in (-15,-10,-6,0,6,10,15):
     for dist in range(0,27):
      px=80+(-1 if left else 1)*dist;py=88+dy
      for a,v in {0x80:px,0x81:py,0x82:l,0x8d:8,0x8e:face,0x9e:0,0x9f:0,0xa0:0,0xa5:8*left,0xaf:80,0xb0:0,0xb1:8,0xb3:0,0xbe:0,0xac:1,0xd0:80,0xd1:88,0xd2:0,0xd3:8,0xd4:0,0xd5:12,0xd6:8*left,0xdc:0,0xe3:0,0xe4:0,0xe5:0,0xe8:82}.items():m.set(a,v)
      f=m.tick((64 if face else 128) if move else 0)
      px2,py2=f[:2]; gait=int(px!=px2)
      p=face*2+gait
      blade=(range(61,65) if left else range(93,97)) if ('wide' in r.parent.name or 'final32' in r.parent.name) else (range(70,77) if left else range(84,90))
      scale=1<<(l-1); orig=px2-(0,7,10,18)[l];bottom=py2+(0,36,40,45)[l]
      row0=bottom-118
      hits=any(0<=row<len(art[l,p]) and any(0<=(x-orig)//scale<8 and art[l,p][row]&(0x80>>((x-orig)//scale)) for x in blade) for row in (row0,row0-1))
      expected=hits and (px2<=80 if left else px2>=80)
      hit=bool(f[51] or f[2]!=l or not f[44]);count+=1;nh+=hit
      if m.raster[-1]!=262:raster.append([l,dy,dist,m.raster[-1]])
      if hit!=expected:
       diff.append([l,left,face,move,dy,dist,px2,py2,hit,expected,f[0x72]])
       phantom+=hit and not expected;noblade+=expected and not hit
m.close()
print(json.dumps(dict(sha=hashlib.sha256(r.read_bytes()).hexdigest(),mode=expert,count=count,hits=nh,unexpected_hits=phantom,unexpected_misses=noblade,rasterfail=raster,first_diffs=diff[:60])))
