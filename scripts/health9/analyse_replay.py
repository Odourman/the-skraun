from pathlib import Path
import json,wave
from collections import Counter
import numpy as np
root=Path(__file__).resolve().parents[1]
a=json.load(open(root/'replay-T/profile.json'));b=json.load(open(root/'replay-A/profile.json'))
with wave.open(str(root/'replay-T/probe.wav')) as w:x=np.frombuffer(w.readframes(w.getnframes()),'<i2')
with wave.open(str(root/'replay-A/probe.wav')) as w:y=np.frombuffer(w.readframes(w.getnframes()),'<i2')
assert x.shape==y.shape
print('PCM',len(x),'changed samples',int(np.count_nonzero(x!=y)))
def trace(name):
 z=np.fromfile(root/name/'bus.bin',dtype='<u8').reshape(-1,4)
 ty=z[:,1]&0xffffffff;ad=z[:,3]>>32;va=z[:,3]&0xffffffff;bank=z[:,2]>>32;pc=z[:,2]&0xffff
 aud=z[(ty==3)&((ad&63)>=0x15)&((ad&63)<=0x1a)]
 audio=[(int(r[1])>>32,int(r[3])>>32&63,int(r[3])&255) for r in aud]
 clock=[int(r[0]) for r in aud]
 epoch=None;phase=[];overrun=[];rearm=[]
 for r in z:
  kind=int(r[1])&0xffffffff;addr=int(r[3])>>32;val=int(r[3])&0xffffffff;p=int(r[2])&0xffff;bk=int(r[2])>>32
  if kind==2 and addr&0x1fff==0x296:epoch=int(r[0])
  if epoch is not None and kind==1 and addr&0x1fff==0x285 and ((bk==2 and p==0xf049) or bk==0):
   phase.append((int(r[0])-epoch)%64)
  if kind==2 and addr&0x1fff==0x294:rearm.append(dict(frame=(int(r[1])>>32)-180,cycle=int(r[0]),pc=hex(p),bank=bk))
 return audio,clock,sorted(set(phase)),rearm
u,uc,ph,rr=trace('replay-T');v,vc,pv,rv=trace('replay-A')
print('audio events',len(u),len(v),'values/order/frame equality',u==v)
print('prescaler phases',pv,'rearm',len(rv))
result=dict(pcm_samples=len(x),pcm_changed=int(np.count_nonzero(x!=y)),audio_events=len(u),audio_values_order_frames_equal=u==v,
 audio_cycle_offsets=dict(Counter((s-t) for s,t in zip(vc,uc))) if u==v else None,
 timer_phase_coverage=pv,rearms=rv)
(root/'replay-comparison.json').write_text(json.dumps(result,indent=2))
