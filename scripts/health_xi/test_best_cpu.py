#!/usr/bin/env python3
"""Synthetic CPU execution of exact frozen bank2 RecordBest code, no Atari bus."""
from pathlib import Path
from py65.devices.mpu6502 import MPU
import hashlib,random,json
rom=Path('reset-evidence/frozen.bin').read_bytes();sha='533204f6090ecdf2d55092564e9fd737e6a9d7dbb3809ce9dd74e722704f3509'
assert len(rom)==16384 and hashlib.sha256(rom).hexdigest()==sha
m=MPU();m.memory[0xf000:0x10000]=rom[8192:12288];assert bytes(m.memory[0xfa40:0xfa44])==bytes.fromhex('a5aaf02c')
def bcd(n):return (n//10)*16+n%10
def pieces(n):return ((n//10000)*5,bcd((n//100)%100),bcd(n%100))
def trial(score,best,stage=1,attack=0,prompt=False):
 m.pc=0xfa40;m.p=0x20;m.sp=0xff
 top,hi,lo=pieces(score); bt,bh,bl=pieces(best)
 m.memory[0x84]=50 if prompt else top;m.memory[0xae]=hi;m.memory[0xad]=lo;m.memory[0xbb]=bt;m.memory[0x99]=bh;m.memory[0x98]=bl;m.memory[0xaa]=stage;m.memory[0x9f]=attack
 for n in range(40):
  if m.pc==0xfa70:break
  m.step()
 else:raise AssertionError(('timeout',hex(m.pc)))
 got=(m.memory[0xbb],m.memory[0x99],m.memory[0x98]); want=pieces(best if stage==0 or attack&128 or prompt else max(score,best));assert got==want,(score,best,stage,attack,prompt,got,want)
 return n
rng=random.Random(7735630280);cases=[]
vals=[0,1,99,100,249,250,999,9999,10000,99998,99999]
for s in vals:
 for b in vals:cases.append((s,b,1,0,False))
for _ in range(10000):cases.append((rng.randrange(100000),rng.randrange(100000),1,0,False))
for mode in [(0,0,False),(1,128,False),(1,0,True)]:
 for b in vals:cases.append((99999,b,*mode))
steps=sum(trial(*c) for c in cases)
print(json.dumps({'test':'exact bank2 RecordBest opcodes on py65 NMOS 6502; synthetic','rom_sha256':sha,'cases':len(cases),'instructions':steps,'mismatches':0,'limitations':'not reset integration, 6507 bus, RIOT alias lifetime, audio or physical hardware'}))
