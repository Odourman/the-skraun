"""Deterministic PR81 comparison using actual Stella libretro callbacks."""
import ctypes as C
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import wave

if len(sys.argv) == 3:
 evidence = pathlib.Path(sys.argv[2])
 core = sys.argv[1]
 name = 'THE_SKRAUN_FULLGAME1_ARROW_HALO_F6_NTSC.bin'
 result = {}
 control = evidence/'control'/'build/arrow_halo_romdev4'/name
 candidate = evidence/'candidate'/'build/arrow_halo_romdev4'/name
 a,b = control.read_bytes(), candidate.read_bytes()
 variants = dict(control=a, repeat=a, bank2=a[:8192]+b[8192:12288]+a[12288:],
                 bank3=a[:12288]+b[12288:], candidate=b)
 for variant, data in variants.items():
  rom = evidence/variant/name
  rom.parent.mkdir(exist_ok=True)
  rom.write_bytes(data)
  subprocess.run([sys.executable,__file__,core,str(rom),'scripts/health5_route.script','7200',str(evidence/variant/'trace')],check=True)
 for variant in ('repeat','bank2','bank3','candidate'):
  result[variant] = {}
  for scene in ('natural','synthetic'):
   a,b = [json.loads((evidence/v/'trace'/f'{scene}.json').read_text()) for v in ('control',variant)]
   assert len(a)==len(b)
   wav = 'emulator.wav' if scene == 'natural' else 'synthetic.wav'
   pcm_match = (evidence/'control'/'trace'/wav).read_bytes() == (evidence/variant/'trace'/wav).read_bytes()
   diff={k:[i for i,(x,y) in enumerate(zip(a,b),1) if x[k]!=y[k]] for k in a[0]}
   first = next((i for i,(x,y) in enumerate(zip(a,b),1) if x['RAM']!=y['RAM']),None)
   result[variant][scene] = dict(pcm_byte_equal=pcm_match,frames=len(a),
       differences={k:len(v) for k,v in diff.items()},
       first_difference={k:v[0] if v else None for k,v in diff.items()},
       first_riot_difference={hex(128+n):[x,y] for n,(x,y) in enumerate(zip(bytes.fromhex(a[first-1]['RAM']),bytes.fromhex(b[first-1]['RAM']))) if x!=y} if first else {},
       stages=sorted(set(x['stage'] for x in a)),levels=sorted(set(x['level'] for x in a)))
 (evidence/'BEHAVIOR_DIFF.json').write_text(json.dumps(result,indent=2))
 print(json.dumps(result,indent=2))
 sys.exit()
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
keys={}; frame=0; vid=None; last=None; frames=0; pcm_samples=0; audio_counts=[]; error=None; geometry=[]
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
@vid_t
def video(data,w,h,pitch):
 global vid,last,frames,error
 if data:
  buf=C.string_at(data,pitch*h)
  last=b''.join(buf[y*pitch:y*pitch+w*4] for y in range(h))
  geometry[:] = [w,h]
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
 return keys.get(key,0) if port==0 and device==1 else 0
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
assert av.fps>50 and av.rate>8000
print('AV',av.fps,av.rate,av.geom.w,av.geom.h,flush=True)
pcm=wave.open(str(out/'emulator.wav'),'wb');pcm.setnchannels(2);pcm.setsampwidth(2);pcm.setframerate(round(av.rate))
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
def sample_frame():
 before=pcm_samples
 core.retro_run()
 mem=C.string_at(ram,128)
 assert last is not None
 return dict(video=hashlib.sha256(last).hexdigest(), geometry=geometry.copy(),
             RAM=mem.hex(),stage=mem[42],level=mem[2],lives=mem[44],
             PCM_frames=pcm_samples-before)
def write(addr,values):
 for i,v in enumerate(values): C.c_uint8.from_address(ram+addr+i-128).value=v
natural=[]
for i in range(count):
 keys.update(changes.get(i,()))
 natural.append(sample_frame())
pcm.close()
(out/'natural.json').write_text(json.dumps(natural))
synthetic=[]
pcm=wave.open(str(out/'synthetic.wav'),'wb');pcm.setnchannels(2);pcm.setsampwidth(2);pcm.setframerate(round(av.rate))
for level in (1,2,3):
 core.retro_reset()
 keys.clear()
 for _ in range(12):sample_frame()
 write(0x80,(80,88,level))
 write(0x9e,(12,0))
 write(0x9c,(0,))
 write(0xd0,(77,88,0,0,100,9,0,82,88,0,0,100,9,0))
 for _ in range(16):synthetic.append(sample_frame())
pcm.close()
(out/'synthetic.json').write_text(json.dumps(synthetic))
core.retro_unload_game()
