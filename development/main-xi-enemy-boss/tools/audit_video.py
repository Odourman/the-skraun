from pathlib import Path
import subprocess,sys,gzip,json,hashlib,collections as C
import numpy as np
from front import start
c,r,t,o=map(Path,sys.argv[1:]); refs=json.load(gzip.open(o/'frames.json.gz','rt'))
w=o/'audit-native';w.mkdir(exist_ok=True)
m=start(c,r,w);m.pcm()
ff=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-i',str(o/'GAMEPLAY.mp4'),'-an','-vf','scale=160:228:flags=neighbor','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
mx=0;worst=None;errors=0;max_bad=0
for j,k in enumerate(t.read_bytes()):
 a=m.tick(k);z=m.raw()
 native=[j,k,a.hex(),hashlib.sha256(z).hexdigest(),m.raster[-1],m.samples()]
 assert native==refs[j],(j,'record and independent replay')
 decoded=ff.stdout.read(160*228*3); assert len(decoded)==160*228*3,(j,'decode')
 dv=np.frombuffer(decoded,'u1').reshape((-1,3))
 px=np.frombuffer(z,'u1').reshape((-1,4))[:,:3][:,::-1]
 d=np.abs(dv.astype(np.int16)-px)
 mean=float(d.mean())
 if mean>mx:mx=mean;worst=j
 max_bad=max(max_bad,int((d.max(axis=1)>40).sum()))
 errors+=mean>6
assert not ff.stdout.read(1) and ff.wait()==0
m.close()
assert (w/'audio.wav').read_bytes()==(o/'audio.wav').read_bytes()
result=dict(frames=j+1,hash_bound_source_frame_ram_input_timing_exact=True,raw_pcm_replay_identical=True,max_mean_absolute_rgb_error=mx,worst_frame=worst,max_pixels_per_frame_over_40=max_bad,frames_over_mean_6=errors)
print(json.dumps(result,indent=2))
assert not errors
