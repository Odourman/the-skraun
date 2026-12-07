#!/usr/bin/env python3
"""Read-only supplementary model. Usage: python constraints.py MAT XXII OUT.json"""
import sys,json,gzip,re,collections,itertools
from pathlib import Path
import numpy as np
M,X,O=map(Path,sys.argv[1:]); D=X/'delivery/D'; F=X/'frames'; load=lambda p:json.loads(p.read_text())
def profile(p):
 d=load(p);return [np.array([list(bytes.fromhex(t[k])) for t in d['frames']],dtype=np.uint8) for k in ('pre','post')]
def runs(b):
 a=np.flatnonzero(np.diff(np.r_[False,b,False]));return a[1::2]-a[::2]
def stats(a):return dict(n=len(a),max=int(max(a,default=0)),p95=float(np.percentile(a,95)) if len(a) else 0)
s,q=profile(F/'profile.json'); active=(s[:,42]>=1)&(s[:,42]<=8)&(s[:,62]==0)&(s[:,44]>0)&(s[:,51]<128)
e=np.array([(s[:,85]>0)&(s[:,85]<128)&((s[:,84]&252)!=112),(s[:,92]>0)&(s[:,92]<128)&((s[:,91]&252)!=112),((s[:,99]&1)>0)&(s[:,99]<16)]).T & active[:,None]
admit=np.array([s[:,85]!=0,s[:,92]!=0,(s[:,99]&1)!=0]).T & active[:,None]
warn=np.array([s[:,82]>0,s[:,89]>0,s[:,96]>0]).T; strike=np.array([s[:,83]>0,s[:,90]>0,s[:,97]>0]).T
res={'equal_admission':{},'admission_counts':dict(by_count=np.bincount(admit.sum(1),minlength=4).tolist(),live_combat_by_count=np.bincount(e.sum(1),minlength=4).tolist())}
for policy in ('actual','rr','bounded_age','strike_first'):
 sel=np.full(len(s),-1); ages=np.zeros(3,int); last=-1; prev=np.zeros(3,bool)
 for f,live in enumerate(admit):
  ages=np.where(live,ages+1,0); opts=np.flatnonzero(live)
  if not len(opts):continue
  if policy=='actual': k=int(s[f,100]); k=k if k in opts else -1
  elif policy=='rr':k=min(opts,key=lambda i:(i-last-1)%3)
  else:
   due=[i for i in opts if ages[i]>=3]
   if due and policy=='bounded_age':k=max(due,key=lambda i:(ages[i],-((i-last-1)%3)))
   else:k=max(opts,key=lambda i:((2*int(strike[f,i])+int(warn[f,i]))*(4 if policy=='strike_first' else 1)+ages[i],ages[i],-((i-last-1)%3)))
  sel[f]=k
  if k>=0:ages[k]=0;last=k
 chosen=sel[:,None]==np.arange(3); res['equal_admission'][policy]=dict(admitted_miss=[stats(runs(~chosen[:,i]&admit[:,i])) for i in range(3)],combat_miss=[stats(runs(~chosen[:,i]&e[:,i])) for i in range(3)],critical_miss=int((~chosen&e&(warn|strike)).sum()),knight_strike_primary=int((chosen[:,:2]&e[:,:2]&strike[:,:2]).sum()),changed=int(((sel!=s[:,100])&(sel>=0)).sum()))
# Enumerate all hold/advance patterns under two forced advances per four phase ticks.
worst=0; examples=[]
for start in range(4):
 for holds in itertools.product((0,1),repeat=8):
  if any(holds[t] and ((start+t)&2) for t in range(8)):continue
  advances=0
  for t,h in enumerate(holds):
   advances+=1-h
   if advances==3:
    if t>worst:worst=t;examples=[start,list(holds[:t+1])]
    break
res['phase_hold_bound']={'max_missed_frames':worst,'example_phase_and_holds':examples,'model':'three admitted throughout; holds allowed in phase0/1, forced advance phase2/3; geometry ignored (conservative)'}
# Reclassify broad threshold rescues into combat cues vs cosmetic.
z=np.load(M/'halo/feature_gain_balanced.npz'); opt=load(M/'halo/optimization_balanced.json'); print('opt keys',list(opt))
# The actual observed local pixel counts from paired isolation.
b=load(F/'reference-J-natural-owned.json')['rows']; m=load(M/'halo/balanced_owned/natural-owned.json')['rows']; B=np.array([r['local_owned_pixels'] for r in b]);V=np.array([r['local_owned_pixels'] for r in m]); broad=z['critical']; hits=np.argwhere(broad&(B>0)&(B<8)&(V>=8)); classes=collections.Counter(); witnesses=[]
for f,i in hits:
 if i<2:
  off=80+7*i; a=int(s[f,off+5]); typ='death' if a>=128 else 'warning' if warn[f,i] else 'strike' if strike[f,i] else 'recoil' if s[f,off+4]>=128 else 'other'
 else:typ='death' if s[f,99]>=128 else 'draw' if warn[f,i] else 'release' if strike[f,i] else 'other'
 classes[typ]+=1; witnesses.append([int(f),int(i),typ,int(B[f,i]),int(V[f,i])])
res['critical_reclassification']=dict(counts=dict(classes),witnesses=witnesses)
# Classify warning cancellation by observable post-state, not implied cause.
res['warning_end']={}
for tag,p in [('strategic',F/'profile.json'),('aggressive',X/'delivery/runs/D-aggressive-delay/profile.json'),('novice',X/'delivery/runs/D-novice/profile.json')]:
 a,b=profile(p); counts=collections.Counter()
 for off in (80,87):
  for f in np.flatnonzero((a[:,off+2]>0)&(b[:,off+2]==0)):
   if a[f,off+2]==1 and b[f,off+3]>0:typ='strike'
   elif b[f,off+5]==0 or b[f,off+5]>=128:typ='dead_or_removed'
   elif b[f,off+4]>=128:typ='recoil'
   elif b[f,44]<a[f,44] or b[f,42]!=a[f,42]:typ='life_or_stage_reset'
   else:typ='other'
   counts[typ]+=1
 res['warning_end'][tag]=dict(counts)
# Exact collision-center graph using CandidateValid half-open bounds and raw source rects.
def table(label,txt):
 z=re.search(r'^'+label+r':\s*(?:\n\s*)?dc\.b ([^;\n]+)',txt,re.M).group(1);return [int(i.strip().replace('$','0x'),0) for i in z.split(',')]
b0=(D/'bank0.asm').read_text();b3=(D/'bank3.asm').read_text(); rects=[]
for line in b0.split('WorldRects:\n')[1].splitlines()[:8]:rects.append([int(x.replace('$','0x'),0) for x in re.findall(r'\$[\dA-F]{2}',line.split(';')[0])])
res['maps']={}
for l in (1,2,3):
 a,b,c,d,hw,hh=[table(k,b3)[l] for k in ('MinCX','MaxCX','MinCY','MaxCY','WidthHalf','HeightHalf')]
 for w,R in enumerate(rects,1):
  valid={(x,y) for x in range(a,b) for y in range(c,d) if all(x+hw<x0 or x-hw>=x1 or y+hh<y0 or y-hh>=y1 for x0,x1,y0,y1 in zip(R[::4],R[1::4],R[2::4],R[3::4]))};unseen=valid.copy();sizes=[]
  while unseen:
   todo=[unseen.pop()];count=0
   while todo:
    x,y=todo.pop();count+=1
    for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
     if p in unseen:unseen.remove(p);todo.append(p)
   sizes.append(count)
  res['maps'][f'{w}_L{l}']=dict(centers=len(valid),components=sorted(sizes,reverse=True),open_fraction=len(valid)/((b-a)*(d-c)))
# Recorded physical bus ledger; 640 selected frames, not exhaustive WCET.
pcs={0xf12e:'first_GRP0',0xf138:'first_PF1',0xf13b:'first_ENABL',0xf16b:'second_GRP0',0xf172:'second_ENAM1',0xf18a:'second_GRP1'}
# derive actual store PC from listing, first row values explicit below
for line in (D/'bank3.lst').read_text().splitlines():
 if re.search(r'\bf1[23][0-9a-f]\b',line) and '\tsta\t' in line:print(line)
led=collections.defaultdict(lambda:[0,999999,-1,999999,-1]); recs=0
for p in sorted(X.glob('bus*/bus-*.bin.gz')):
 with gzip.open(p,'rb') as f:
  while chunk:=f.read(32*131072):
   A=np.frombuffer(chunk,'<u8').reshape(-1,4);recs+=len(A); q=A[((A[:,1]&0xffffffff)==3)&((A[:,2]>>32)==3)];pc=q[:,2]&65535;reg=(q[:,3]>>32)&63;beam=(q[:,3]&0xffffffff)>>8;scan=q[:,3]>>40
   for k in np.unique(pc[(pc>=0xf12c)&(pc<=0xf1a2)]):
    z=pc==k; key=f'{int(k):04x}:reg{int(reg[z][0]):02x}';v=led[key];v[0]+=int(z.sum());v[1]=min(v[1],int(beam[z].min()));v[2]=max(v[2],int(beam[z].max()));v[3]=min(v[3],int(scan[z].min()));v[4]=max(v[4],int(scan[z].max()))
res['bus']={'records':recs,'windows':640,'ledger_count_beam_min_max_scan_min_max':dict(led)}
# Worst ordinary both sprites active path, excluding WSYNC stall itself; end store included.
res['pair_second_cycles']={'groups':[3,4,5,3,2,2,3,3,2,2,5,3,3,3,2,2,3,3,2,2,5,3,2,3,3],'base':sum([3,4,5,3,2,2,3,3,2,2,5,3,3,3,2,2,3,3,2,2,5,3,2,3,3]),'indirect_page_penalty_upper':3,'note':'after WSYNC release through next WSYNC store; ordinary visible path only; not switch/terminal WCET'}
O.write_text(json.dumps(res,indent=2)); print(json.dumps({k:v for k,v in res.items() if k not in ('maps','bus','critical_reclassification')},indent=2)); print('critical',classes,'maps',res['maps'],'bus',res['bus'])
