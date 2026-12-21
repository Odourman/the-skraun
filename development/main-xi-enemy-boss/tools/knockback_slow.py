"""Trim continuous native TIA gameplay into a slow knockback clip; no synthesized input/video/audio."""
import argparse,gzip,hashlib,itertools,json,math,subprocess
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--summary',type=Path,required=True)
p.add_argument('--frames',type=Path,required=True)
p.add_argument('--video',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
p.add_argument('--min-hits',type=int,default=3)
p.add_argument('--speed',type=float,default=.5,choices=(.25,.5))
a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
summary=json.loads(a.summary.read_text())
assert sha(a.video)==summary['video'],'not the ROM audit-linked original video'
with gzip.open(a.frames,'rt') as f:raw=json.load(f)
assert len(raw)==summary['frames']
r=[bytes.fromhex(z[2]) for z in raw]
A=lambda v,k:v[k-128]
hits=[]
for i in range(1,len(r)-2):
 u,v=r[i-1:i+1]
 if A(u,0xb5)!=1 or A(v,0xb5)!=1 or A(u,0xf1)!=A(v,0xf1):continue
 hp0,hp1=A(u,0xd5),A(v,0xd5)
 if not 0<hp1<hp0<128:continue
 if not A(v,0xd4)&128:continue
 x,y=A(v,0xd0),A(v,0xd1)
 rx,ry=x-A(v,0x80),y-A(v,0x81)
 stick=math.hypot(rx,ry)
 n=i+1
 while n<len(r) and n<=i+15 and A(r[n],0xb5)==1 and A(r[n],0xd4)&128 and A(r[n],0xd5)==hp1:n+=1
 trace=[(A(e,0xd0)-x,A(e,0xd1)-y) for e in r[i:n]]
 case={'frame_hit':i,'hp_before':hp0,'hp_after':hp1,'encounter_byte':A(v,0xf1),'X_Y_at_hit':[x,y],'relative_to_skraun':[rx,ry],'knockback_offsets':trace,'max_screen_displacement':max(math.hypot(*k) for k in trace),'max_projection_away':max((dx*rx+dy*ry)/stick if stick else 0 for dx,dy in trace),'level':A(v,0x82)}
 hits.append(case)
wins=[]
for visit,g in itertools.groupby(hits,lambda h:h['encounter_byte']):
 g=list(g)
 for i in range(len(g)-a.min_hits+1):
  w=g[i:i+a.min_hits]
  if all(e['max_projection_away']>=1 for e in w):
   wins.append((w[-1]['frame_hit']-w[0]['frame_hit'],-sum(h['max_projection_away'] for h in w),w))
assert wins,'no auditable continuous multi-hit segment, do not fake a clip'
_,__,w=min(wins,key=lambda z:z[:2])
start=max(0,w[0]['frame_hit']-48)
end=min(len(r),w[-1]['frame_hit']+54)
beats=[h for h in hits if start<=h['frame_hit']<end]
ffprobe=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=avg_frame_rate,nb_frames','-of','json',str(a.video)]))
s=ffprobe['streams'][0]
assert int(s['nb_frames'])==len(r), (s,len(r))
assert s['avg_frame_rate']=='60/1',s
assert a.output.suffix=='.mp4'
a.output.parent.mkdir(exist_ok=True,parents=True)
vf=f'trim=start_frame={start}:end_frame={end},setpts=(PTS-STARTPTS)/{a.speed},fps=60'
af=f'atrim=start={start/60:.9f}:end={end/60:.9f},asetpts=PTS-STARTPTS,'+','.join(['atempo=0.5']*(1 if a.speed==.5 else 2))
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(a.video),'-vf',vf,'-af',af,'-c:v','libx264','-preset','veryfast','-crf','15','-c:a','aac','-b:a','128k','-movflags','+faststart',str(a.output)],check=True)
report={'manifest_ROM_SHA256':summary['rom'],'input_MP4_SHA256':sha(a.video),'out_sha256':sha(a.output),'frames_source_half_open':[start,end],'speed':a.speed,'native_time_seconds':[start/60,end/60],'hits':beats}
a.output.with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
