#!/usr/bin/env python3
"""Controller-only warm RESET forks from archived natural checkpoints."""
from pathlib import Path
import sys,hashlib,gzip,json,ctypes as C,struct
root=Path.cwd();out=root/'reset-evidence';out.mkdir(exist_ok=True);target=int(sys.argv[1]);label=sys.argv[2];fire=bool(int(sys.argv[3]));vendor=root/'scripts/health_xi/vendor';ref=out/'reference';rom=out/'frozen.bin';so=out/'observer-final.so'
assert hashlib.sha256(rom.read_bytes()).hexdigest()=='533204f6090ecdf2d55092564e9fd737e6a9d7dbb3809ce9dd74e722704f3509'
assert hashlib.sha256(so.read_bytes()).hexdigest()=='82a500026eb13e0c8e5df989b7aaf4b3d252a9b0ccb1bb4b587aa597488d9f9c'
inputs=(ref/'joystick_input.bin').read_bytes();states=gzip.decompress((ref/'post_riot.bin.gz').read_bytes());scans=(ref/'scanlines.u16le').read_bytes()
sys.argv=['frontend',str(so),str(rom),'/dev/null','0',str(out)]
exec(compile((vendor/'fixture_frontend.py').read_text(),str(vendor/'fixture_frontend.py'),'exec'))
core.retro_health_scanlines.restype=C.c_uint;core.health_finish.argtypes=[C.c_char_p]
for f in range(target+1):
 cmd=inputs[f];keys.clear();keys.update({k:1 for k in (0,3,4,5,6,7) if cmd&(1<<k)});q=tick()
 if q!=states[f*128:(f+1)*128] or core.retro_health_scanlines()!=struct.unpack_from('<H',scans,2*f)[0]:raise AssertionError(('checkpoint mismatch',label,f))
pre=mem();trace=[];video=gzip.open(out/f'{label}_frames.gz','wb',compresslevel=2)
search_count=0
if label in ('death_search','result_search'):
 natural=[]
 for search_count in range(1,12001):
  keys.clear();pre=tick();natural.append({'step':search_count,'scan':int(core.retro_health_scanlines()),'riot_hex':pre.hex()})
  if (label=='death_search' and pre[51]&128) or (label=='result_search' and pre[44]==0 and not(pre[51]&128)):
   break
 else:
  (out/f'{label}.json').write_text(json.dumps({'label':label,'disposition':'NOT_REACHED','passive_frames':12000,'natural_trace':natural})+'\n')
  print(json.dumps({'label':label,'disposition':'NOT_REACHED','passive_frames':12000}));video.close();pcm.close();sys.exit(0)
 (out/f'{label}_search.json').write_text(json.dumps(natural)+'\n')
def step(buttons,tag):
 keys.clear();keys.update({b:1 for b in buttons});q=tick();trace.append({'tag':tag,'buttons':buttons,'scan':int(core.retro_health_scanlines()),'riot_hex':q.hex()});video.write(struct.pack('<HHI',geometry[0],geometry[1],len(last)));video.write(last);return q
# Existing tape and forks use no RAM injection; START is libretro console RESET.
core.health_start(str(out/f'{label}_reset.bus').encode());core.health_frame(0)
q=step([3]+([0] if fire else []),'reset_press');snap=q
core.health_finish(b'/dev/null')
for _ in range(5):q=step([3]+([0] if fire else []),'reset_hold')
for _ in range(8):q=step([0] if fire else [],'reset_release_fire_held')
held=q
for _ in range(3):q=step([],'fire_released')
released=q
q=step([0],'fresh_fire');fresh=q
for _ in range(2):q=step([0],'fire_hold_after_fresh')
core.health_finish(b'/dev/null');video.close();pcm.close();(out/'probe.wav').rename(out/f'{label}_probe.wav')
def fields(q):return {'stage':q[42],'level':q[2],'lives':q[44],'fire_wait':bool(q[31]&128),'phase':q[6],'halo':q[30],'arrow_dx':q[35],'score_lo':q[45],'score_hi':q[46],'stage_pause':q[62]}
expected={'reset_stage1':snap[42]==1,'reset_level1':snap[2]==1,'reset_score_zero':snap[45]==0 and snap[46]==0,'reset_no_halo':snap[30]==0,'reset_no_arrow':snap[35]==0,'held_waits_fresh_fire':bool(held[31]&128),'fresh_fire_starts':not(fresh[31]&128),'all_frames_262':all(t['scan']==262 for t in trace)}
result={'label':label,'checkpoint_frame':target,'natural_passive_frames_to_checkpoint':search_count,'checkpoint':fields(pre),'fire_held_during_reset':fire,'after_reset_press':fields(snap),'after_hold_release':fields(held),'after_fire_release':fields(released),'after_fresh_fire':fields(fresh),'scanlines':sorted(set(t['scan'] for t in trace)),'expected_checks':expected,'trace':trace,'limitations':'controller reset and state observation only; no TIA sound register trace, independent observer qualification not comprehensive'}
(out/f'{label}.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='trace'}))
