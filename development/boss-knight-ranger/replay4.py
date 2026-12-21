from pathlib import Path
import sys, json, hashlib
from front import start
core,tape,rom,od=map(lambda s:Path(s).resolve(),sys.argv[1:])
od.mkdir(exist_ok=True,parents=True)
m=start(core,rom,od);m.pcm()
rows=[]
for j,k in enumerate(tape.read_bytes()):
 r=m.tick((k&~12)|((k&4)<<1)|((k&8)>>1))
 z=m.raw()
 assert j==0 or m.raster[-1]==262,(j,m.raster[-1])
 rows.append((r.hex(),hashlib.sha256(z).hexdigest()))
m.close()
(od/'trace.json').write_text(json.dumps(rows))
print(od,len(rows),hashlib.sha256((od/'audio.wav').read_bytes()).hexdigest())
