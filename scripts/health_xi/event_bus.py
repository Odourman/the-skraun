#!/usr/bin/env python3
"""Capture selected natural tape events on frozen candidate, no injected state."""
from pathlib import Path
import sys,hashlib,gzip,json,ctypes as C,struct,faulthandler
faulthandler.enable()
root=Path.cwd();out=root/'reset-evidence';vendor=root/'scripts/health_xi/vendor';ref=out/'reference';rom=out/'frozen.bin';so=out/'observer-final.so'
assert hashlib.sha256(rom.read_bytes()).hexdigest()=='533204f6090ecdf2d55092564e9fd737e6a9d7dbb3809ce9dd74e722704f3509'
assert hashlib.sha256(so.read_bytes()).hexdigest()=='82a500026eb13e0c8e5df989b7aaf4b3d252a9b0ccb1bb4b587aa597488d9f9c'
inputs=(ref/'joystick_input.bin').read_bytes();states=gzip.decompress((ref/'post_riot.bin.gz').read_bytes());scans=(ref/'scanlines.u16le').read_bytes()
sys.argv=['frontend',str(so),str(rom),'/dev/null','0',str(out)]
exec(compile((vendor/'fixture_frontend.py').read_text(),str(vendor/'fixture_frontend.py'),'exec'))
core.retro_health_scanlines.restype=C.c_uint;core.health_finish.argtypes=[C.c_char_p]
events={96:'grow_l1_l2',204:'arrow_two',205:'sword_arrow_two',206:'halo_armed_arrow_two',207:'halo_arrow_two_l2',330:'stage_pause',390:'stage_transition',442:'grow_l2_l3',542:'injury',1483:'halo_arrow_two_l3'}
meta=[];frame_sink=gzip.open(out/'event_frames.gz','wb',compresslevel=2)
for f in range(max(events)+3):
 cmd=inputs[f];keys.clear();keys.update({k:1 for k in (0,3,4,5,6,7) if cmd&(1<<k)}); pre=mem();do=f in events
 if do:
  print('TRACE_BEGIN',f,events[f],flush=True)
  core.health_start(str(out/f'event_{f}.bus').encode());core.health_frame(0)
 q=tick()
 if do:
  print('TRACE_TICK_DONE',f,flush=True)
  core.health_finish(b'/dev/null')
  print('TRACE_CLOSED',f,flush=True)
 scan=core.retro_health_scanlines();assert q==states[f*128:(f+1)*128] and scan==struct.unpack_from('<H',scans,2*f)[0],('reference mismatch',f)
 if any(abs(f-x)<=2 for x in events):
  frame_sink.write(struct.pack('<IHHI',f,geometry[0],geometry[1],len(last)));frame_sink.write(last)
 if do:meta.append({'frame':f,'tag':events[f],'input':cmd,'pre_riot_hex':pre.hex(),'post_riot_hex':q.hex(),'scan':int(scan)})
frame_sink.close();pcm.close();(out/'probe.wav').rename(out/'event_audio.wav');core.health_finish(b'/dev/null');(out/'event_meta.json').write_text(json.dumps(meta,indent=2)+'\n');print(json.dumps({'event_cases':meta}))
