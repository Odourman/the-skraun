"""Directed Stella A/B for exact 8x16 B2 masks and occupied arrow rows."""
from pathlib import Path
import json
import re
import sys
import itertools
from collections import Counter
import numpy as np
from PIL import Image

exec(Path(__file__).with_name('fixture_frontend.py').read_text())
asm=(Path(__file__).resolve().parents[2]/'experiments/fullgame1_arrow_halo_20261125/bank3.asm').read_text()
masks={}
for label in ['K1NeutralBytes','K1WalkBBytes','K1WarningBytes','K1StrikeBytes']:
    line=asm.split(label+':',1)[1].split('dc.b',1)[1].splitlines()[0]
    rows=[int(x,16) for x in re.findall(r'\$([a-fA-F0-9]{2})',line)][:16]
    masks[label]=np.array([[(v>>(7-j))&1 for j in range(8)] for v in rows[15::-2] for _ in range(2)],bool)
colors={'neutral':[121,194,251],'warn':[234,194,84],'strike':[194,61,60]}
def pixels(image,state,slot):
    a=80+7*slot
    x,y,w,t,rest,hp,face=state[a:a+7]
    bottom=(170-y)&254
    yy=170-bottom+22
    if w:
        label='K1WarningBytes'; color=colors['warn']
    elif t:
        label='K1StrikeBytes'; color=colors['strike']
    else:
        face=8 if x>=state[0] else 0
        label='K1WalkBBytes' if (2*x-bottom)&8 else 'K1NeutralBytes'
        color=colors['neutral']
    if not hp or not 3<=x<155 or yy+16>228:
        return None
    expected=masks[label]
    if face:
        expected=expected[:,::-1]
    observed=np.all(image[yy:yy+16,x-3:x+5,:3]==color[::-1],axis=2)
    good=int((observed&expected).sum())
    wrong=int((observed&~expected).sum())
    return {'class':'full' if good==int(expected.sum()) and not wrong else 'partial' if good>=8 else 'absent',
            'correct_pixels':good,'stray_pixels':wrong,'expected_pixels':int(expected.sum()), 'pose':label}

def save_frame(key,bgra):
    im=Image.frombytes('RGB',tuple(geometry),bgra,'raw','BGRX')
    im.save(out/f'{key}.png')

scenes=[]
for level,pose,offset,arrow in itertools.product((1,2,3),('neutral','warning','opposite','strike'),(-1,0,1,18),(False,True)):
    boot(level,True,single=True)
    wr(0x80,28,143,level)
    wr(0x9e,0,0)
    wr(0x83,255)
    wr(0x8d,2)
    wr(0x9c,0)
    wr(0xaa,1,1,3)
    wr(0xb3,90)
    w=40 if pose in ('warning','opposite') else 0
    t=20 if pose=='strike' else 0
    wr(0xd0,62,88,w,t,110,9,8)
    wr(0xd7,94,88+offset,w,t,110,9,0 if pose=='opposite' else 8)
    wr(0xde,120,143,24,0,200,1)
    if arrow:
        wr(0xa1,0,0,1,0)
        wr(0xb2,0)
        wr(0xb8,70,62)
    else:
        wr(0xa3,0,0)
    rows=[]
    for frame_index in range(21):
        prior=mem()
        after=tick()
        if frame_index<3:
            continue
        im=np.frombuffer(last,np.uint8).reshape(228,160,4)
        scores=[pixels(im,prior,k) for k in (0,1)]
        # Arrow has a fixed separate Y band in this fixture. Count contiguous
        # horizontal islands in its expected physical corridor, not every colored pixel.
        arrow_x,arrow_y=prior[56:58]
        allowed=np.array([colors['neutral'],colors['warn'],colors['strike'],[61,151,60]],np.uint8)
        band=im[arrow_y+18:arrow_y+29, max(0,arrow_x-10):min(160,arrow_x+75),:3][:,:,::-1]
        xs=np.where(np.any(np.all(band[:,:,None,:]==allowed[None,None,:,:],axis=3),axis=(0,2)))[0]
        clusters=(1+int(np.sum(np.diff(xs)>1))) if len(xs) else 0
        key=f'L{level}_{pose}_{offset}_{int(arrow)}'
        if frame_index==8 or (clusters>1 and not (out/f'{key}-arrow.png').exists()):
            save_frame((key if frame_index==8 else f'{key}-arrow'),last)
        if level==2 and pose=='warning' and offset==-1 and not arrow:
            (out/f'compare-{frame_index:02}.bgra').write_bytes(last)
        rows.append(dict(frame=frame_index,knights=scores,arrow_clusters=clusters,arrow_x=arrow_x,arrow_y=arrow_y,
                         slot=int(prior[100]),state=prior.hex(),frame_hash=__import__('hashlib').sha256(last).hexdigest()))
    scenes.append(dict(level=level,pose=pose,offset=offset,arrow=arrow,rows=rows))
(out/'pair-fixtures.json').write_text(json.dumps(scenes))
counts=Counter()
for scene in scenes:
    for frame in scene['rows']:
        a,b=[x['class'] if x else 'absent' for x in frame['knights']]
        counts['frames']+=1
        counts['both_full']+=(a==b=='full')
        counts['K1_'+a]+=1
        counts['K2_'+b]+=1
        if scene['arrow']:
            counts['arrow_more_than_one_cluster']+=frame['arrow_clusters']>1
print(json.dumps(counts))
pcm.close()
