"""One-frame synthetic variants of the preserved natural witness. No timer mutation."""
from pathlib import Path
import ctypes as C,json,sys,collections,shutil
import numpy as np
root=Path(__file__).resolve().parents[1]
rom,out=map(Path,sys.argv[1:3]);out.mkdir(parents=True,exist_ok=True)
argv=sys.argv;sys.argv=['front',str(root/'intake/g/observer/TOOLS/observer-final.so'),str(rom),'/dev/null','0',str(out)]
c={};exec((root/'intake/fixture_frontend.py').read_text(),c);sys.argv=argv
core=c['core'];core.retro_unserialize.argtypes=[C.c_void_p,C.c_size_t];core.retro_unserialize.restype=C.c_bool
raw=(root/'intake/regs/timing-witness/state.bin').read_bytes();buf=C.create_string_buffer(raw)
core.health_finish.argtypes=[C.c_char_p];core.health_finish(b'/dev/null')
cases=[('exact',{})]
for address,values in [(0xd2,range(15)),(0xd3,range(12)),(0xd4,range(25)),(0xe0,range(15)),(0xe2,range(25)),(0x9e,range(0,37,2)),(0x9f,[0,1,2,3,4,8]),(0xd1,range(100,120)),(0xde,range(4,156)),(0xdf,range(12,159)),(0x8d,range(256)),(0xd0,range(20,141))]:
 for value in values:cases.append((f'{address:02x}-{value}',{address:value}))
results=[];kept=0
for name,changes in cases:
 assert core.retro_unserialize(buf,len(raw))
 for address,value in changes.items():c['wr'](address,value)
 core.health_start(str(out/'bus.bin').encode());core.health_frame(0)
 c['keys'].clear();c['keys'][5]=1
 pre=c['mem']();post=c['tick']();scan=core.retro_health_scanlines();core.health_finish(b'/dev/null')
 a=np.fromfile(out/'bus.bin',dtype='<u8').reshape(-1,4)
 bank=a[:,2]>>32;pc=a[:,2]&0xffff;t=a[:,1]&0xffffffff;ad=a[:,3]>>32;v=a[:,3]&0xffffffff
 writes=a[(t==2)&((ad&0x1fff)==0x296)]
 epoch=int(writes[-1,0])
 reads=a[(t==1)&((ad&0x1fff)==0x285)&(bank==2)&(pc==0xf049)]
 rearm=a[(t==2)&((ad&0x1fff)==0x294)]
 row=dict(name=name,changes=changes,scan=scan,pre=pre.hex(),post=post.hex(),
 budget_phase=[(int(q[0])-epoch)%64 for q in reads],budget_timint=[int(q[3])&255 for q in reads],
 rearm_count=len(rearm),epoch=epoch)
 if (scan!=262 or len(rearm)) and kept<32:
  path=out/name;path.mkdir(exist_ok=True)
  shutil.copyfile(out/'bus.bin',path/'bus.bin');(path/'case.json').write_text(json.dumps(row,indent=2));kept+=1
 results.append(row)
c['pcm'].close()
(out/'results.json').write_text(json.dumps(results,indent=2))
print('cases',len(results),'scan',dict(collections.Counter(r['scan'] for r in results)),
 'phases',sorted(set(p for r in results for p in r['budget_phase'])),'kept',kept)
