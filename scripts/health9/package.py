from pathlib import Path
import zipfile,hashlib,json
r=Path(__file__).resolve().parents[1];files={}
def add(p,name):
 p=Path(p)
 if p.is_file():files[name]=p
 else:
  for f in p.rglob('*'):
   if f.is_file() and '__pycache__' not in f.parts:add(f,str(Path(name)/f.relative_to(p)))
add(r/'HEALTH_IX_REPORT.md','HEALTH_IX_REPORT.md');add(r/'candidate','SOURCE');add(r/'analysis','ANALYSIS');add(r/'tests','TESTS');add(r/'run','REPLAY_FRONTEND')
add(r/'HEALTH_IX_NATIVE_CI.zip','NATIVE_CI.zip');add(r/'native-ci','NATIVE_CI');add(r/'original-witness','ORIGINAL_WITNESS');add(r/'candidate-witness','REPAIRED_WITNESS');add(r/'candidate-S-witness','S_CONTROL');add(r/'candidate-S','S_CONTROL_SOURCE')
add(r/'intake/g/observer','ORIGINAL_OBSERVER');add(r/'timer-observer.so','OBSERVERS/timer-observer.so');add(r/'unit-observer.so','OBSERVERS/unit-observer.so');add(r/'stella/src/emucore/M6532.cxx','OBSERVERS/Stella-M6532.cxx');add(r/'kit/kit/VERSIONS.txt','TOOLCHAIN/VERSIONS.txt');add(r/'kit/kit/SHA256SUMS.txt','TOOLCHAIN/SHA256SUMS.txt')
add(r/'intake/THE_SKRAUN_HEALTH_IX_TARGETED_RIOT_TIMER_REPAIR.md','WORK_ORDER.md')
for n in ('replay-A','replay-T','heavy-aggressive-A','heavy-aggressive-T','heavy-novice-A','heavy-novice-T'):
 for f in (r/n).glob('*'):
  if n=='replay-T' and f.name=='pixels.gz':continue # Identical hashes; repaired pixels are complete.
  if n.startswith('heavy-') and f.name=='pixels.gz':continue # Full strategic raw movie supplied.
  add(f,'REPLAY/'+n+'/'+f.name)
for n in ('wide-A','wide-T','sweep-A','sweep-T','grid-A','grid-T','aa-original','aa-filtered','aa-unit-T','regress'):
 add(r/n,'TEST_OUTPUT/'+n)
for p in r.glob('*.json'):add(p,'COMPARISON/'+p.name)
for p in r.glob('*.log'):add(p,'LOGS/'+p.name)
for p in (r/'xix').glob('*.py'):add(p,'XIX_TESTS/'+p.name)
add(r/'xix/base/source','XIX_TESTS/base/source');add(r/'intake/fixture_frontend.py','INTAKE/fixture_frontend.py');add(r/'intake/regs/timing-witness/state.bin','INTAKE/regs/timing-witness/state.bin')
for p in ('G.bin','MildMix.bin','S.bin','T.bin'):add(r/'xix'/p,'REFERENCE_ROMS/'+p)
add(r/'HEALTH_IX_GAMEPLAY.mp4','HEALTH_IX_GAMEPLAY.mp4');add(r/'HEALTH_IX_GAMEPLAY.ffprobe.json','HEALTH_IX_GAMEPLAY.ffprobe.json')
rom=r/'candidate/build/arrow_halo_romdev4/THE_SKRAUN_FULLGAME1_ARROW_HALO_F6_NTSC.bin';add(rom,'THE_SKRAUN_HEALTH_IX_NTSC_F6.bin')
manifest=''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+n+'\n' for n,p in sorted(files.items()))
p=r/'SHA256SUMS.txt';p.write_text(manifest);files['SHA256SUMS.txt']=p
out=r/'THE_SKRAUN_HEALTH_IX_COMPLETE.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
 for n,p in sorted(files.items()):z.write(p,n)
with zipfile.ZipFile(out) as z:
 for line in manifest.splitlines():
  sha,n=line.split('  ',1);assert hashlib.sha256(z.read(n)).hexdigest()==sha,n
meta=dict(file=out.name,bytes=out.stat().st_size,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),manifest_entries=len(files)-1)
(r/'DELIVERY_IDENTITY.json').write_text(json.dumps(meta,indent=2));print(meta,flush=True)
