"""Directed raster arbitration fixtures. All RAM injections are synthetic."""
from pathlib import Path
import itertools
import numpy as np
from PIL import Image
exec(Path(__file__).with_name('fixture_frontend.py').read_text())
bank=raw[0x3000:]
offsets=(0x7a8,0x7b9,0x7ca,0x80e,0x7db,0x7ec,0x7fd)
masks={(pose,parity):np.repeat(np.unpackbits(np.frombuffer(bank[addr:addr+16],np.uint8))                        .reshape(16,8)[15-parity::-2],2,axis=0).astype(bool)
       for pose,addr in enumerate(offsets) for parity in (0,1)}
gold=[84,194,234]; blue=[251,194,121]; green=[60,151,61]
def details(im, x,y, pose, face, color, ranger=False):
    yy=((y+1)&254)+22
    pattern=masks[pose,y&1 if ranger else 0]
    if face: pattern=pattern[:,::-1]
    obs=np.all(im[yy:yy+16,x-3:x+5,:3]==color,axis=2)
    return int(np.count_nonzero(obs&pattern)),int(np.count_nonzero(obs&~pattern)),int(pattern.sum())
def good(result):return result[0]==result[2] and result[1]==0
def prime(level,stage,x1,y1,x2,y2,px,py,kind,parity):
    top=0 if kind!='reverse' else 1
    w=40 if kind not in ('arrow','halo') else 0
    q1=(x1,y1,w,0,110,9,8)
    q2=(x2,y2,w,0,110,9,8)
    if top: q1,q2=q2,q1
    r=(124,87,0,0,220,9 if kind=='triple' else 0)
    wr(0x80,px,py,level)
    wr(0x9c,0)
    wr(0x9e,6 if kind=='halo' else 0,0)
    wr(0xa1,0,0,1 if kind=='arrow' else 0,0,8)
    wr(0xb8,70,126)
    wr(0xaa,stage,1,3)
    wr(0xb3,90)
    wr(0xd0,*q1)
    wr(0xd7,*q2)
    wr(0xde,*r)
    wr(0xe4,top)
    wr(0xe8,(170-y1)&254)
    wr(0xaf,x1,w,0)
    pointer=(0,0xfa00,0xfa60,0xfac0,0xfb20,0xfb80,0xfbe0,0xfc40,0xfca0)[stage]
    wr(0xec,pointer&255,pointer>>8)
    if kind=='halo': wr(0x8d,parity)
    return top
cases=[]
for x,dy,parity in itertools.product((89,90,94,105,119,120,134,135,143,149,150),(18,20,22,24,26,34,60),(0,1)):
    cases.append((2,1,63,53+parity,x,53+parity+dy,28,149,'reverse' if parity else 'normal',parity,8))
for stage in range(1,9):
    cases.append((2,stage,61,52,121,110,40,148,'normal',0,8))
for level,kind in itertools.product((1,2,3),('arrow','halo','triple','p0-overlap')):
    args=(level,1,62,52,94,52 if kind=='triple' else 110,28,100 if kind=='p0-overlap' else 148,kind,0,120)
    cases.append(args)
outcomes=[]
for ix,case in enumerate(cases):
    level,stage,x1,y1,x2,y2,px,py,kind,parity,n=case
    boot(level,True)
    result=[]
    for i in range(n+5):
        prime(level,stage,x1,y1,x2,y2,px,py,kind,i%2)
        tick()
        if i<5:
            continue
        im=np.frombuffer(last,np.uint8).reshape(228,160,4)
        w=kind not in ('halo','arrow')
        ps=[1 if w else (3 if (2*x-((170-y)&254))&8 else 0) for x,y in ((x1,y1),(x2,y2))]
        first=details(im,x1,y1,ps[0],True,gold if w else blue)
        second=details(im,x2,y2,ps[1],True,gold if w else blue)
        ranger=details(im,124,87,4,True,green,True) if kind=='triple' else (0,0,1)
        result.append((good(first),good(second),good(ranger)))
        if n==120 and i in (5,6,7):
            Image.frombytes('RGB',(160,228),last,'raw','BGRX').save(out/f'{kind}-{level}-{i}.png')
        if good(first) and good(second) and (good(ranger) or kind!='triple') and not (out/f'fixture-{ix}.png').exists() and n==120:
            Image.frombytes('RGB',(160,228),last,'raw','BGRX').save(out/f'fixture-{ix}.png')
    outcomes.append(dict(level=level,stage=stage,x1=x1,y1=y1,x2=x2,y2=y2,py=py,kind=kind,n=n,
        first=sum(a for a,b,r in result),second=sum(b for a,b,r in result),ranger=sum(r for a,b,r in result),
        pair=sum(a and b for a,b,r in result),triple=sum(a and b and r for a,b,r in result)))
(out/'matrix.json').write_text(json.dumps(outcomes,indent=2))
print({k:sum(r[k] for r in outcomes) for k in ('n','first','second','pair','ranger','triple')})
pcm.close()
