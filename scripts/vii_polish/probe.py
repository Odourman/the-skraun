"""Actual Stella libretro step and ownership measurements, synthetic fixtures."""
import ctypes as C
import hashlib,json,pathlib,sys,wave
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
pcm=wave.open(str(out/'probe.wav'),'wb');pcm.setnchannels(2);pcm.setsampwidth(2);pcm.setframerate(round(av.rate))
core.retro_get_memory_data.restype=C.c_void_p
core.retro_get_memory_size.restype=C.c_size_t
ram=core.retro_get_memory_data(2)
assert ram and core.retro_get_memory_size(2)>=128


def mem():
    return C.string_at(ram,128)
def wr(addr,*values):
    for j,value in enumerate(values):
        C.c_uint8.from_address(ram+addr+j-128).value=value
def tick():
    core.retro_run()
    return mem()
def boot(level, same_y, delta_x=0, delta_y=0, single=False):
    core.retro_reset()
    keys.clear()
    for i in range(12):
        tick()
    wr(0x80,80,88,level)
    wr(0x8d,0)
    wr(0x9c,0)
    wr(0x9e,12,0)
    wr(0xaa,1,1,3,0,0)
    wr(0xa1,0x21,6,0xff,1)
    wr(0xb2,15,0,0,8)
    wr(0xb8,139,68,138,0,0,0,0,0)
    wr(0xc0,16,48,6,48,112,144,6,48,16,48,120,164,112,144,120,164)
    wr(0xd0,80+delta_x if single else 77,88+delta_y if single else 88,1,0,0,9,0)
    wr(0xd7,82,88 if same_y else 89,1,0,0,0 if single else 9,8)
    wr(0xde,140,88,0,2,60,0 if single else 1)
    wr(0xe4,0,0,0,1)
    wr(0xec,0,0xfa,0x35,0xb5)
def row(i,state):
    return dict(f=i,k1=list(state[0x50:0x57]),k2=list(state[0x57:0x5e]),
                r=state[0x63],slot=state[0x64],arrow=state[0x23],level=state[2],
                halo=state[30],bitmap_sha=hashlib.sha256(last).hexdigest())
data=[]
for level in (1,2,3):
    for same in (True,False):
        boot(level,same)
        d=out/f'double_L{level}_Y{88 if same else 89}'
        d.mkdir(exist_ok=True)
        rows=[]
        for i in range(20):
            state=tick()
            rows.append(row(i,state))
            (d/f'{i:02}.bgra').write_bytes(last)
        data.append(dict(case="double",level=level,same_Y=same,geometry=geometry,rows=rows))
    for dx,dy in ((5,0),(-5,0),(0,5),(0,-5),(4,4),(-4,4),(4,-4),(-4,-4),(0,0)):
        boot(level,True,dx,dy,True)
        rows=[row(i,tick()) for i in range(14)]
        data.append(dict(case="direction",level=level,dx=dx,dy=dy,rows=rows))
pcm.close()
(out/'RESULTS.json').write_text(json.dumps(data,indent=2))
core.retro_unload_game()
