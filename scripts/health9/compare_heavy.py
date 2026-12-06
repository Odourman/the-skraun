from pathlib import Path
import json,wave,collections,numpy as np
r=Path(__file__).resolve().parents[1];reports={}
for name in ('aggressive','novice'):
 a=r/f'heavy-{name}-T';b=r/f'heavy-{name}-A';x=json.loads((a/'profile.json').read_text());y=json.loads((b/'profile.json').read_text());d=collections.Counter();fields=collections.Counter()
 for u,v in zip(x['frames'],y['frames']):
  for k in u:
   if k not in ('pre','post') and u[k]!=v[k]:fields[k]+=1
  for i,(p,q) in enumerate(zip(bytes.fromhex(u['post']),bytes.fromhex(v['post']))):
   if p!=q:d[hex(128+i)]+=1
 def audio(p):
  z=np.fromfile(p/'bus.bin',dtype='<u8').reshape(-1,4);t=z[:,1]&0xffffffff;ad=z[:,3]>>32;z=z[(t==3)&((ad&63)>=21)&((ad&63)<=26)];return [(int(q[1])>>32,int(q[3])>>32&63,int(q[3])&255) for q in z],z[:,0].astype('i8')
 u,uc=audio(a);v,vc=audio(b)
 with wave.open(str(a/'probe.wav')) as w:pcm1=np.frombuffer(w.readframes(w.getnframes()),'<i2')
 with wave.open(str(b/'probe.wav')) as w:pcm2=np.frombuffer(w.readframes(w.getnframes()),'<i2')
 reports[name]=dict(frames=len(y['frames']),counts=y['counts'],highest_stage=y['highest_stage'],highest_level=y['highest_level'],ram_differences=d,frame_field_differences=fields,events_equal=x['events']==y['events'],audio_events=len(u),audio_values_order_frames_equal=u==v,audio_cycle_offsets=dict(collections.Counter(map(int,vc-uc))) if u==v else None,pcm_samples=len(pcm1),pcm_changed=int(np.count_nonzero(pcm1!=pcm2)),stack_floor=y['stack_floor'])
 assert not fields and x['events']==y['events'] and u==v and set(d)<= {'0x8a','0xfe'}
(r/'analysis/HEAVY_COMPARISON.json').write_text(json.dumps(reports,indent=2));print(json.dumps(reports,indent=2))
