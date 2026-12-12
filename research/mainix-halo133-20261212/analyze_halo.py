#!/usr/bin/env python3
"""Issue 133 bounded SOURCE_ONLY geometry, archive and schedule analysis.
Python 3 + numpy>=2.0 + Pillow. No assembly/emulator. Run:
  python analyze_halo.py NATIVE.zip REGRESSION_GEOMETRY_TRACE.zip SOURCE_AND_TESTS.zip --out results
  python analyze_halo.py --inputs inputs.json --out results  # geometry replay only
Actual binary/trace files remain in their frozen input archives.
"""
import argparse, csv, hashlib, io, json, itertools, collections, functools, re, struct, zipfile
from pathlib import Path
import numpy as np
from PIL import Image

EXPECTED='a9f33c90fb56089353e32a67c2eb39a774a5d97f5ed4a2c226762572fc60631c'
BASE='build/arrow_halo_romdev4/'
MASK=(1<<160)-1
MODES=[(1,(0,)),(1,(0,16)),(1,(0,32)),(1,(0,16,32)),(1,(0,64)),(2,(0,)),(1,(0,32,64)),(4,(0,))]
GOLD={(234,194,84),(205,155,62),(220,176,73)}
def sha(b): return hashlib.sha256(b).hexdigest()
def git_blob(b): return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def cell(x,w=4,wrap=False):
    return sum(1<<((x+j)%160) for j in range(w) if wrap or 0<=x+j<160)
def maskhex(m):return f'{m:040x}'
def span(m):return (m&-m).bit_length()-1,m.bit_length()-1

def pf_groups(refl, regs=(0,1,2), independent=False):
    groups=[]
    for i in range(20):
        reg=0 if i<4 else 1 if i<12 else 2
        if reg not in regs:continue
        bit=i+4 if reg==0 else 11-i if reg==1 else i-12
        left=cell(4*i);right=cell(156-4*i if refl else 80+4*i)
        if independent:groups.extend(((reg,bit,0,left),(reg,bit,1,right)))
        else:groups.append((reg,bit,2,left|right))
    return groups

def pf1_mask(b,refl):return sum(m for reg,bit,side,m in pf_groups(refl,(1,)) if b>>bit&1)

def target(px,b):
    # Native centre seam at px-2, not px; whole-nibble edge clipping follows ClipAura.
    c=px-2
    li=min(3,(33-px)//4) if px<34 else 0
    ri=min(3,(px-131)//4) if px>130 else 0
    # left mask index for px<34 is (34-px-1)//4, right (px-130-1)//4
    left=b& (0x7f>>li);right=b&(0x7f>>ri)
    return sum(cell(c-4*(i+1)) for i in range(7) if left>>i&1)|sum(cell(c+4*i) for i in range(7) if right>>i&1)

def legal(px,py,rects):
    return all(px+16<a or px-16>=b or py+15<c or py-15>=d for a,b,c,d in rects)

def wall_at(inp,w,y):
    if not 22<=y<=205:return 0,False
    x=206-(y&~1);i=inp['index'][x]
    if i>=128:return 0,True
    return pf1_mask(inp['maps'][w-1][i],w&1),False

def native_inputs(native,regression,source):
    z=zipfile.ZipFile(native); q=zipfile.ZipFile(regression); s=zipfile.ZipFile(source)
    for f in (z,q,s):assert f.testzip() is None
    banks=[z.read(BASE+f'bank{i}.bin') for i in range(4)]
    rom=z.read(BASE+'THE_SKRAUN_FULLGAME1_ARROW_HALO_F6_NTSC.bin')
    assert b''.join(banks)==rom and len(rom)==16384 and sha(rom)==EXPECTED
    b0,_,_,b3=banks
    maps=[list(b3[0xa00+i*96:0xa00+(i+1)*96]) for i in range(8)]
    rects=[[list(b0[0x9f1+16*i+j:0x9f1+16*i+j+4]) for j in range(0,16,4)] for i in range(8)]
    inp={'rom_sha256':sha(rom),'native_zip_sha256':sha(Path(native).read_bytes()),'trace_zip_sha256':sha(Path(regression).read_bytes()),'source_zip_sha256':sha(Path(source).read_bytes()),'bank_sha256':[sha(b) for b in banks], 'source_git_blobs':[git_blob(s.read(f'base/source/bank{i}.asm')) for i in range(4)],'aura':list(b3[0xda8:0xddc]),'index':list(b3[0x820:0x820+193]),'maps':maps,'rects':rects}
    assert len(inp['aura'])==52 and sum(x.bit_count()*4 for x in inp['aura'])==732
    # Recount source/trace manifests exactly (relative ZIP entry names).
    for name,f in [('trace_manifest',q),('source_manifest',s)]:
        n=0
        for line in f.read('MANIFEST.sha256').decode().splitlines():
            h,p=line.split(maxsplit=1);p=p.lstrip('*');assert sha(f.read(p))==h,(name,p);n+=1
        inp[name]=n
    # Native gold mask oracle, actual captured centre and edge phases, not emulator invocation.
    imgchecks=[]
    for px,suffix in [(80,''),(20,'-x20'),(140,'-x140')]:
        merged=[0]*228
        for phase in (0,1):
            path=f'evidence/geometry/BASE/aura-L3-phase{phase}{suffix}.png'
            im=Image.open(io.BytesIO(q.read(path))).convert('RGB');assert im.size==(160,228)
            masks=[sum(1<<x for x in range(160) if im.getpixel((x,y)) in GOLD) if 24<=y<206 else 0 for y in range(228)]
            for i,m in enumerate(masks):merged[i]|=m
            imgchecks.append({'px':px,'phase':phase,'pixels':sum(m.bit_count() for m in masks),'file':path,'sha256':sha(q.read(path))})
        predicted=[target(px,inp['aura'][51-(y-93)]) if 93<=y<=144 else 0 for y in range(228)]
        differences=sum((a^b).bit_count() for a,b in zip(merged,predicted))
        assert differences==0,(px,differences)
        imgchecks.append({'px':px,'union_pixels':sum(m.bit_count() for m in merged),'xor_prediction':differences})
    inp['native_mask_checks']=imgchecks
    # Compare physical obstacle pixels at centre (world1 screenshot, gold disjoint in this fixture).
    im=Image.open(io.BytesIO(q.read('evidence/geometry/BASE/aura-L3-phase0.png'))).convert('RGB')
    actual=[sum(1<<x for x in range(160) if im.getpixel((x,y))==(61,151,60)) for y in range(22,206)]
    diff=sum((m^wall_at(inp,1,y)[0]).bit_count() for y,m in enumerate(actual,22))
    inp['world1_green_mask_xor']=diff
    # The original archived logger has 4 little-endian uint64 fields; event kind=3 TIA write.
    # word2: bank upper32, PC lower32; word3: scanline upper16, reg bits32..37,
    # colorclock bits8..15, value low8. Check against known f627 TIA counts.
    led=[]; trace_counts=[]
    names={'f12c':'WSYNC1','f12e':'GRP0_1','f137':'PF1_normal','f13b':'ENABL_normal','f14d':'COLUPF_sentinel','f151':'PF1_sentinel','f153':'ENABL_sentinel','f169':'WSYNC2','f16b':'GRP0_2','f172':'ENAM1','f18a':'GRP1','ff73':'WSYNC_switch','ff75':'HMOVE_switch','ff77':'GRP0_switch','ff7e':'PF1_switch','ff82':'ENABL_switch','ffa2':'WSYNC_switch2','ffa4':'GRP0_switch2','ffab':'ENAM1_switch2'}
    for var in ['BASE','D3_dense56']:
        for f in [626,627,628]:
            raw=q.read(f'evidence/trace-{var}/{f}.bus'); assert len(raw)%32==0
            cnt=collections.Counter(); by=collections.defaultdict(list)
            for ts,k,pc,packed in struct.iter_unpack('<4Q',raw):
                if k&0xffffffff!=3:continue
                bank=pc>>32; p=pc&0xffff; reg=(packed>>32)&63; clock=(packed>>8)&255
                cnt[reg]+=1
                if bank==3 and f'{p:04x}' in names:by[p].append(clock)
            trace_counts.append({'variant':var,'frame':f,'records':len(raw)//32,'tia_writes':sum(cnt.values()),'enam0':cnt[29],'wsync':cnt[2]})
            if var=='BASE':
                for pc,clocks in sorted(by.items()):led.append({'frame':f,'pc':f'{pc:04X}','operation':names[f'{pc:04x}'],'writes':len(clocks),'clock_min':min(clocks),'clock_max':max(clocks)})
    assert next(t for t in trace_counts if t['variant']=='BASE' and t['frame']==627)['tia_writes']==850
    inp['trace_counts']=trace_counts;inp['trace_ledger']=led
    # Actual directed geometry and visibility archive summaries, not new execution.
    inp['geometry_counts']={v:json.loads(q.read(f'evidence/geometry/{v}/geometry.json'))['counts'] for v in ['BASE','A2_quad32','B2_medium40','C2_wide72','D2_hybrid56','D3_dense56']}
    return inp

# P0 bit cell groups with physical anchors, all NUSIZ modes, modulo 160 copies.
# All 256 bytes are represented implicitly: under a no-spill OR model,
# the maximum legal byte consists of every bit whose complete group is legal.
CAND=[(mode,x,tuple(sum(cell(x+o+i*w,w,True) for o in offs) for i in range(8))) for mode,(w,offs) in enumerate(MODES) for x in range(160)]
LOOK=[[] for _ in range(160)]
for j,(_,_,groups) in enumerate(CAND):
    for g in groups:
        m=g
        while m:
            bit=m&-m;LOOK[bit.bit_length()-1].append((j,g));m^=bit

def lanes(m):return [m&((1<<64)-1),(m>>64)&((1<<64)-1),m>>128]
CELLS=np.array([[lanes(g) for g in groups] for _,_,groups in CAND],dtype=np.uint64)

@functools.lru_cache(maxsize=256)
def p0_cover(allowed):
    a=np.array(lanes(allowed),dtype=np.uint64)
    valid=np.all((CELLS & ~a)==0,axis=2)
    union=np.bitwise_or.reduce(np.where(valid[:,:,None],CELLS,np.uint64(0)),axis=1)
    return union,valid

def p0_score(target_mask,allowed,pf):
    m,_=p0_cover(allowed)
    t=np.array(lanes(target_mask),dtype=np.uint64);p=np.array(lanes(pf),dtype=np.uint64)
    return np.bitwise_count((m|p)&t).sum(axis=1).astype(np.int32)

def pf_pair(groups,allowed0,allowed1):
    allowed=allowed0&allowed1; regbytes=[0]*6;m=0
    for reg,bit,side,g in groups:
        if g&~allowed==0:
            m|=g
            if side==2:regbytes[reg*2]|=1<<bit;regbytes[reg*2+1]|=1<<bit
            else:regbytes[reg*2+side]|=1<<bit
    return m,regbytes

FAMILIES=[('P0_only',(),False),('PF2_static',(2,),False),('PF12_static',(1,2),False),('PF012_static',(0,1,2),False),('PF2_independent',(2,),True),('PF12_independent',(1,2),True),('PF012_independent',(0,1,2),True)]

def search_case(inp,w,px,py,detail=False):
    top=py+5;bottom=top+51;refl=w&1
    rows={y:target(px,inp['aura'][51-(y-top)]) if top<=y<=bottom and 22<=y<=205 else 0 for y in range(top&~1,(bottom|1)+1)}
    walls={y:wall_at(inp,w,y) for y in rows}
    total=sum(t.bit_count() for t in rows.values());results=[];detailrows=[]
    for name,regs,ind in FAMILIES:
        groups=pf_groups(refl,regs,ind);scores=np.zeros(len(CAND),dtype=np.int32);pfrows={}
        for y in range(top&~1,(bottom|1)+1,2):
            t0,t1=rows[y],rows[y+1];w0,s0=walls[y];w1,s1=walls[y+1]
            # Sentinels must keep zero PF; allow wall pixels to absorb overlay optimistically.
            pf,bytes_=pf_pair(groups,t0|w0,t1|w1) if not(s0 or s1) else (0,[0]*6)
            pfrows[y]=(pf,bytes_);pfrows[y+1]=(pf,bytes_)
            scores+=p0_score(t0,t0|w0,pf|w0)+p0_score(t1,t1|w1,pf|w1)
        j=int(np.argmax(scores));quad=int(np.max(scores[7*160:8*160]));best=int(scores[j]);mode,anchor,cells=CAND[j]
        results.append({'world':w,'px':px,'py':py,'family':name,'target':total,'covered':best,'quad_covered':quad,'mode':mode,'anchor':anchor,'exact':best==total,'quad_exact':quad==total})
        if detail:
            for y,t in rows.items():
                wall,s=walls[y];pf,b=pfrows[y];allowed=t|wall
                p0=0;byte=0
                for i,g in enumerate(cells):
                    if not g&~allowed:p0|=g;byte|=1<<(7-i)
                vis=(p0|pf|wall)&t
                detailrows.append({'world':w,'px':px,'py':py,'family':name,'y':y,'p0mode':mode,'p0anchor':anchor,'GRP0':f'{byte:02x}','PF0L':f'{b[0]:02x}','PF0R':f'{b[1]:02x}','PF1L':f'{b[2]:02x}','PF1R':f'{b[3]:02x}','PF2L':f'{b[4]:02x}','PF2R':f'{b[5]:02x}','target':maskhex(t),'wall':maskhex(wall),'halo_pf':maskhex(pf),'p0':maskhex(p0),'covered':maskhex(vis),'missing':maskhex(t&~vis),'sentinel':s})
    return results,detailrows

@functools.lru_cache(maxsize=None)
def endpoint_possible(px,b,wall,refl,regs,ind):
    """Relaxation: arbitrary P0 anchor/mode on every row; fill any pixel
    inside the row's old outer span (not exact stripes), no spill beyond span
    except existing wall. Independent PF bits, no timing or color constraint.
    False is a necessary-condition counterexample even to simplified shapes.
    """
    t=target(px,b)
    if not t:return True
    lo,hi=span(t);a=cell(lo,hi-lo+1)|wall
    pf=wall
    for _,_,_,g in pf_groups(refl,regs,ind):
        if not g&~a:pf|=g
    ends=[x for x in (lo,hi) if not pf>>x&1]
    if not ends:return True
    x=ends[0]
    for j,g in LOOK[x]:
        if g&~a:continue
        if len(ends)==1 or any((h>>ends[1]&1) and not h&~a for h in CAND[j][2]):return True
    return False


def all_legal_extent(inp):
    """Every source-legal centre, all 8 worlds. Test maximal-width original
    rows only (b bit6); first failure per family. No full feasibility claim.
    """
    stats=[];witness=[];families=[('PF012_static',(0,1,2),False),('PF2_independent',(2,),True),('PF12_independent',(1,2),True),('PF012_independent',(0,1,2),True)]
    wide=[(i,b) for i,b in enumerate(reversed(inp['aura'])) if b&64]
    for w in range(1,9):
        cnt=collections.Counter();refl=w&1
        wm={y:wall_at(inp,w,y)[0] for y in range(22,206)}
        for px in range(20,141):
            for py in range(19,158):
                if not legal(px,py,inp['rects'][w-1]):continue
                cnt['legal']+=1
                for name,regs,ind in families:
                    for i,b in wide:
                        y=py+5+i
                        if y not in wm:continue
                        if not endpoint_possible(px,b,wm[y],refl,regs,ind):
                            cnt[name]+=1
                            if len(witness)<80 and not any(r['world']==w and r['family']==name for r in witness):
                                lo,hi=span(target(px,b));witness.append(dict(world=w,px=px,py=py,row=y,mask=f'{b:02x}',lo=lo,hi=hi,wall=maskhex(wm[y]),family=name))
                            break
        stats.append({'world':w,**{k:cnt[k] for k in ['legal']+[f[0] for f in families]}})
    return stats,witness


def shared_byte(inp):
    """Strong relaxation of the shared A store: same byte drives P0 and
    one independently decoded PF half. Both REFP0 values, all modes/anchors.
    Other PF half may be cleared for free; no map or timing claim.
    Blank-map witness y88, px20 (PF1), px50 (PF1 or PF2), px80 (PF2).
    """
    out=[]
    for px in [20,50,80,120,140]:
      for reg in [1,2]:
       for side in [0,1]:
        for refl in [0,1]:
         for refp in [0,1]:
            pg={bit:g for r,bit,s,g in pf_groups(refl,(reg,),True) if s==side}
            best=-1;bestj=None;ext_ok=0;exact=0;tot=0
            ts=[target(px,b) for b in inp['aura']];tot=sum(t.bit_count() for t in ts)
            groups=np.array([[lanes(g|pg[ i if refp else 7-i]) for i,g in enumerate(cells)] for _,_,cells in CAND],dtype=np.uint64)
            scores=np.zeros(len(CAND),dtype=np.int32);endsok=np.ones(len(CAND),dtype=bool)
            for t in ts:
                a=np.array(lanes(t),dtype=np.uint64);valid=np.all((groups&~a)==0,axis=2);p=np.bitwise_or.reduce(np.where(valid[:,:,None],groups,np.uint64(0)),axis=1);scores+=np.bitwise_count(p&a).sum(axis=1).astype(np.int32)
                lo,hi=span(t);env=np.array(lanes(cell(lo,hi-lo+1)),dtype=np.uint64);valid2=np.all((groups&~env)==0,axis=2);p2=np.bitwise_or.reduce(np.where(valid2[:,:,None],groups,np.uint64(0)),axis=1);end=np.array(lanes((1<<lo)|(1<<hi)),dtype=np.uint64);endsok &= np.all((p2&end)==end,axis=1)
            bestj=int(np.argmax(scores));best=int(scores[bestj]);out.append(dict(px=px,reg=reg,half=side,reflection=refl,refp=refp,target=tot,covered=best,exact_anchors=int(np.sum(scores==tot)),extent_anchors=int(endsok.sum()),best_mode=CAND[bestj][0],best_anchor=CAND[bestj][1]))
    return out


def write_csv(path,rows):
    if not rows:return
    with path.open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)

def run():
    ap=argparse.ArgumentParser();ap.add_argument('archives',nargs='*');ap.add_argument('--inputs');ap.add_argument('--out',default='results');ap.add_argument('--quick',action='store_true');args=ap.parse_args();out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    inp=json.loads(Path(args.inputs).read_text()) if args.inputs else native_inputs(*args.archives)
    (out/'inputs.json').write_text(json.dumps(inp,indent=2)+'\n')
    write_csv(out/'trace_ledger.csv',inp['trace_ledger']);write_csv(out/'trace_counts.csv',inp['trace_counts'])
    print('INPUTS',inp['source_git_blobs'],inp['source_manifest'],inp['trace_manifest'],inp['world1_green_mask_xor'],inp['native_mask_checks'],flush=True)
    # Centre band: all X, both row alignments, all worlds, source-legal centres.
    # Group worlds by identical actual wall/sentinel rows and reflection for reuse.
    result=[];detail=[]
    xs=[20,50,80,120,140] if args.quick else range(20,141)
    for px in xs:
      p0_cover.cache_clear();cache={}
      for py in (88,89):
       for w in range(1,9):
        if not legal(px,py,inp['rects'][w-1]):continue
        key=(py,w&1,tuple(wall_at(inp,w,y) for y in range((py+5)&~1,((py+56)|1)+1)))
        wantdetail=px in [20,50,80,120,140] and w in [1,2] and py==88
        if key in cache and not wantdetail: r=[dict(a,world=w) for a in cache[key]];d=[]
        else:r,d=search_case(inp,w,px,py,wantdetail);cache[key]=r
        result+=r;detail+=d
    write_csv(out/'search.csv',result);write_csv(out/'candidate_rows.csv',detail)
    summary=[]
    for name,_,_ in FAMILIES:
        rr=[r for r in result if r['family']==name];summary.append(dict(family=name,states=len(rr),exact=sum(r['exact'] for r in rr),quad_exact=sum(r['quad_exact'] for r in rr),mean_coverage=sum(r['covered'] for r in rr)/sum(r['target'] for r in rr),worst_coverage=min(r['covered']/r['target'] for r in rr)))
    write_csv(out/'search_summary.csv',summary);print('GEOMETRY',summary,flush=True)
    stats,witness=all_legal_extent(inp);write_csv(out/'all_legal_extent.csv',stats);write_csv(out/'witness.csv',witness);print('EXTENT',stats,flush=True)
    shared=shared_byte(inp);write_csv(out/'shared_byte.csv',shared);print('SHARED_BYTE',len(shared),sum(r['exact_anchors']>0 for r in shared),sum(r['extent_anchors']>0 for r in shared),flush=True)
    # Visualizations of best no-spill relaxed masks, not physical frames.
    for px in [20,50,80,120,140]:
        for w in [1,2]:
            names=[a[0] for a in FAMILIES];im=Image.new('RGB',(160*len(names),54),(12,14,18))
            rr=[r for r in detail if r['px']==px and r['world']==w]
            for k,name in enumerate(names):
                for r in [r for r in rr if r['family']==name]:
                    y=r['y']-92
                    for x in range(160):
                        b=1<<x;t=int(r['target'],16);c=int(r['covered'],16);wall=int(r['wall'],16)
                        color=(65,85,70) if wall&b else (12,14,18)
                        if t&b:color=(225,180,60) if c&b else (145,55,55)
                        im.putpixel((k*160+x,y),color)
            im.resize((im.width*2,im.height*2),Image.Resampling.NEAREST).save(out/f'model_w{w}_x{px}.png')
    print('DONE SOURCE_ONLY',flush=True)
if __name__=='__main__':run()
