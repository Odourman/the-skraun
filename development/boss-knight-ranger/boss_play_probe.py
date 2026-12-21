from pathlib import Path
import sys,json,hashlib
from front import start
c,rompath=map(Path,sys.argv[1:3])
expert=int(sys.argv[3])
m=start(c,rompath,Path('.'))
for _ in range(10):m.tick()
if expert:m.tick(8);m.tick()
m.tick(1)
for _ in range(3):m.tick()
for _ in range(4):m.set(0xbe,0xc0);m.tick()
a=m.ram();assert a[0x35]==1
inputs=[];ev=[];prev=-1; prevact=0; streak=0; ft=0
for j in range(7800):
 px,py,lev=a[:3]; kx,ky,w,s,rest,hp,face=a[0x50:0x57]
 if hp!=prev:
  ev.append([j,hp,lev,px,py,kx,ky,w,s,rest,a[0x71]]);prev=hp
 if a[0x71]!=8 or not a[0x2c] or (a[0x34]>=1 and not hp):break
 # Prioritise a moving cast from the side; avoid the front of a locked blade.
 dx,dy=px-kx,py-ky
 haze=a[0x1e]
 can_fire=not (a[6]&64 or haze or a[0x1f]&128)
 r=(0,12,17,28)[lev]
 kick=(0,12,16,23)[lev]
 steer=[]
 for vx in (-1,0,1):
  for vy in (-1,0,1):
   x=px+vx*3;y=py+vy*3
   if x<12 or x>147 or y<26 or y>153:continue
   width=(0,4,8,16)[lev];height=(0,6,12,18)[lev]
   rects=[tuple(a[o:o+4]) for o in range(0x40,0x50,4)]
   if any(x+width>=l and x-width<rr and y+height>=t and y-height<b for l,rr,t,b in rects):continue
   xa,ya=x-kx,y-ky; dist=abs(xa)+2*abs(ya)/3
   forward=xa*(-1 if face&8 else 1)>=0
   risk=(w or s) and forward and abs(xa)<kick and abs(ya)<(0,8,11,14)[lev]
   raw=-(abs(dist-(r-1 if can_fire or not haze else r+4)))-.35*abs(ya- (3 if dy>=0 else -3))
   if risk:raw-=100
   if (w or s) and forward and abs(xa)<kick+4:raw+=.8*abs(ya)
   if px==x and py==y:raw-=.1
   steer.append((raw,vx,vy))
 vx,vy=max(steer)[1:] if steer else (0,0)
 u=({-1:64,0:0,1:128}[vx]|{-1:16,0:0,1:32}[vy])
 if can_fire and hp and hp<128 and abs(dx)<=r+1 and abs(dy)<=r and (rest&0xfc)!=0x70:u|=1
 inputs.append(u);a=m.tick(u)
 assert m.raster[-1]==262,(j,m.raster[-1])
m.close()
Path(f'boss-play-{expert}.input').write_bytes(bytes(inputs))
print(json.dumps(dict(expert=expert,frames=len(inputs),events=ev,last=a.hex(),won=bool(a[0x34]),sha=hashlib.sha256(rompath.read_bytes()).hexdigest())))
