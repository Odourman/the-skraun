"""Explicit synthetic timer/CPU phase fixtures, not natural gameplay."""
from pathlib import Path
import ctypes as C,json,sys,collections,shutil
import numpy as np
root=Path(__file__).resolve().parents[1]
rom,out=map(Path,sys.argv[1:3]);baseline=len(sys.argv)>3;out.mkdir(parents=True,exist_ok=True)
argv=sys.argv;sys.argv=['front',str(root/'unit-observer.so'),str(rom),'/dev/null','0',str(out)]
c={};exec((root/'intake/fixture_frontend.py').read_text(),c);sys.argv=argv
core=c['core'];core.retro_unserialize.argtypes=[C.c_void_p,C.c_size_t];core.retro_unserialize.restype=C.c_bool
core.health_timer_fixture.argtypes=[C.c_uint]*5
raw=(root/'intake/regs/timing-witness/state.bin').read_bytes();buf=C.create_string_buffer(raw)
core.health_finish.argtypes=[C.c_char_p];core.health_finish(b'/dev/null')
results=[]
for mode in range(2):
 for phase in range(64):
  for k in range(19):
   assert core.retro_unserialize(buf,len(raw))
   core.health_timer_fixture(phase,64*k,mode,0xfa71,0xfa86)
   core.health_start(str(out/'bus.bin').encode());core.health_frame(0)
   c['keys'].clear();c['keys'][5]=1;c['tick']();scan=core.retro_health_scanlines();core.health_finish(b'/dev/null')
   a=np.fromfile(out/'bus.bin',dtype='<u8').reshape(-1,4)
   t=a[:,1]&0xffffffff;ad=a[:,3]>>32;val=a[:,3]&0xffffffff
   marker=a[t==5];assert len(marker)==1
   rearm=np.flatnonzero((t==2)&((ad&0x1fff)==0x294))
   check=[]
   for n in rearm:
    reads=np.flatnonzero((t[:n]==1)&((ad[:n]&0x1fff)==0x284));rn=int(reads[-1]);r=a[rn];w=a[n]
    bias=np.flatnonzero((t[:n]==2)&((ad[:n]&255)==0x8a));bn=int(bias[-1]) if len(bias) else None;prior=int(val[bias[-2]]) if len(bias)>1 else 0
    delta=int(w[0])-int(r[0]);expected=(prior+int(val[rn])-delta)&255
    check.append(dict(delta=delta,actual=int(val[bn]) if bn is not None else None,expected=expected,ok=bn is not None and int(val[bn])==expected,read_beam=int(r[0])%76,bank=int(w[2])>>32))
   row=dict(mode=mode,phase=phase,delay=64*k,beam=int(marker[0,0])%76,scan=scan,rearm=check)
   results.append(row)
   if k==0:
    p=out/f'm{mode}-p{phase}-k{k}';p.mkdir(exist_ok=True);shutil.copyfile(out/'bus.bin',p/'bus.bin')
c['pcm'].close();(out/'results.json').write_text(json.dumps(results,indent=2))
print('cases',len(results),'checks',sum(len(r['rearm']) for r in results),'bad',sum(not q['ok'] for r in results for q in r['rearm']))
for mode in range(2):
 rows=[r for r in results if r['mode']==mode];print('mode',mode,'beam',len(set(r['beam'] for r in rows)),'delta',dict(collections.Counter(q['delta'] for r in rows for q in r['rearm'])),'scan',dict(collections.Counter(r['scan'] for r in rows)))
