from pathlib import Path
import ctypes as C,sys,wave,hashlib
FE=Path(__file__).with_name('fixture_frontend.py')
def start(core_path,rom_path,out):
 g={'__name__':'fixture'}
 s=FE.read_text().split('pcm=wave.open',1)[0].replace('out=pathlib.Path(sys.argv[5]);out.mkdir(parents=True,exist_ok=True)','out=None')
 old=sys.argv;sys.argv=['replay',str(core_path),str(rom_path),'none','1',str(out)]
 try:exec(s,g)
 finally:sys.argv=old
 core=g['core']
 core.retro_get_memory_data.restype=C.c_void_p
 has_trace=hasattr(core,"retro_health_scanlines")
 if has_trace: core.retro_health_scanlines.restype=C.c_uint
 if has_trace: core.health_minpush.restype=C.c_uint
 g['ram']=core.retro_get_memory_data(2)
 class Ops:
  def __init__(self): self.i=0; self.raster=[]; self.audio=None
  def tick(self,u=0):
   g['keys']={key:1 for bit,key in enumerate((0,10,3,2,4,5,6,7)) if u>>bit&1}
   core.retro_run();self.i+=1;self.raster.append(core.retro_health_scanlines() if has_trace else None)
   return self.ram()
  def ram(self):return C.string_at(g['ram'],128)
  def set(self,address,value): C.c_uint8.from_address(g['ram']+address-0x80).value=value
  def raw(self):return g['last']
  def samples(self):return g['pcm_samples']
  def trace(self,path):
   core.health_start.argtypes=[C.c_char_p]
   core.health_finish.argtypes=[C.c_char_p]
   core.health_frame.argtypes=[C.c_uint]
   core.health_start(str(path).encode())
  def trace_frame(self,index):core.health_frame(index)
  def tracestop(self):core.health_finish(b'/dev/null')

  def img(self):
   from PIL import Image
   assert g['geometry']==[160,228],g['geometry']
   return Image.frombytes('RGB',(160,228),g['last'],'raw','BGRX')
  def pcm(self):
   out.mkdir(parents=True,exist_ok=True)
   self.audio=wave.open(str(out/'audio.wav'),'wb');self.audio.setparams((2,2,31440,0,'NONE','not compressed'));g['pcm']=self.audio
  def close(self):
   if self.audio:self.audio.close()
   core.retro_unload_game();core.retro_deinit()
 x=Ops()
 class NullAudio:
  def writeframesraw(self,x): pass
 g['pcm']=NullAudio()
 return x
