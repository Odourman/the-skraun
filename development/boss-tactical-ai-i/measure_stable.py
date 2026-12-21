from pathlib import Path
from collections import Counter,defaultdict
import struct,json,sys
modes=Counter(); out=defaultdict(dict); stack=0; assist=None; cost=defaultdict(list); rams=Counter(); cycles=defaultdict(list)
startPc,setups,ends=0xf4c5,{0xf299:'flank',0xf372:'lead',0xf2d9:'edge_watch'}, {0xfc38:'plan_return',0xf4ac:'classic_wait'}
from re import search
sy=Path('build/arrow_halo_romdev4/bank1.sym').read_text()
adr=lambda name:int(search(r'^'+name+r'\s+([0-9a-f]{4})',sy,flags=__import__('re').M)[1],16)
setups[adr('BossLane')]='inside_lane'
for c,tag,bp,arg in struct.iter_unpack('<QQQQ',Path(sys.argv[1]).read_bytes()):
 f,op=tag>>32,tag&0xffffffff;b,a=bp>>32,bp&0xffff;r,v=arg>>32,arg&255
 if op==0:
  if b==1 and a==startPc:assist=c
  if b==1 and a in setups:modes[setups[a]]+=1
  if b==0 and a in (0xf25a,0xf16f,0xf4ac) and assist is not None:
   cost[hex(a)].append(c-assist);assist=None
  if b==3 and a==0xf1ea:out[f].setdefault('overscan_first_poll',c)
  if b==3 and a==0xf114:out[f].setdefault('vblank_first_poll',c)
 if op==2 and b==1 and r in (0xd7,0xd8,0x1d7,0x1d8):rams[hex(r)]+=1
 if op==2 and 0x1e0<=r<=0x1ff:stack=max(stack,0x200-r)
 if op==2 and r==0x296 and b==3:
  if v==34:out[f]['overscan_timer_start']=c
  if v==43:out[f]['vblank_timer_start']=c
for f,v in out.items():
 for k,ke in [('overscan_first_poll','overscan_timer_start'),('vblank_first_poll','vblank_timer_start')]:
  if k in v and ke in v and v[k]>=v[ke]:cycles[k].append(v[k]-v[ke])
print(json.dumps(dict(samples=len(out),cost={k:[min(v),max(v),len(v)] for k,v in cost.items()},stack=stack,modes=modes,ram=rams,clock_ranges={k:[min(a),max(a),len(a)] for k,a in cycles.items()}),indent=2))
