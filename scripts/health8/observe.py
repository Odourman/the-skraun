"""Copper-free Libretro frontend. Video and PCM are taken from the same retro_run calls."""
import ctypes as C
import json
import pathlib
import re
import subprocess
import sys
import wave
import gzip,hashlib,struct,os

root=pathlib.Path(sys.argv[1])
rom=pathlib.Path(sys.argv[2])
route=pathlib.Path(sys.argv[3])
count=int(sys.argv[4])
out=pathlib.Path(sys.argv[5]);out.mkdir(parents=True,exist_ok=True)
core=C.CDLL(str(root.resolve()))
env_t=C.CFUNCTYPE(C.c_bool,C.c_uint,C.c_void_p)
vid_t=C.CFUNCTYPE(None,C.c_void_p,C.c_uint,C.c_uint,C.c_size_t)
sample_t=C.CFUNCTYPE(None,C.c_int16,C.c_int16)
batch_t=C.CFUNCTYPE(C.c_size_t,C.c_void_p,C.c_size_t)
poll_t=C.CFUNCTYPE(None)
input_t=C.CFUNCTYPE(C.c_int16,C.c_uint,C.c_uint,C.c_uint,C.c_uint)
class Var(C.Structure):
 _fields_=[('key',C.c_char_p),('value',C.c_char_p)]
class Game(C.Structure):
 _fields_=[('path',C.c_char_p),('data',C.c_void_p),('size',C.c_size_t),('meta',C.c_char_p)]
class Geom(C.Structure):
 _fields_=[('w',C.c_uint),('h',C.c_uint),('maxw',C.c_uint),('maxh',C.c_uint),('aspect',C.c_float)]
class Av(C.Structure):
 _fields_=[('geom',Geom),('fps',C.c_double),('rate',C.c_double)]
options={b'stella_console':b'ntsc',b'stella_phosphor':b'off',b'stella_stereo':b'on',
         b'stella_filter':b'disabled',b'stella_palette':b'standard'}
i=-1; keys={}; frame=0; vid=None; last=None; frames=0; pcm_samples=0; audio_counts=[]; error=None
@env_t
def env(cmd,data):
 if cmd==10:return C.cast(data,C.POINTER(C.c_int))[0]==1
 if cmd==15:
  v=C.cast(data,C.POINTER(Var)).contents
  if v.key in options:v.value=options[v.key];return True
 if cmd==17:
  C.cast(data,C.POINTER(C.c_bool))[0]=False
  return True
 return cmd in (8,11,16,32,35,37)
pixels=gzip.open(out/'pixels.gz','wb')
pcm=wave.open(str(out/'emulator.wav'),'wb')
digest=[]
@vid_t
def video(data,w,h,pitch):
 global last,frames
 if data:
  buf=C.string_at(data,pitch*h)
  last=b''.join(buf[y*pitch:y*pitch+w*4] for y in range(h))
 if last is not None:
  digest.append([w,h,hashlib.sha256(last).hexdigest()])
  pixels.write(struct.pack('<III',w,h,len(last))+last)
  frames+=1
@sample_t
def sample(l,r):
 global pcm_samples
 import struct
 pcm.writeframesraw(struct.pack('<hh',l,r));pcm_samples+=1
@batch_t
def batch(data,n):
 global pcm_samples
 pcm.writeframesraw(C.string_at(data,n*4));pcm_samples+=n
 return n
@poll_t
def poll():pass
@input_t
def controllers(port,device,index,key):
 v=keys.get(key,0) if port==0 and device==1 else 0
 received.append([i,port,device,index,key,v])
 return v
for fn,fn_type,callback in [('environment',env_t,env),('video_refresh',vid_t,video),
    ('audio_sample',sample_t,sample),('audio_sample_batch',batch_t,batch),('input_poll',poll_t,poll),
    ('input_state',input_t,controllers)]:
 f=getattr(core,'retro_set_'+fn)
 f.argtypes=[fn_type];f(callback)
core.retro_init()
core.retro_set_controller_port_device(0,1)
raw=rom.read_bytes(); buf=C.create_string_buffer(raw)
core.retro_load_game.argtypes=[C.POINTER(Game)];core.retro_load_game.restype=C.c_bool
assert core.retro_load_game(C.byref(Game(str(rom.resolve()).encode(),C.addressof(buf),len(raw),None)))
av=Av()
core.retro_get_system_av_info(C.byref(av))
if os.getenv('HEALTH_START_BANK') is not None:
 assert core.retro_health_start_bank(int(os.environ['HEALTH_START_BANK']))==int(os.environ['HEALTH_START_BANK'])
assert av.fps>50 and av.rate>8000
print('AV',av.fps,av.rate,av.geom.w,av.geom.h,flush=True)
pcm.setnchannels(2);pcm.setsampwidth(2);pcm.setframerate(round(av.rate))
core.retro_get_memory_data.restype=C.c_void_p
core.retro_get_memory_size.restype=C.c_size_t
ram=core.retro_get_memory_data(2)
assert ram and core.retro_get_memory_size(2)>=128
changes={}
button={'Fire':0,'Up':4,'Down':5,'Left':6,'Right':7,'Reset':3}
clock=0
for line in route.read_text().splitlines():
 if line.startswith('frame #'):clock+=int(line[7:])
 else:
  m=re.fullmatch(r'(?:joy0|switch)(Fire|Up|Down|Left|Right|Reset) #([01])',line)
  if m:changes.setdefault(clock,[]).append((button[m[1]],1-int(m[2])))
records=[]
scanlines=[]
fullram=[]
received=[]
fixture=json.loads(pathlib.Path(sys.argv[6]).read_text()) if len(sys.argv)>6 else {}
instrumented=os.getenv('HEALTH_ENABLE')=='1'
if instrumented:assert hasattr(core,'health_start'),'observer exports absent'
if instrumented:
 core.health_start.argtypes=[C.c_char_p];core.health_finish.argtypes=[C.c_char_p]
 core.health_start(str(out/'bus.bin').encode())
for i in range(count):
 if instrumented:core.health_frame(i)
 for address,value in fixture.get(str(i),{}).items():
  C.c_uint8.from_address(ram+int(address,16)-128).value=value
 keys.update(changes.get(i,()))
 before=pcm_samples
 core.retro_run()
 if hasattr(core,"retro_health_scanlines"):scanlines.append(core.retro_health_scanlines())
 audio_counts.append(pcm_samples-before)
 state=C.string_at(ram,128)
 fullram.append(state.hex())
 records.append([state[0xaa-128],state[0xab-128],state[0x82-128],state[0xac-128],state[0xad-128],
         state[0xae-128],state[0],state[1],state[0x9e-128],state[0xa3-128],state[0x9c-128],state[0xee-128],state[0xef-128],state[0x84-128],state[0xd5-128],state[0xdc-128],state[0xe3-128],state[0x9f-128]])
 if error:raise RuntimeError(error)
pcm.close()
assert frames
pixels.close()
if instrumented:
 core.health_finish(str(out/'profile.csv').encode())
 (out/'native-metadata.json').write_text(json.dumps(dict(scanlines=scanlines,min_actual_push=core.health_minpush())))
core.retro_unload_game()
(out/'capture.json').write_text(json.dumps(dict(rom_sha256=__import__('hashlib').sha256(raw).hexdigest(),
 fps=av.fps,rate=av.rate,frames=frames,pcm_samples=pcm_samples,audio_samples_per_frame=audio_counts,
 state_fields=['Stage','StageDir','Level','Lives','ScoreLo','ScoreHi','X','Y','Halo','ArrowDX','Orb','Voice0','Voice1','ScoreTopGlyphOffset','Knight1HP','Knight2HP','RangerState','AttackState'],
 frames_state=records))+'\n')
print('frames',frames,'PCM stereo samples',pcm_samples,'active',sum(r[3]>0 for r in records),flush=True)
(out/'full-observation.json').write_text(json.dumps(dict(ram=fullram,pixels=digest,input=received)))
