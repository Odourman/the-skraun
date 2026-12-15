#!/usr/bin/env python3
from pathlib import Path
from py65.devices.mpu6502 import MPU
import hashlib,json
rom=Path('reset-evidence/frozen.bin').read_bytes();sha='533204f6090ecdf2d55092564e9fd737e6a9d7dbb3809ce9dd74e722704f3509';assert len(rom)==16384 and hashlib.sha256(rom).hexdigest()==sha
m=MPU();m.memory[0xf000:0x10000]=rom[8192:12288];assert bytes(m.memory[0xf22f:0xf233])==bytes.fromhex('a5ab3014')
results=[]
for stage in range(1,9):
 for tier in (0,0x20,0x40):
  for reverse in (False,True):
   d=tier|1|(0x80 if reverse else 0);m.memory[0xaa]=stage;m.memory[0xab]=d;m.pc=0xf22f;m.p=0x20
   for n in range(32):
    if m.pc==0xf260:break
    m.step()
   else:raise AssertionError(('timeout',stage,d,m.pc))
   if not reverse and stage==8: want=(8,d|0x80)
   elif not reverse:want=(stage+1,d)
   elif stage==1:want=(1,min(tier+0x20,0x40)|1)
   else:want=(stage-1,d)
   got=(m.memory[0xaa],m.memory[0xab]);assert got==want,(stage,d,got,want)
   results.append({'stage':stage,'direction':d,'next_stage':got[0],'next_direction':got[1]})
print(json.dumps({'test':'NextStage frozen opcodes on py65 NMOS 6502, synthetic legal stage/direction entries','cases':len(results),'mismatches':0,'endpoint_cases':[r for r in results if r['stage'] in (1,8)],'limitations':'only branch to SetNewStage, not stage setup or naturally reached transitions'}))
