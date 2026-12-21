"""Cold-boot native joystick-only candidate play; no RAM writes."""
from pathlib import Path
import sys,json,hashlib,collections as C,math
from front import start
core,rom=map(Path,sys.argv[1:3])
expert=int(sys.argv[3])
m=start(core,rom,Path('.'))
inputs=[]; a=None
def tick(k):
 global a
 inputs.append(k); a=m.tick(k)
 return a
for _ in range(10):tick(0)
if expert:tick(8);tick(0)
tick(1)
for _ in range(3):tick(0)
assert a[6]&32==expert*32 and not a[0x1f]&128
visits=set(); events=[]; last=0; last_u=0; wins=0; valid=0
for j in range(40000):
 px,py,lev=a[:3]; stage=a[0x2a]; visit=a[0x71]; boss=a[0x35]==1; pause=a[0x3e]
 if not a[0x2c] or j>100 and a[0x1f]&128:break
 if (stage,visit) not in visits:
  visits.add((stage,visit));events.append((j,stage,visit,lev,a[0x55],a[0x34]))
 if boss and a[0x34] and not last:wins+=1
 last=bool(a[0x34])
 if pause or a[0x33]&128:tick(0);continue
 half=[0,4,8,16][lev]; tall=[0,6,10,15][lev]
 knights=[]
 for o in (0x50,0x57):
  x,y,w,s,re,hp,face=a[o:o+7]
  if 0<hp<128 and re&0xfc!=0x70:knights.append((x,y,w,s,face,hp))
 rx,ry,draw,release,cool,ral=a[0x5e:0x64]
 if ral&1 and ral<16:rn=(rx,ry)
 else:rn=None
 targs=[(x,y,'knight') for x,y,*_ in knights]+([(rx,ry,'ranger')] if rn else [])
 can_fire=not (a[6]&64 or a[0x1e] or a[0x1f]&128)
 r=(0,12,17,28)[lev]
 if a[0x1c] and lev<3 and not boss:
  targs.append((a[0x3a]+(2 if lev==1 else 3),83,'orb'))
 rects=[tuple(a[o:o+4]) for o in range(0x40,0x50,4)]
 # approximate world collision, steer against physical rectangles
 def ok(x,y):
  return 7+half<=x<=155-half and 23+tall<=y<=165-tall and not any(x+half>=l and x-half<rr and y+tall>=t and y-tall<b for l,rr,t,b in rects)
 if not targs:tx,ty,role=(80,88,'idle')
 else:
  def score(t):
   x,y,k=t;dd=abs(px-x)+abs(py-y)
   return dd-(50 if k=='orb' and lev==1 else 27 if k=='orb' else 12 if k=='ranger' else 0)
  tx,ty,role=min(targs,key=score)
 steer=[]
 for vx in (-1,0,1):
  for vy in (-1,0,1):
   x=px+vx*(4 if vy else 5);y=py+vy*(4 if vx else 5)
   if not ok(x,y) and (vx or vy):continue
   xa,ya=x-tx,y-ty; dist=abs(xa)+2*abs(ya)/3
   raw=-abs(dist-(r-2 if role in ('knight','ranger') else 0))-.13*abs(ya)
   if role=='orb':raw= -2*(abs(xa)+abs(ya))
   if role=='idle':raw=-.3*(abs(xa)+abs(ya))
   for kx,ky,w,s,face,_ in knights:
    dx,dy=x-kx,y-ky; bound=[0,9,13,19][lev]+(4 if boss else 0)
    forward=(dx*(-1 if face&8 else 1)>=0)
    if w or s:
     if forward and abs(dx)<bound+2 and abs(dy)<tall+3:raw-=120
     elif forward and abs(dx)<bound+8 and abs(dy)<tall+7:raw-=28
    elif abs(dx)<bound and abs(dy)<tall+3 and not a[0x1e]:raw-=6
   if a[0x23]:
    ax,ay=a[0x38:0x3a]; sx=1 if a[0x23]==1 else -1; sy=0 if not a[0x24] else 1 if a[0x24]==1 else -1
    for b in (0,4,8,12,18):
     if abs(x-ax-sx*b)<half+5 and abs(y-ay-sy*b)<tall+5:raw-=45
   if not(vx or vy):raw-=.4
   steer.append((raw,vx,vy))
 vx,vy=max(steer)[1:] if steer else (0,0)
 u=({-1:64,0:0,1:128}[vx]|{-1:16,0:0,1:32}[vy])
 if can_fire and any(k!='orb' and abs(px-x)<=r+1 and abs(py-y)<r for x,y,k in targs):u|=1
 tick(u)
 assert m.raster[-1]==262,(j,m.raster[-1])
m.close()
Path(f'natural-{expert}.input').write_bytes(bytes(inputs))
print(json.dumps(dict(expert=expert,frames=len(inputs),visits=events,boss_wins=wins,last_ram=a.hex(),rom=hashlib.sha256(rom.read_bytes()).hexdigest())))
