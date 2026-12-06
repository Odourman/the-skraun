from pathlib import Path
import ctypes as C,json,sys,hashlib,gzip
root=Path(__file__).resolve().parents[1]
rom,out=map(Path,sys.argv[1:3]);out.mkdir(parents=True,exist_ok=True)
front=(root/'intake/fixture_frontend.py').read_text()
args=sys.argv;sys.argv=['front',str(root/'intake/g/observer/TOOLS/observer-final.so'),str(rom),'/dev/null','0',str(out)]
c={};exec(front,c);sys.argv=args
core=c['core'];core.retro_unserialize.argtypes=[C.c_void_p,C.c_size_t];core.retro_unserialize.restype=C.c_bool
raw=(root/'intake/regs/timing-witness/state.bin').read_bytes();buf=C.create_string_buffer(raw);assert core.retro_unserialize(buf,len(raw))
core.health_frame(0);c['keys'].update({5:1})
pre=c['mem']();post=c['tick']();scan=core.retro_health_scanlines()
c['pcm'].close();core.health_finish.argtypes=[C.c_char_p];core.health_finish(str(out/'instructions.csv').encode())
(out/'result.json').write_text(json.dumps(dict(pre=pre.hex(),post=post.hex(),scan=scan,input=32,rom_sha=hashlib.sha256(rom.read_bytes()).hexdigest()),indent=2))
if c['last']:gzip.open(out/'pixels.gz','wb').write(c['last'])
print('scan',scan,'post',post.hex())
