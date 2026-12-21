"""Directed native Stella bounding checks (not a natural recording)."""
from pathlib import Path
from front import start
import collections,json,hashlib,sys
m=start(Path('observer.so'),Path('final32/test.bin'),Path('.'))
mode=int(sys.argv[1])
for _ in range(12):m.tick()
if mode:m.tick(8);m.tick()
m.tick(1)
for _ in range(4):m.tick()
for _ in range(4):m.set(0xbe,0xc0);m.tick()
assert m.ram()[0x35]==1
result=[]
for world in range(1,9):
 for level in (1,2,3):
  for x in (23,143):
   for y in (33,155):
    for face in (0,8):
     for n,(w,st,f,hp) in enumerate([(0,0,0,16),(0,0,4,16),(10,0,0,16),(0,8,0,16),(0,0,0,0x8e)]):
      px=116 if not face else 44; py=90 if y<100 else 89
      values={0x80:px,0x81:py,0x82:level,0x8d:8,0x9e:0,0x9f:0,0xa0:0,0xa5:f|face,0xaa:world,0xaf:x,0xb0:hp if hp>=128 else w,0xb1:st,0xb3:0,0xbe:0,0xac:1,0xd0:x,0xd1:y,0xd2:w,0xd3:st,0xd4:0,0xd5:hp,0xd6:f|face,0xdc:0,0xe3:0,0xe4:0,0xe5:0,0xe8:(170-y)&254}
      for a,v in values.items():m.set(a,v)
      a=m.tick()
      assert m.raster[-1]==262,(world,level,x,y,face,n,m.raster[-1])
      g=m.img()
      ye=(y+1)&254
      selected=[(xx,yy) for yy in range(max(37,ye+4),min(228,ye+38)) for xx in range(160) if g.getpixel((xx,yy))==(186,186,185)]
      # COLUP1 grey is distinct from the ordinary arena and P0 luminance.
      assert selected,(world,level,x,y,face,n)
      b=[min(xx for xx,yy in selected),min(yy for xx,yy in selected),max(xx for xx,yy in selected),max(yy for xx,yy in selected)]
      assert x-19<=b[0]<=b[2]<=x+16,(world,level,x,y,face,n,b)
      result.append([world,level,x,y,face,n,b])
m.close()
print(json.dumps(dict(sha=hashlib.sha256(Path('final32/test.bin').read_bytes()).hexdigest(),mode=mode,cases=len(result),raster=262,max_width=max(b[2]-b[0]+1 for *_,b in result),max_height=max(b[3]-b[1]+1 for *_,b in result),rows=result)))
