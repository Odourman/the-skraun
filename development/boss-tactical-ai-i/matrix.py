"""Directed native tactical comparisons. Fixture writes stop before gameplay."""
from pathlib import Path
from front import start
from collections import Counter
import sys,json,hashlib
core,rom=map(Path,sys.argv[1:3])
expert=int(sys.argv[3])
case=sys.argv[4]
stage=int(sys.argv[5])
m=start(core,rom,Path('.'))
tape=[]
def tick(u=0):
 tape.append(u)
 a=m.tick(u)
 return a
natural=case.startswith('natural')
if not natural:
 for i in range(10):tick()
 if expert:tick(8);tick()
 tick(1)
 for _ in range(3):a=tick()
if natural:
 t=Path('development/boss-knight-ranger/playtest-'+('expert' if expert else 'classic')+'.input').read_bytes()
 for u in t:
  a=tick(u)
  if a[0x35]==1 and a[0x55] in range(1,128) and not a[0x54]&0xf0 and a[0x3e]==0:break
 assert a[0x35]==1 and a[0x55] in range(1,128),len(tape)
else:
 for visit in range(1,85):
  if a[0x2a]==stage and a[0x35]==1:break
  m.set(0xbe,0xc0); a=m.tick()
 assert a[0x2a]==stage and a[0x35]==1,(stage,a[0x2a],visit)
 for i in range(400):
  a=m.tick()
  if not a[0x3e] and not a[0x54]&0xf0:break
 # Set the same defined start immediately before the first sampled tick.
 # Coordinates in the green corridor, full ROM combat/timers from next tick.
 seed={'idle':(78,93,76,135),'run':(72,81,73,125),'circle':(107,83,70,100),'corner':(27,65,84,38),'cast':(80,92,76,119),'knock':(79,86,80,113),'crowd':(87,92,82,117),'magic3':(84,91,79,128)}[case]
 for off,val in {0x80:seed[0],0x81:seed[1],0xd0:seed[2],0xd1:seed[3],0xd2:0,0xd3:0,0xd4:0,0xd7:0,0xd8:0,0xdc:0,0xac:3,0xb3:0,0x82:3 if case=='magic3' else 1,0x8d:32,0xda:0,0x9e:0,0xa0:0,0x9f:0}.items():m.set(off,val)
 # Deliberately adversarial fixture: boss scenes legally spawn solo.
 # A live K2 sentinel is NOT injected since it is not a legal encounter.
 a=m.ram()
start_i=len(tape);d=Counter(); q=[]; idle_streak=0; mobile=Counter(); reverses=0; last=(0,0); hold=0
for j in range(900 if natural else 560):
 if not a[0x2c] or a[0x35]!=1 or a[0x34]:break
 px,py,kx,ky=a[0],a[1],a[80],a[81]; dx=kx-px;dy=ky-py
 case2=case.removeprefix('natural-')
 if case2=='idle':u=0
 elif case2=='run':
  if j%72==0:hold=(64 if dx>0 else 128)|(16 if dy>0 else 32)
  u=hold
 elif case2=='corner':
  dest=(24,69) if j%180<94 else (120,107)
  u=(64 if px>dest[0]+2 else 128 if px<dest[0]-2 else 0)|(16 if py>dest[1]+2 else 32 if py<dest[1]-2 else 0)
 elif case2=='circle':
  u=[128,32,64,16][(j//27)%4]
 else:
  r={1:11,2:17,3:27}.get(a[2],11)
  rects=[tuple(a[o:o+4]) for o in range(0x40,0x50,4)]
  half={1:(4,6),2:(8,10),3:(16,15)}.get(a[2],(4,6))
  vx,vy=0,0
  cand=[]
  for vx in (-1,0,1):
   for vy in (-1,0,1):
    x=px+vx*3;y=py+vy*3
    if not (9+half[0]<=x<=153-half[0] and 11+half[1]<=y<=165-half[1]):continue
    if any(x+half[0]>=l and x-half[0]<rr and y+half[1]>=t and y-half[1]<b for l,rr,t,b in rects):continue
    xa=x-kx; ya=y-ky
    raw=-abs(abs(xa)+2*abs(ya)/3-(r-(3 if case2=='knock' else 1)))
    if a[82] or a[83]:
     forward=xa*(-1 if a[86]&8 else 1)>=0
     if forward and abs(xa)<(18 if a[2]==1 else 28) and abs(ya)<half[1]+4:raw-=80
    if vx==vy==0:raw-=.2
    cand.append((raw,vx,vy))
  if cand:_,vx,vy=max(cand)
  u=[64,0,128][vx+1]|[16,0,32][vy+1]
  if a[85] in range(1,128) and not (a[6]&64 or a[0x1e] or a[0x1f]&128) and abs(dx)<=r+1 and abs(dy)<=r:u|=1
 b=tick(u)
 if m.raster[-1]!=262:d['raster_bad']+=1
 if b[0x35]!=1: break
 d['frames']+=1
 d['life_losses']+=a[44]>b[44]
 if b[82] and not a[82]:d['warnings']+=1;d.setdefault('first_warning',j)
 if b[83] and not a[83]:d['swings']+=1;d.setdefault('first_swing',j)
 if b[84]>=128:d['knock_frames']+=1
 if b[85]!=a[85]:d['hp_changes']+=1
 if b[0x5c] or b[0x63]:d['unexpected_second_actor']+=1
 if not (a[82] or a[83] or a[84] or b[82] or b[83] or b[84] or b[85] not in range(1,128) or a[0x33] or b[0x33]):
  sx,sy=b[80]-a[80],b[81]-a[81]
  mobile[(sx,sy)]+=1
  d['eligible']+=1;d['move']+=bool(sx or sy);d['travel']+=abs(sx)+abs(sy)
  d['move_away_y']+=bool(sy and abs(b[81]-py)>abs(a[81]-py))
  d['move_away_x']+=bool(sx and abs(b[80]-px)>abs(a[80]-px))
  d['double_max'] = max(d['double_max'],abs(sx),abs(sy))
  idle_streak=idle_streak+1 if not(sx or sy) else 0
  d['max_stall']=max(d['max_stall'],idle_streak)
  if sx or sy:
   if sx*last[0]<0 or sy*last[1]<0:reverses+=1
   last=sx,sy
 else:idle_streak=0
 q.append([start_i+j,u,m.raster[-1],*b[:3],*b[80:89],b[0x8d-128],b[0x71],b[44]])
 a=b
m.close()
d['reversals']=reverses
out=Path(sys.argv[6]);out.mkdir(parents=True,exist_ok=True)
(out/'case.json').write_text(json.dumps(dict(scenario=case,stage=stage,mode=expert,stats=d,step_hist={str(k):v for k,v in mobile.items()},end_hp=a[85],wins=a[0x34],start=start_i,sha=hashlib.sha256(rom.read_bytes()).hexdigest()),indent=2))
(out/'trace.json').write_text(json.dumps(q,separators=(',',':')))
if natural:(out/'input.bin').write_bytes(bytes(tape))
