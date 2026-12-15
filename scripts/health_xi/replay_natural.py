#!/usr/bin/env python3
"""Frozen observer replay of archived input, with new selective bus traces."""
from pathlib import Path
import sys, hashlib, gzip, json, struct, collections, ctypes as C, wave, zlib
root=Path.cwd(); vendor=root/'scripts/health_xi/vendor'; out=root/'natural-replay'; out.mkdir(exist_ok=True)
so=out/'observer-final.so'; rom=root/'build/arrow_halo_romdev4/THE_SKRAUN_FULLGAME1_ARROW_HALO_F6_NTSC.bin'
assert hashlib.sha256(so.read_bytes()).hexdigest()=='82a500026eb13e0c8e5df989b7aaf4b3d252a9b0ccb1bb4b587aa597488d9f9c'
assert hashlib.sha256(rom.read_bytes()).hexdigest()=='533204f6090ecdf2d55092564e9fd737e6a9d7dbb3809ce9dd74e722704f3509'
ref=out/'reference'; inputs=(ref/'joystick_input.bin').read_bytes(); scans=(ref/'scanlines.u16le').read_bytes(); states=gzip.decompress((ref/'post_riot.bin.gz').read_bytes()); prior=json.loads((ref/'report.json').read_text()); assert len(inputs)==12000 and len(states)==128*12000 and len(scans)==24000
sys.argv=['frontend',str(so),str(rom),'/dev/null','0',str(out)]
exec(compile((vendor/'fixture_frontend.py').read_text(),str(vendor/'fixture_frontend.py'),'exec'))
core.retro_health_scanlines.restype=C.c_uint;core.health_finish.argtypes=[C.c_char_p]
pcm.close()
class PCM:
 def __init__(self):
  self.enabled=False; self.wav=wave.open(str(out/'clip.wav'),'wb'); self.wav.setnchannels(2);self.wav.setsampwidth(2);self.wav.setframerate(round(av.rate))
 def writeframesraw(self,x):
  if self.enabled:self.wav.writeframesraw(x)
 def close(self):self.wav.close()
pcm=PCM(); refs={x['f']:x['rgb_crc32'] for x in prior['samples']}; stats=collections.Counter(); examples=[]; capture=[]
raw_video=gzip.open(out/'consecutive_120.frames.gz','wb',compresslevel=2)
for f,cmd in enumerate(inputs):
 before=mem();keys.clear();keys.update({k:1 for k in (0,3,4,5,6,7) if cmd&(1<<k)})
 pcm.enabled=2400<=f<4200
 capturing=(f%1000==0 and f>0)
 if capturing:
  filename=out/f'bus_{f}.bin';core.health_start(str(filename).encode());core.health_frame(0);capture.append(f)
 q=tick()
 if capturing:core.health_finish(b'/dev/null')
 if 2400<=f<2520:
  raw_video.write(struct.pack('<HHI',geometry[0],geometry[1],len(last)));raw_video.write(last)
 actual_scan=core.retro_health_scanlines(); expected_scan=struct.unpack_from('<H',scans,2*f)[0]
 if q!=states[f*128:(f+1)*128] or actual_scan!=expected_scan: raise AssertionError(('reference mismatch',f,actual_scan,expected_scan))
 if f in refs:
  if zlib.crc32(last)!=refs[f]: raise AssertionError(('RGB mismatch',f,zlib.crc32(last),refs[f]))
  stats['rgb_crc_matches']+=1
 occ=sum(q[n]!=0 for n in (85,92,99));stats['max_occupied']=max(stats['max_occupied'],occ);stats['occupied_over_two']+=occ>2
 stats['frames']+=1;stats['scan_'+str(actual_scan)]+=1
 if 1<=q[42]<=8:stats['stage_'+str(q[42])]+=1
 if 1<=q[2]<=3:stats['level_'+str(q[2])]+=1
 if q[28] and before[28] and q[2]>before[2]:stats['growth']+=1
 if q[30] and q[35] and occ==2:stats['halo_arrow_two_occupied']+=1
 if occ>2 and len(examples)<10: examples.append({'frame':f,'values':[q[n] for n in (85,92,99)]})
pcm.close();raw_video.close();core.health_finish(b'/dev/null')
with wave.open(str(out/'clip.wav'),'rb') as a, wave.open(str(ref/'clip.wav'),'rb') as b:
 pa=a.readframes(a.getnframes());pb=b.readframes(b.getnframes());pcm_equal=pa==pb
offset=1257600
overlap=pb[offset:]
report={'scope':'real controller-only replay, not new independent verification; observer from previous audit','frames':dict(stats),'reference_state_matches':12000,'reference_scan_matches':12000,'previous_rgb_matches':stats['rgb_crc_matches'],'pcm_full_clips_equal':pcm_equal,'reference_pcm_overlap_offset_bytes':offset,'pcm_overlap_bytes':len(overlap),'pcm_overlap_equal':overlap==pa[:len(overlap)],'pcm_bytes':len(pa),'reference_pcm_bytes':len(pb),'minimum_sp_reported':hex(core.health_minpush()),'bus_capture_frames':capture,'possible_over_two':examples}
(out/'replay-report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
