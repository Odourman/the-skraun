"""Frame-bound native before/after, game audio from the right-hand ROM."""
import sys,json,hashlib,subprocess,gzip
from pathlib import Path
from PIL import Image,ImageDraw
from front import start
import numpy as np
from shutil import copyfile
base,final,tape,out=map(lambda x:Path(x).resolve(),sys.argv[1:5]);cut=int(sys.argv[5]);mode=sys.argv[6];out.mkdir(parents=True,exist_ok=True)
A=out/'a';B=out/'b';A.mkdir(exist_ok=True);B.mkdir(exist_ok=True)
for p in A,B:
 copyfile('stella.so',p/'stella.so')
keys=tape.read_bytes()
sha=lambda q:hashlib.sha256(q).hexdigest()
labels=Image.new('RGB',(640,32),'#101318');d=ImageDraw.Draw(labels)
d.text((14,9),f'{mode}  |  FORE: direkt jakt',fill='white')
d.text((334,9),f'{mode}  |  EFTER: taktisk boss',fill='#7AE7FF')
frames=[]
for audit in False,True:
 for p,r in ((A,base),(B,final)):
  script=out/'single.py'
  script.write_text('''from pathlib import Path
from front import start
import sys,gzip,json,hashlib,wave
p,r,t,o=map(Path,sys.argv[1:5]); cut=int(sys.argv[5]);m=start(p,r,o)
m.pcm(); rows=[]
with open(o/"pixels.raw","wb") as f:
 for i,u in enumerate(t.read_bytes()):
  v=m.tick(u);z=m.raw()
  if i>9:assert m.raster[-1]==262,(i,m.raster[-1])
  rows.append([i,u,v.hex(),m.raster[-1],hashlib.sha256(z).hexdigest(),m.samples()])
  if i>=cut:f.write(z)
m.close()
with gzip.open(o/"rows.json.gz","wt") as f:json.dump(rows,f,separators=(",",":"))
''')
  p2=p if not audit else p/'replay';p2.mkdir(exist_ok=True)
  subprocess.run([sys.executable,str(script),str(p/'stella.so'),str(r),str(tape),str(p2),str(cut)],check=True)
  if audit:
   assert gzip.decompress((p/'rows.json.gz').read_bytes())==gzip.decompress((p2/'rows.json.gz').read_bytes())
   for name in ['audio.wav','pixels.raw']:assert sha((p/name).read_bytes())==sha((p2/name).read_bytes()),name
if not frames:
 rowsA,rowsB=(json.loads(gzip.decompress((p/'rows.json.gz').read_bytes())) for p in (A,B))
 for j in range(len(rowsA)):
  a=bytes.fromhex(rowsA[j][2]);b=bytes.fromhex(rowsB[j][2])
  if a[53]==1:break
  assert rowsA[j][1:]==rowsB[j][1:],('unexpected outside boss',j)
 outside=j
 with (A/'pixels.raw').open('rb') as fa,(B/'pixels.raw').open('rb') as fb:
  raw=out/'silent.mp4'
  enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','640x488','-framerate','60','-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-threads','2','-pix_fmt','yuv420p',str(raw)],stdin=subprocess.PIPE)
  for i in range(cut,len(keys)):
   f=Image.new('RGB',(640,488));f.paste(labels,(0,0))
   for j,fp in enumerate((fa,fb)):
    data=fp.read(160*228*4);assert len(data)==160*228*4
    f.paste(Image.frombytes('RGB',(160,228),data,'raw','BGRX').resize((320,456),Image.Resampling.NEAREST),(j*320,32))
   enc.stdin.write(f.tobytes());frames.append(hashlib.sha256(f.tobytes()).hexdigest())
  enc.stdin.close();assert enc.wait()==0
 finalvid=out/'FORE_EFTER.mp4'
 samples=0 if cut==0 else rowsB[cut-1][-1]
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(raw),'-ss',str(samples/31440),'-i',str(B/'audio.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','128k','-movflags','+faststart','-shortest',str(finalvid)],check=True)
 d=subprocess.Popen(['ffmpeg','-v','error','-i',str(finalvid),'-an','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
 worst=0.
 with (A/'pixels.raw').open('rb') as fa,(B/'pixels.raw').open('rb') as fb:
  for i in range(len(frames)):
   z=d.stdout.read(640*488*3); assert len(z)==640*488*3
   dv=np.frombuffer(z,'u1').reshape(488,640,3)[32:][::2,::2].astype(np.int16)
   av=[]
   for fp in fa,fb:
    f=fp.read(160*228*4);av.append(np.frombuffer(f,'u1').reshape(228,160,4)[:,:,2::-1])
   e=float(np.abs(dv-np.hstack(av)).mean());worst=max(worst,e);assert e<6,(i,e)
  assert d.stdout.read(1)==b'' and d.wait()==0
 info=dict(mode=mode,rom_old=sha(base.read_bytes()),rom_new=sha(final.read_bytes()),frames=len(frames),start_frame=cut,all_preboss_input_ram_raster_pixel_pcm_counts_match=outside,replay_pair_exact_pixels_ram_and_raw_audio=True,max_delivery_mean_rgb_error=worst,video_sha256=sha(finalvid.read_bytes()))
 (out/'audit.json').write_text(json.dumps(info,indent=2)); print(json.dumps(info))
