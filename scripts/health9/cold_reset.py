from pathlib import Path
import subprocess,os,json
r=Path(__file__).resolve().parents[1];observer=r/'intake/g/observer/TOOLS/observer-final.so';rom=r/'candidate/build/arrow_halo_romdev4/THE_SKRAUN_FULLGAME1_ARROW_HALO_F6_NTSC.bin'
route=r/'tests/reset.script';route.write_text('frame #40\nswitchReset #0\nframe #3\nswitchReset #1\nframe #100\njoy0Fire #0\nframe #2\njoy0Fire #1\n')
for bank in range(4):
 out=r/f'regress/cold{bank}'
 subprocess.run(['python3',str(r/'xix/g/observer/TESTS/observe.py'),str(observer),str(rom),str(route),'440',str(out)],env=os.environ|{'HEALTH_ENABLE':'1','HEALTH_START_BANK':str(bank)},check=True)
 m=json.loads((out/'native-metadata.json').read_text());print(bank, {v:m['scanlines'].count(v) for v in set(m['scanlines'])},'stack',m['min_actual_push'],flush=True)
