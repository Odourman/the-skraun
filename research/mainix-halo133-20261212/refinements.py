#!/usr/bin/env python3
"""Issue133 supplemental source-only geometry, schedule and contact analysis.
python refinements.py NATIVE.zip REGRESSION_GEOMETRY_TRACE.zip --out results
No ROM build, no emulator. Inputs are exact archived data.
"""
import argparse, csv, json, itertools, collections, functools, zipfile, ast
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from analyze_halo import *

@functools.lru_cache(maxsize=None)
def endpoint_margin(px,b,wall,refl,regs,ind,margin):
    t=target(px,b)
    if not t:return True
    lo,hi=span(t);a=cell(lo-margin,hi-lo+1+2*margin)|wall
    pf=wall
    for _,_,_,g in pf_groups(refl,regs,ind):
        if not g&~a:pf|=g
    ends=[x for x in (lo,hi) if not pf>>x&1]
    if not ends:return True
    for j,g in LOOK[ends[0]]:
        if g&~a:continue
        if len(ends)==1 or any((h>>ends[1]&1) and not h&~a for h in CAND[j][2]):return True
    return False

def robust_extent(inp):
    # Tolerance 0,1,2,3 extra exterior clocks; old endpoints themselves must still be covered.
    # P0 can change anchor and mode every row, all PF bits arbitrary under selected grouping.
    families=[('PF012_static',(0,1,2),False),('PF2_independent',(2,),True),('PF12_independent',(1,2),True),('PF012_independent',(0,1,2),True)]
    wide=[(i,b) for i,b in enumerate(reversed(inp['aura'])) if b&64]
    stats=[];witness=[]
    for w in range(1,9):
      cnt=collections.Counter();wm={y:wall_at(inp,w,y) for y in range(22,206)}
      for px in range(20,141):
       for py in range(19,158):
        if not legal(px,py,inp['rects'][w-1]):continue
        cnt['legal']+=1
        for margin in (1,2,3):
         for name,regs,ind in families:
          for i,b in wide:
           y=py+5+i
           if y not in wm:continue
           if not endpoint_margin(px,b,wm[y][0],w&1,regs,ind,margin):
            cnt[f'{name}_m{margin}']+=1;break
        # A sentinel resets PF registers. A wide row at such a pair must stand on P0 alone.
        if any((py+5+i in wm) and wm[py+5+i][1] and not endpoint_margin(px,b,0,w&1,(),False,0) for i,b in wide):cnt['sentinel_p0_impossible']+=1
      stats.append({'world':w,'legal':cnt['legal'],**{f'{name}_m{m}':cnt[f'{name}_m{m}'] for m in (1,2,3) for name,_,_ in families},'sentinel_p0_impossible':cnt['sentinel_p0_impossible']})
    return stats

def fixed_extent(inp):
    # All horizontal centres, two central Y alignments, both actual map/reflection cases.
    # Fixed P0 mode+physical anchor per frame, PF pairs shared. Expanded envelope only.
    families=[('PF2_static',(2,),False),('PF012_static',(0,1,2),False),('PF2_independent',(2,),True),('PF1_independent',(1,),True),('PF12_independent',(1,2),True),('PF012_independent',(0,1,2),True)]
    out=[]
    for px in range(20,141):
      p0_cover.cache_clear()
      for w in (1,2):
       for py in (88,89):
        if not legal(px,py,inp['rects'][w-1]):continue
        top=py+5;bottom=top+51;ys=range(top&~1,(bottom|1)+1)
        rows={y:target(px,inp['aura'][51-y+top]) if top<=y<=bottom else 0 for y in ys}
        walls={y:wall_at(inp,w,y) for y in ys}
        # widest pairs first, only order of constraints changes.
        pairs=sorted(range(top&~1,(bottom|1)+1,2),key=lambda y:-sum((span(rows[j])[1]-span(rows[j])[0]) if rows[j] else 0 for j in (y,y+1)))
        for margin in (0,3):
         allow={y:cell(span(t)[0]-margin,span(t)[1]-span(t)[0]+1+2*margin)|walls[y][0] if t else walls[y][0] for y,t in rows.items()}
         ends={y:((1<<span(t)[0])|(1<<span(t)[1])) if t else 0 for y,t in rows.items()}
         for name,regs,ind in families:
          groups=pf_groups(w&1,regs,ind);ok=np.ones(len(CAND),dtype=bool)
          for y in pairs:
           pf,_=pf_pair(groups,allow[y],allow[y+1]) if not(walls[y][1] or walls[y+1][1]) else (0,[])
           for j in (y,y+1):
            if not ends[j]:continue
            p,_=p0_cover(allow[j]);end=np.array(lanes(ends[j]),dtype=np.uint64);pfg=np.array(lanes(pf|walls[j][0]),dtype=np.uint64);ok &= np.all(((p|pfg)&end)==end,axis=1)
           if not ok.any():break
          out.append(dict(world=w,px=px,py=py,margin=margin,family=name,anchors=int(ok.sum()),quad_anchors=int(ok[7*160:8*160].sum())))
    return out

def shared_sweep(inp):
    # Check all horizontal player centres for exact complete source contour in
    # one independently addressable PF half driven by the SAME A as GRP0.
    # Independent row bytes, fixed NUSIZ and anchor, other half cleared for free,
    # no obstacles/sentinels/CPU restrictions. Exact covers all 15 unique masks.
    rows=sorted(set(inp['aura']),key=lambda b:-b.bit_count());out=[]
    for reg,side,refl,refp in itertools.product((1,2),(0,1),(0,1),(0,1)):
      pg={bit:g for r,bit,s,g in pf_groups(refl,(reg,),True) if s==side}
      groups=np.array([[lanes(g|pg[i if refp else 7-i]) for i,g in enumerate(cells)] for _,_,cells in CAND],dtype=np.uint64)
      for px in range(20,141):
        ok=np.ones(len(CAND),dtype=bool)
        for b in rows:
            t=target(px,b);a=np.array(lanes(t),dtype=np.uint64);valid=np.all((groups&~a)==0,axis=2);p=np.bitwise_or.reduce(np.where(valid[:,:,None],groups,np.uint64(0)),axis=1);ok &= np.all(p==a,axis=1)
            if not ok.any():break
        if ok.any():
            for j in np.flatnonzero(ok):out.append(dict(px=px,reg=reg,half=side,reflection=refl,refp=refp,mode=CAND[j][0],anchor=CAND[j][1]))
    return out

def contact(native,regression,out):
    z=zipfile.ZipFile(native);b=z.read(BASE+'bank2.bin');q=zipfile.ZipFile(regression)
    mins=[list(b[0xcd7:0xcd7+234]),list(b[0xeab:0xeab+234])]
    maxs=[list(b[0xdc1:0xdc1+234]),list(b[0x4a2:0x4a2+117])+list(b[0x7c0:0x7c0+117])]
    (out/'contact_tables.json').write_text(json.dumps({'min':mins,'max_exclusive':maxs,'anchors':['FCD7','FDC1','FEAB','F4A2/F7C0']},indent=2)+'\n')
    def hit(kind,face,py,dx,dy,phase):
        ax=80+dx;ay=py+dy
        xx=((80-ax-6 if face else ax-80)&255)^128
        yy=(((ay+1)&254)-py+34)&255
        if yy>=71:return False
        i=92+yy+(71 if not((face>>3)^phase)&1 else 0)
        return mins[kind][i]<=xx<maxs[kind][i]
    stats=[]
    for kind,face,py in itertools.product(range(2),(0,8),(88,89)):
        cnt=collections.Counter()
        for dx in range(-64,65):
         for dy in range(-48,49):
            p0,p1=(hit(kind,face,py,dx,dy,p) for p in (0,1));cnt['n']+=1;cnt['phase0']+=p0;cnt['phase1']+=p1;cnt['both']+=p0 and p1;cnt['union']+=p0 or p1;cnt['phase_exclusive']+=p0!=p1
        stats.append(dict(kind=['knight','ranger'][kind],face=face,py=py,**cnt))
    # Actual directed BASE records; overlay the optimistic mathematical coverage
    # against archived actor masks using the original fixture coordinate transform.
    g=json.loads(q.read('evidence/geometry/BASE/geometry.json'));art=json.loads(q.read('evidence/geometry/BASE/isolated-actor-masks.json'))
    rs=list(csv.DictReader((out/'candidate_rows.csv').open()));cnt=collections.defaultdict(collections.Counter)
    for r in g['rows']:
        if r['l']!=3 or r['world'] not in (1,2):continue
        w=r['world'];x=80+r['dx'];y=88+r['dy'];face=8 if r['dx']>=0 else 0
        m=art[str((r['slot'],face,y&1,'neutral'))];yy=((y+1)&254)+22;xx=x-3
        actor={yy+i:sum(1<<(xx+j) for j,a in enumerate(row) if a and 0<=xx+j<160) for i,row in enumerate(m)}
        for fam,_,_ in FAMILIES:
            relevant=[a for a in rs if a['world']==str(w) and a['px']=='80' and a['family']==fam]
            ov=sum((int(a['covered'],16)&actor.get(int(a['y']),0)).bit_count() for a in relevant)
            c=cnt[(w,fam)];c['n']+=1;c['old_hit']+=r['hit'];c['old_hit_no_model_overlap']+=r['hit'] and ov==0;c['old_miss_model_overlap']+=(not r['hit']) and ov>0
    return stats,[dict(world=w,family=f,**c) for (w,f),c in cnt.items()]

def quality(out):
    rs=list(csv.DictReader((out/'candidate_rows.csv').open()));group=collections.defaultdict(list);ret=[]
    for r in rs:group[(int(r['world']),int(r['px']),r['family'])].append(r)
    def peri(ms):
        # 4-neighbour perimeter; each on/off edge contributes once.
        horizontal=sum((m^(m<<1)).bit_count() for m in ms)
        vertical=sum((a^b).bit_count() for a,b in zip([0]+ms,ms+[0]));return horizontal+vertical
    for (w,px,fam),rows in group.items():
        c=px-2;l=r=paired=total=targetn=miss_ext=0;tm=[];cm=[]
        for row in rows:
            t=int(row['target'],16);m=int(row['covered'],16);tm.append(t);cm.append(m);total+=m.bit_count();targetn+=t.bit_count();l+=(m&((1<<c)-1)).bit_count();r+=(m>>c).bit_count()
            for x in range(max(0,c-28),c):
                xr=2*c-1-x
                if xr<160 and (m>>x&1) and (m>>xr&1):paired+=2
            if t:
                lo,hi=span(t);miss_ext+=not(m>>lo&1 and m>>hi&1)
        ret.append(dict(world=w,px=px,family=fam,target=targetn,covered=total,left=l,right=r,paired_pixels=paired,rows_missing_extent=miss_ext,target_perimeter=peri(tm),covered_perimeter=peri(cm)))
    return ret

def schedules(out):
    # Instruction ledger transcribed from exact DASM listing, CPU cycles from WSYNC release.
    # Page extras are conservative per path, not assumed physically independent maxima.
    rows=[]
    def add(name,nom,extra,sites,notes):rows.append(dict(path=name,nominal=nom,conservative=nom+extra,slack=76-nom-extra,sites=sites,notes=notes))
    add('PairFirst normal P0 active',58,2,'F12E-F163 -> F169','WorldPF and hypothetical PF2 indexed loads +1 each; FDA8+51 no crossing')
    add('PairFirst normal P0 blank',48,2,'F12E-F168 -> F169','same pointer bound')
    add('PairColor A7 active',61,0,'F140-F163 -> F169','COLUPF clock69; PF1 clear84; PF2 clear93')
    add('PairColor A2 active',63,0,'F148-F163 -> F169','COLUPF clock75; PF1 clear90; PF2 clear99')
    add('PairColor A7 blank',51,0,'F140-F168 -> F169','unchanged sentinel branch')
    add('PairColor A2 blank',53,0,'F148-F168 -> F169','unchanged sentinel branch')
    add('PairSecond both active',73,2,'F16B-F19A -> F12C','M1 and P1 indirect indexed +1 each; L3 P0 same page; branch same page')
    add('PairSecond P1 blank P0 active',68,1,'F16B-F19A -> F12C','M1 page crossing')
    add('PairSecond P1 active P0 blank',66,2,'F16B-F1A2 -> F12C','M1/P1 page crossings')
    add('PairSecond both blank',61,1,'F16B-F1A2 -> F12C','M1 crossing')
    add('Switch entry d=0',59,1,'F16B-F186 -> FF61-FF73','delay0; arrow +1')
    add('Switch entry d=1..3',74,1,'F16B-F186 -> FF61-FF73','59+5*d; planner absolute x90..149 -> d0..3')
    add('Switch entry fine-only',58,1,'F16B-F186 -> FF61-FF73','negative $80 delay; no RESP1')
    add('Switch handoff first line',71,2,'FF75-FFA2','HMOVE c3, GRP0 c6, PF1 c18/19, PF2 c26..28; planner rejects sentinels and two P0 rows')
    add('Switch second line tint path P0 active',68,1,'FFA4-FFAD/FEEC -> F18C','extra tint; arrow crossing')
    add('Switch second line world path P0 active',74,1,'FFA4-FFAD/FEEC -> F18C','world fallback; arrow crossing; normal L3 gfx same page')
    add('Second hot + one unconditional STA',76,2,'hypothesis','fails worst-case; excludes new load')
    add('Second hot + independent PF load/store',81,3,'hypothesis','one extra 5/6+3; prior PF2 fail pattern')
    add('Second hot guarded prebias P0',63,3,'hypothesis','replace TXA SEC SBC CMP BCS TAY LDA AND by TXA TAY LDA AND; +M1/P1/P0 crossing')
    add('Second prebias + two dynamic PF writes',79,5,'hypothesis','two 5/6+3 reads/writes; ignores extra index setup')
    add('Second prebias + one dynamic + one zero PF',76,4,'hypothesis','8+5; ignores extra index setup')
    add('Second prebias + shared GRP0 store + zero clear',71,3,'hypothesis','3+5; fixed local shared-mask witness only; no timing proof')
    # Explicit bounded sequence feasibility for local X50 witness: P0+PF2 shared mask.
    # Use old PF1 path, P1 delayed-latch update; the clear is before GRP1 on second row via LDY#0/STY PF2.
    # Store clocks from instruction completion, effective PF bits delay2, sample every four clocks.
    # P0 next-row computation may use padded guard; page costs are enumerated.
    sched=[]
    for refl in (0,1):
     for arrow,p1,p0,world in itertools.product((0,1),repeat=4):
        # first row: prefix23+world, prebiased prep14+p0, TAY,LDA#0,STA PF2,TYA,JMP,WSYNC.
        # clear at 44+world+p0 before padding; second row prefix18+arrow, P1 prep25+p1,
        # LDY#0,STY PF2,STA GRP1,prebiased P0 prep14+p0,BNE,WSYNC.
        fbase=44+world+p0;sbase=48+arrow+p1
        def window(c):
            # Worst nonzero bit6 and bit0 set. Last left sample x72 =>140; first right
            # reflected x84 =>152, repeated x128=>196. Strictly after last, before first.
            return 140<3*c+2<(152 if refl else 196)
        feasible=[]
        for fpad,spad in itertools.product((0,2,3,4,5,6,7,8),repeat=2):
            fclear=fbase+fpad;sclear=sbase+spad
            ftotal=fclear+2+3+3 # TYA,JMP,WSYNC
            stotal=sclear+3+14+p0+3+3 # GRP1, guarded P0, branch, WSYNC
            if window(fclear) and window(sclear) and ftotal<=76 and stotal<=76:feasible.append((fpad,spad,fclear,sclear,ftotal,stotal))
        sched.append(dict(reflection=refl,arrow_cross=arrow,p1_cross=p1,p0_cross=p0,world_cross=world,possible=bool(feasible),witness=str(min(feasible) if feasible else None)))
    return rows,sched

def main():
    ap=argparse.ArgumentParser();ap.add_argument('native');ap.add_argument('regression');ap.add_argument('--out',default='results');a=ap.parse_args();out=Path(a.out);inp=json.loads((out/'inputs.json').read_text())
    tol=robust_extent(inp);write_csv(out/'extent_tolerance.csv',tol);print('TOL',tol,flush=True)
    fixed=fixed_extent(inp);write_csv(out/'fixed_extent.csv',fixed);print('FIXED',[(m,f,sum(x['anchors']>0 for x in fixed if x['margin']==m and x['family']==f),sum(1 for x in fixed if x['margin']==m and x['family']==f)) for m in (0,3) for f in sorted(set(x['family'] for x in fixed))],flush=True)
    sb=shared_sweep(inp);write_csv(out/'shared_sweep.csv',sb);print('SHARED',len(sb),sorted(set(x['px'] for x in sb)),flush=True)
    c,ov=contact(a.native,a.regression,out);write_csv(out/'phase_contact.csv',c);write_csv(out/'contact_overlay.csv',ov);print('CONTACT',c,ov,flush=True)
    q=quality(out);write_csv(out/'quality.csv',q)
    ledger,s=schedules(out);write_csv(out/'cycle_paths.csv',ledger);write_csv(out/'local_schedule.csv',s);print('LOCAL SCHEDULE',[(i,sum(x['possible'] for x in s if x['reflection']==i)) for i in (0,1)],flush=True)
    print('DONE SOURCE_ONLY',flush=True)
if __name__=='__main__':main()
