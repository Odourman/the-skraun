#!/usr/bin/env python3
"""Execute XXXV-C bank0 scoring instructions on a 6502 emulator, not a TIA game run."""
from pathlib import Path
from py65.devices.mpu6502 import MPU
import hashlib, json
p=Path('build/arrow_halo_romdev4/THE_SKRAUN_FULLGAME1_ARROW_HALO_F6_NTSC.bin')
rom=p.read_bytes(); expected='533204f6090ecdf2d55092564e9fd737e6a9d7dbb3809ce9dd74e722704f3509'
assert len(rom)==16384 and hashlib.sha256(rom).hexdigest()==expected
bank=rom[:4096]; m=MPU(); m.memory[0xf000:0x10000]=bank
assert bytes(m.memory[0xf92c:0xf934])==bytes.fromhex('86e8e064d00bf818')
def bcd(n): return ((n//10)<<4)|(n%10)
def value(b): return 10*(b>>4)+(b&15)
count=0; steps=0; branches={100:0,250:0}
for score in range(100000):
 for amount in (100,250):
  m.pc=0xf92c; m.x=amount; m.p=0x20; m.sp=0xff
  m.memory[0x84]=(score//10000)*5
  m.memory[0xae]=bcd((score//100)%100)
  m.memory[0xad]=bcd(score%100)
  for n in range(32):
   if m.pc==0xf995: break
   m.step()
  else: raise AssertionError(('instruction limit',score,amount,hex(m.pc)))
  top,hi,lo=(m.memory[0x84],m.memory[0xae],m.memory[0xad])
  got=(top//5)*10000+value(hi)*100+value(lo)
  want=min(99999,score+amount)
  if got!=want or (m.p&8):raise AssertionError((score,amount,got,want,'P',m.p))
  count+=1; steps+=n; branches[amount]+=1
print(json.dumps({'test':'stock frozen bank0 bytes on py65 6502 CPU, synthetic states', 'rom_sha256':expected,'cases':count,'instructions':steps,'cases_by_award':branches,'mismatches':0,'decimal_mode_left_set':0,'scope':'ScoreAdd only; no Atari bus, natural reachability, award call path, HUD, best score or TIA'}))
