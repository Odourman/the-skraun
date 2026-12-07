#!/usr/bin/env python3
"""Read-only archived replay analysis. Python 3 + numpy/scipy. No ROM execution.
Usage: python analyze.py MAT_EXTRACTED XXII_EXTRACTED OUTPUT_JSON
"""
import sys, json, hashlib, gzip, collections, math
from pathlib import Path
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import lil_matrix
M,X,O=map(Path,sys.argv[1:]); F=X/'frames'; D=X/'delivery'
read=lambda p:json.loads(p.read_text())
def manifest(p):
 lines=(p/'SHA256SUMS.txt').read_text().splitlines(); assert all(hashlib.sha256((p/l.split(maxsplit=1)[1].lstrip('*')).read_bytes()).hexdigest()==l.split()[0] for l in lines); return len(lines)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def profile(p):
 d=read(p); r=d['frames']; return d,np.array([list(bytes.fromhex(t['pre'])) for t in r],dtype=np.uint8),np.array([list(bytes.fromhex(t['post'])) for t in r],dtype=np.uint8)
def runs(b,valid=None):
 b=np.asarray(b,bool); b=b if valid is None else b & valid
 ix=np.flatnonzero(np.diff(np.r_[False,b,False])); return ix[1::2]-ix[::2]
def stats(a):
 a=np.asarray(a); return dict(n=int(a.size),max=int(a.max()) if a.size else 0,p95=float(np.percentile(a,95)) if a.size else 0,mean=float(a.mean()) if a.size else 0)
def eligible(s):
 active=(s[:,42]>=1)&(s[:,42]<=8)&(s[:,62]==0)&(s[:,44]>0)&(s[:,51]<128)
 k=[]
 for off in (80,87):
  k.append((s[:,off+5]>0)&(s[:,off+5]<128)&((s[:,off+4]&252)!=112))
 k.append(((s[:,99]&1)>0)&(s[:,99]<16)); return np.array(k).T & active[:,None]
def critical(s):return np.array([(s[:,82]>0)|(s[:,83]>0),(s[:,89]>0)|(s[:,90]>0),(s[:,96]>0)|(s[:,97]>0)]).T
def visstats(v,eligible,crit):
 return [{str(t):dict(visible=int(((v[:,i]>=t)&eligible[:,i]).sum()),eligible=int(eligible[:,i].sum()),zero_or_weak_runs=stats(runs(v[:,i]<t,eligible[:,i])),critical_weak_runs=stats(runs(v[:,i]<t,eligible[:,i]&crit[:,i]))) for t in (1,4,8,12)} for i in range(3)]
def pressure(p):
 d,s,q=profile(p); e=eligible(s); out={};
 for name,stmask in [('all',np.ones(len(s),bool)),*[(f'world{w}',((s[:,42]-1)//2)==w-1) for w in range(1,5)],*[(f'L{l}',s[:,2]==l) for l in (1,2,3)]]:
  W=H=C=G=0; expos=0; ww=[]; strikes=[]
  for i,off in enumerate((80,87)):
   w=s[:,off+2]; z=q[:,off+2]; k=s[:,off+3]; l=q[:,off+3]; a=e[:,i]&stmask; expos+=int(a.sum()); start=(w==0)&(z==14)&a; launch=(w==1)&(l>0)&a; W+=int(start.sum()); H+=int(launch.sum()); C+=int(((w>0)&(z==0)&~launch&a).sum()); G+=int(((k>0)&(s[:,100]==i)&a).sum()); ww+=runs(w>0,a).tolist(); strikes+=runs(k>0,a).tolist()
  out[name]=dict(knight_actor_frames=expos,warning_starts=W,strike_launches=H,warning_other_end=C,primary_strike_frames=G,warning_duration_runs=stats(ww),strike_runs=stats(strikes),arrow_active_frames=int(((s[:,35]!=0)&stmask).sum()),level_loss=int(((q[:,2]<s[:,2])&stmask).sum()),life_loss=int(((q[:,44]<s[:,44])&stmask).sum()))
 return out
# Independent archive integrity checks; source hashes anchored to live Git tree.
res={'manifest_entries':{str(p.name):manifest(p) for p in (M,D,F,X/'bus1',X/'bus2')},'rom_hashes':{n:sha(p) for n,p in [('D',D/'D/rom.bin'),('GEO',M/'geometry/GEO.bin'),('MAT',M/'halo/MAT_BALANCED.bin')]}}
base,pre,post=profile(F/'profile.json'); assert sha(D/'D/rom.bin')==base['rom_sha256']; assert len(pre)==18000
res['git_blob_hashes']={p.name:hashlib.sha1(f'blob {p.stat().st_size}\0'.encode()+p.read_bytes()).hexdigest() for p in (D/'D').glob('*.asm')}
e=eligible(pre); c=critical(pre); v={}; ps={};
for n,folder,p in [('D',F,F/'reference-J-natural-owned.json'),('GEO',M/'geometry/owned',M/'geometry/owned/natural-owned.json'),('MAT',M/'halo/balanced_owned',M/'halo/balanced_owned/natural-owned.json')]:
 rows=read(p)['rows']; assert all(x['f']==i and x['control_ram_equal'] for i,x in enumerate(rows)); v[n]=np.array([x['local_owned_pixels'] for x in rows]); ps[n]=np.array([x['p1_mask_pixels'] for x in rows]); assert np.array_equal(np.array([x['primary'] for x in rows]),pre[:,100]);
res['visibility']={n:visstats(a,e,c) for n,a in v.items()}; res['visibility_total']={n:int(p.sum()) for n,p in ps.items()}
res['stratified']={n:{f'L{l}_W{w}':visstats(a,e&(pre[:,2]==l)[:,None]&(((pre[:,42]-1)//2)==w-1)[:,None],c) for l in (1,2,3) for w in (1,2,3,4)} for n,a in v.items()}
res['local_delta']={n:dict(gained=int(((a>v['D'])&e).sum()),lost=int(((a<v['D'])&e).sum()),zero_rescued=int(((a>0)&(v['D']==0)&e).sum()),critical8_rescued=int(((a>=8)&(v['D']<8)&e&c).sum())) for n,a in v.items()}
# Physical bitmask inclusion, not just totals.
paths=[F/'reference-J-p1-masks.bits.gz',M/'geometry/owned/p1-masks.bits.gz',M/'halo/balanced_owned/p1-masks.bits.gz']; lut=np.array([i.bit_count() for i in range(256)],np.uint8); gain=np.zeros((18000,2),int); loss=gain.copy(); N=228*160//8
with gzip.open(paths[0],'rb') as a,gzip.open(paths[1],'rb') as b,gzip.open(paths[2],'rb') as d:
 for f in range(18000):
  aa,bb,dd=[np.frombuffer(k.read(N),np.uint8) for k in (a,b,d)]; assert len(aa)==len(bb)==len(dd)==N
  assert int(lut[aa].sum())==ps['D'][f]
  for i,z in enumerate((bb,dd)):
   assert int(lut[z].sum())==ps[('GEO','MAT')[i]][f]; gain[f,i]=lut[z&~aa].sum();loss[f,i]=lut[aa&~z].sum()
 assert not any(k.read(1) for k in (a,b,d))
res['physical_mask_deltas']={n:dict(gain=int(gain[:,i].sum()),loss=int(loss[:,i].sum()),affected_frames=int((gain[:,i]>0).sum()),train_gain=int(gain[:12000,i].sum()),holdout_gain=int(gain[12000:,i].sum())) for i,n in enumerate(('GEO','MAT'))}
# Same input tapes, no invented independent test. Compare full RAM except mask scratch.
res['matched']={}
for tag, bp, gp, mp in [('strategic',F/'profile.json',M/'geometry/replay/profile.json',M/'halo/balanced_replay/profile.json'),('aggressive',D/'runs/D-aggressive-delay/profile.json',M/'geometry/aggressive/profile.json',M/'halo/balanced_aggressive/profile.json'),('novice',D/'runs/D-novice/profile.json',M/'geometry/novice/profile.json',M/'halo/balanced_novice/profile.json')]:
 bd,bs,bq=profile(bp); res['matched'][tag]={};
 for n,p in [('GEO',gp),('MAT',mp)]:
  cd,cs,cq=profile(p); assert [r['input'] for r in bd['frames']]==[r['input'] for r in cd['frames']]; assert [r['scan'] for r in bd['frames']]==[r['scan'] for r in cd['frames']]; diff=np.flatnonzero((bq!=cq).any(0));res['matched'][tag][n]=dict(frames=len(bs),post_ram_diff=[hex(128+int(x)) for x in diff],events_equal=bd['events']==cd['events'],scan_counts=collections.Counter(r['scan'] for r in cd['frames']))
res['pressure']={n:pressure(p) for n,p in [('strategic',F/'profile.json'),('aggressive',D/'runs/D-aggressive-delay/profile.json'),('novice',D/'runs/D-novice/profile.json')]}
# Primary assignment model: not actual P1 mask or counterfactual gameplay. Live actors exogenous.
actual=pre[:,100]; slots=np.arange(3); ph=(pre[:,2]==3)&(pre[:,30]>0); warn=np.array([pre[:,82]>0,pre[:,89]>0,pre[:,96]>0]).T; strike=np.array([pre[:,83]>0,pre[:,90]>0,pre[:,97]>0]).T
res['scheduler']={}
for policy in ('actual','rr','age','age_critical','age_critical_phase'):
 sel=np.full(len(pre),-1); ages=np.zeros(3,int); last=-1; prev=np.zeros(3,bool)
 for f in range(len(pre)):
  live=e[f]; ages=np.where(live,ages+1,0); ages[~prev&live]=1; prev=live.copy()
  opts=np.flatnonzero(live)
  if not len(opts):continue
  if policy=='actual': k=int(actual[f]);k=k if k in opts else -1
  elif policy=='rr':k=min(opts,key=lambda i:(i-last-1)%3)
  else:
   # Hard oldest-first at age>=3 (3 actors, no new arrival guarantee without reset semantics).
   due=[i for i in opts if ages[i]>=3]
   if due:k=max(due,key=lambda i:(ages[i],-((i-last-1)%3)))
   else:
    def key(i):
     weight=0 if policy=='age' else 2*strike[f,i]+warn[f,i]
     if policy=='age_critical_phase' and ph[f]:
      ax=int(pre[f,[80,87,94][i]]); px=int(pre[f,0]); weight+=int((ax<px)==bool(pre[f,13]&1)) # heuristic only; not a calibrated physical phase score
     return (ages[i]+weight,ages[i],-((i-last-1)%3))
    k=max(opts,key=key)
  sel[f]=k
  if k>=0: ages[k]=0;last=k
 chosen=sel[:,None]==slots; res['scheduler'][policy]={'per_actor_gap':[stats(runs(~chosen[:,i],e[:,i])) for i in slots],'critical_miss_frames':int((~chosen&e&(warn|strike)).sum()),'warning_primary':int((chosen&e&warn).sum()),'strike_primary':int((chosen&e&strike).sum()),'knight_strike_primary':int((chosen[:,:2]&e[:,:2]&strike[:,:2]).sum()),'L3_halo_primary_miss':int((~chosen&e&ph[:,None]).sum()),'changed_primary_frames':int(((sel>=0)&(sel!=actual)).sum())}
# Halo MILP sensitivity, use archived actual feature gain calibration. Train 12k; holdout is SAME tape.
z=np.load(M/'halo/feature_gain_balanced.npz'); g=z['gain']; loc=z['local']; crit=z['critical']; old=z['oldv']; feats=read(M/'halo/optimization_balanced.json')['features']; n=len(feats); groups=collections.defaultdict(list)
for i,t in enumerate(feats):groups[(t['level'],tuple(t['rows']))].append(i)
res['halo_sensitivity']=[]
for threshold in (4,8,12):
 cases=[(f,i) for f,i in zip(*np.where(crit[:12000]&(old[:12000]>0)&(old[:12000]<threshold)&(old[:12000]+loc[:12000].sum(2)>=threshold)))];
 for bonus in (0,100,5000):
  A=lil_matrix((3+len(groups)+len(cases),n+len(cases))); ub=[]
  for j,l in enumerate((1,2,3)):
   for i,t in enumerate(feats):
    if t['level']==l:A[j,i]=t['cost']
   ub.append(math.floor([83,134,197][j]*.08))
  for j,inds in enumerate(groups.values(),3):
   A[j,inds]=1;ub.append(1)
  for j,(f,i) in enumerate(cases,3+len(groups)):
   A[j,:n]=-loc[f,i];A[j,n+j-3-len(groups)]=threshold-old[f,i];ub.append(0)
  score=g[:12000].sum(0).astype(float)+3*(loc[:12000]*crit[:12000,:,None]).sum((0,1)); sol=milp(-np.r_[score,np.repeat(bonus,len(cases))],integrality=np.ones(n+len(cases)),bounds=Bounds(0,1),constraints=LinearConstraint(A.tocsr(),-np.inf,ub),options={'time_limit':4}); assert sol.x is not None
  ids=np.flatnonzero(sol.x[:n]>.5); delta=loc[:,:,ids].sum(2); rr=crit&(old>0)&(old<threshold)&(old+delta>=threshold); res['halo_sensitivity'].append(dict(threshold=threshold,bonus=bonus,train_cases=len(cases),train_rescues=int(rr[:12000].sum()),holdout_rescues=int(rr[12000:].sum()),train_gain=int(g[:12000,ids].sum()),holdout_gain=int(g[12000:,ids].sum()),selected=ids.tolist(),status=int(sol.status)))
# Actual audio state, not acoustic judgement. Quantify worst interruption runs and deferrals.
a=read(F/'audio-state.json'); ah=np.array([r['halo_pre']>0 for r in a]); hum=np.array([bool(r['hum_channels']) for r in a]); q0=np.array([r['queue0_pre'] for r in a]); q1=np.array([r['queue1_pre'] for r in a]); eng=np.array([r['engine_cycles'] is not None for r in a]); voice1=np.array([r['voice1_pre'] for r in a]); volume1=np.array([r['regs_pre'][5] for r in a]);
res['audio']=dict(halo_frames=int(ah.sum()),hum_frames=int((ah&hum).sum()),hum_interruption_runs=stats(runs(~hum,ah)),outside_hum=int((~ah&hum).sum()),engine_deferred_with_queue=int((~eng&((q0!=0)|(q1!=0))).sum()),queue0_pending_runs=stats(runs(q0!=0)),queue1_pending_runs=stats(runs(q1!=0)),warning_voice_frames=int(((voice1&240)==176).sum()),warning_audible_frames=int((((voice1&240)==176)&(volume1>0)).sum()),engine_max=max(r['engine_cycles'] or 0 for r in a))
# Arrow witness: inherited actual J isolation, D pixels equal. Selected cases only.
ev=read(F/'reference-J-selected-gameplay-events.json'); ar=[r for r in ev['records'] if r.get('cause')=='arrow' and r.get('damage')]; by={r['f']:r for r in ev['records']};res['arrow']=dict(damage=len(ar),zero_isolated=[{'f':r['f'],'prev_pixels':by.get(r['f']-1,{}).get('m1_pixels'),'post_pixels':by.get(r['f']+1,{}).get('m1_pixels')} for r in ar if not r['m1_pixels']],pixels=[r['m1_pixels'] for r in ar],distance=[r.get('local_distance') for r in ar])
# Compare ROM bytes and native listing anchors, NOT free-space claims.
baseb=(D/'D/rom.bin').read_bytes();res['rom_diff']={n:[sum(x!=y for x,y in zip(baseb[j:j+4096],p.read_bytes()[j:j+4096])) for j in range(0,16384,4096)] for n,p in [('GEO',M/'geometry/GEO.bin'),('MAT',M/'halo/MAT_BALANCED.bin')]}
O.write_text(json.dumps(res,indent=2)); print(json.dumps({k:v for k,v in res.items() if k not in ('stratified','visibility','pressure')},indent=2))
