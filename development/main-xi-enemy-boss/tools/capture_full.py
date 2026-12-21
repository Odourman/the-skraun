"""Lossless native frame hashes and authentic stereo TIA soundtrack, no writes."""
from pathlib import Path
import json,sys,hashlib,subprocess,collections as C, gzip
from front import start
c,r,t,o=map(Path,sys.argv[1:5]); mode=int(sys.argv[5])
o.mkdir(exist_ok=True,parents=True)
m=start(c,r,o);m.pcm()
vid=o/'silent.mp4'
ff=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr0','-s','160x228','-r','60','-i','-','-vf','scale=640:456:flags=neighbor,setsar=1','-c:v','libx264','-threads','2','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',str(vid)],stdin=subprocess.PIPE)
rows=[];wins=[];visits=[];cleared=set();last=None;boss_frames=0
for j,key in enumerate(t.read_bytes()):
 a=m.tick(key)
 z=m.raw(); assert len(z)==160*228*4
 ff.stdin.write(z)
 if j>9:assert m.raster[-1]==262,(j,m.raster[-1])
 k=(a[42],a[113])
 rows.append([j,key,a.hex(),hashlib.sha256(z).hexdigest(),m.raster[-1],m.samples()])
 if j<10 or a[31]&128:continue
 assert bool(a[6]&32)==bool(mode),(j,mode,a[6])
 if k!=last:
  visits.append([j,*k,a[53],a[2],a[44]]);last=k
 if a[53]==1:
  boss_frames+=1
  assert a[92]==a[99]==a[101]==0,(j,'extra enemy')
  if a[52] and k not in cleared:
   cleared.add(k);wins.append([j,*k,a[2],a[44]])
   m.img().save(o/f'boss-clear-{len(wins)}.png')
assert len(wins)>=2,wins
ff.stdin.close();assert ff.wait()==0
m.close()
mp4=o/'GAMEPLAY.mp4'
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(vid),'-i',str(o/'audio.wav'),'-c:v','copy','-c:a','aac','-b:a','128k','-movflags','+faststart',str(mp4)],check=True)
vid.unlink()
with gzip.open(o/'frames.json.gz','wt') as f:json.dump(rows,f,separators=(',',':'))
(o/'SUMMARY.json').write_text(json.dumps(dict(rom=hashlib.sha256(r.read_bytes()).hexdigest(),tape=hashlib.sha256(t.read_bytes()).hexdigest(),frames=len(rows),PCM=hashlib.sha256((o/'audio.wav').read_bytes()).hexdigest(),video=hashlib.sha256(mp4.read_bytes()).hexdigest(),boss_frames=boss_frames,visits=visits,wins=wins),indent=2))
