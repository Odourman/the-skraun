"""Measure colored actor pixels in directed, spatially separated Stella scenes."""
from pathlib import Path
from PIL import Image
import collections,json,sys
ROOT=Path(sys.argv[1])
KNIGHT={(121,194,251),(234,194,84),(194,61,60)}
RANGER={(61,151,60),(121,194,251),(194,61,60),(234,194,84)}
def load(root,scene,i):
    return Image.frombytes('RGB',scene['geometry'],(root/scene['name']/f'{i:02}.bgra').read_bytes(),'raw','BGRX')
def rows(image,x,y,colors):
    return [sum(image.getpixel((cx,cy)) in colors for cx in range(max(0,x-6),min(image.width,x+7)))
            for cy in range(max(0,y+18),min(image.height,y+43))]
def gap(flags):
    longest=run=0
    for flag in flags:
        run=0 if flag else run+1
        longest=max(longest,run)
    return longest
results={}
for v in ("control","candidate"):
 p=ROOT/v
 data=json.loads((p/'EXTENDED.json').read_text())
 result=collections.defaultdict(list)
 for scene in data:
    kind=scene['case']
    if kind=="visor":
        im=load(p,scene,3)
        r=rows(im,scene['x'],scene['y'],KNIGHT)
        mask=[n for n in zip(range(scene['y']+18,scene['y']+43),r) if n[1]]
        shape=tuple(n for y,n in mask)
        result[kind].append(dict(name=scene["name"],length=len(shape),head=shape[:6],
            fg=sum(shape),top=mask[0][0] if mask else None,y=scene["y"],slot=scene["slot"],
            facing=scene["facing"],pose=scene["pose"]))
    elif kind=="fairness":
        seen=[[] for _ in range(3)]
        observations=[[] for _ in range(3)]
        for idx in range(1,len(scene['rows'])):
            last=scene['rows'][idx-1]
            im=load(p,scene,idx)
            for actor,(x,y,colors) in enumerate(((last['k1'][0],last['k1'][1],KNIGHT),
                                               (last['k2'][0],last['k2'][1],KNIGHT),(138,88-scene["offset"],RANGER))):
                # Count only the selected physical strip with plausible P1
                # height and area. The post-overscan slot is one sample early.
                r=rows(im,x,y,colors)
                is_visible=(last['slot']==actor and 8<=sum(n>0 for n in r)<=20 and 24<=sum(r)<=112)
                seen[actor].append(is_visible)
                if is_visible:
                    observations[actor].append([idx,sum(r),sum(n>0 for n in r)])
        result[kind].append(dict(name=scene['name'],visible=[sum(f) for f in seen],
            longest_gap=[gap(f) for f in seen],observations=observations))
    elif kind in ('ranger','lethal','wall','edge'):
        result[kind].append(dict(name=scene['name'],k1_path=[r['k1'][:2] for r in scene['rows']],
                                 k1_hp=[r['k1'][5] for r in scene['rows']],r=[r['r'] for r in scene['rows']]))
 results[v]=result
print(json.dumps(results,indent=2))
