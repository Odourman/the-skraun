#!/usr/bin/env python3
"""Overapprox 6507 call/stack CFG across frozen F6 banks; all conditional branches followed.
No RAM-state assumptions. JSR/RTS, PHA/PLA/PHP/PLP tracked; F6 hotspot changes bank
without changing live stack. The enumerator is finite when no recursion is reachable.
"""
import sys, json, collections
from pathlib import Path
root=Path(sys.argv[1])
rom=[(root/f'bank{i}.bin').read_bytes() for i in range(4)]
# Official 6502 OPCODE instruction widths categorized.
imm=['09','29','49','69','a9','c9','e9','a2','a0','c0','e0']
zpg=['05','25','45','65','a5','c5','e5','a6','a4','c4','e4','85','86','84','c6','e6','06','26','46','66','24','e6','c6','e4']
abs_=['0d','2d','4d','6d','ad','cd','ed','ae','ac','cc','ec','8d','8e','8c','ce','ee','0e','2e','4e','6e','2c','20','4c','6c']
absx=['1d','3d','5d','7d','bd','dd','fd','9d','bc','be','de','fe','1e','3e','5e','7e']
absy=['19','39','59','79','b9','d9','f9','99']
ind=['01','21','41','61','a1','c1','e1','81','11','31','51','71','b1','d1','f1','91']
ind=ind;zpx=['15','35','55','75','b5','d5','f5','95','b4','b6','94','96','d6','f6','16','36','56','76']
allop={int(s,16):n for n,items in [(2,imm+zpg+zpx+ind),(3,abs_+absx+absy)] for s in items}
for x in range(256):
 if x in [0x00,0x08,0x18,0x28,0x38,0x48,0x58,0x68,0x78,0x88,0x98,0xa8,0xb8,0xc8,0xd8,0xe8,0xf8,0xaa,0xba,0xca,0x8a,0x9a,0x4a,0x0a,0x2a,0x6a,0x60,0x40,0xea]:allop[x]=1
for x in [0x10,0x30,0x50,0x70,0x90,0xb0,0xd0,0xf0]:allop[x]=2
branch={0x10,0x30,0x50,0x70,0x90,0xb0,0xd0,0xf0};push={0x08,0x48};pop={0x28,0x68}
# stack tuple entries (JSR return PC numeric, pseudo PHA == -1); a pair bytes per JSR.
# We consider first 50k nodes per stack size; dynamic control/data loops may explode.
starts=[(bank,int.from_bytes(data[4092:4094],'little'),()) for bank,data in enumerate(rom)]
q=collections.deque(starts);seen=set(starts); visited=set(); maximum_bytes=0;maxdepth=0;worst=None;errors=collections.Counter();max_nodes=500000
counts=collections.Counter();terminal=collections.Counter();loop_edges=0
while q and len(seen)<max_nodes:
 bank,pc,stack=q.popleft()
 if pc<0xf000 or pc>0xffff:errors['pcoutside']+=1;continue
 visited.add((bank,pc))
 op=rom[bank][pc-0xf000];n=allop.get(op)
 if n is None:errors[f'illegalopcode_{op:02x}']+=1;continue
 if len(stack)>25:errors['stackdepth_over25']+=1;continue
 counts[bank]+=1
 nextpc=(pc+n)&0xffff
 nxt=[]
 if op==0x20:
  dst=rom[bank][(pc+1)&0xfff]+256*rom[bank][(pc+2)&0xfff]
  nxt=[(bank,dst,stack+(nextpc,))]
 elif op==0x60:
  if not stack:terminal['RTS_empty']+=1;continue
  if stack[-1]<0:errors['RTS_unbalanced_PHA']+=1;continue
  nxt=[(bank,stack[-1],stack[:-1])]
 elif op in push:nxt=[(bank,nextpc,stack+(-1,))]
 elif op in pop:
  if not stack or stack[-1]!=-1:errors['PLA_unbalanced']+=1;continue
  nxt=[(bank,nextpc,stack[:-1])]
 elif op==0x4c:
  dst=rom[bank][(pc+1)&0xfff]+256*rom[bank][(pc+2)&0xfff]
  nxt=[(bank,dst,stack)]
 elif op==0x6c:
  errors['indirect_jump']+=1;continue
 elif op in branch:
  rel=rom[bank][(pc+1)&0xfff]
  if rel>=128:rel-=256
  nxt=[(bank,nextpc,stack),(bank,(nextpc+rel)&0xffff,stack)]
 elif op==0x00:
  errors['BRK']+=1;continue
 elif op==0x9a:
  # Reset's immediate preceding LDX #$FF; interpret TXS as stack FF in boot.
  nxt=[(bank,nextpc,())]
 else:
  bk=bank
  # LDA abs ROM FFF6-FFF9 / hotspot. Also BIT/other ROM reads if found
  if op in [0xad,0xae,0xac,0x2c,0x6d,0x2d,0xcd,0xed,0x8d]:
   addr=rom[bank][(pc+1)&0xfff]+256*rom[bank][(pc+2)&0xfff]
   if op!=0x8d and addr in (0xfff6,0xfff7,0xfff8,0xfff9):bk=addr-0xfff6
  nxt=[(bk,nextpc,stack)]
 for st in nxt:
  maximum_bytes=max(maximum_bytes,sum(1 if n<0 else 2 for n in st[2]))
  if len(st[2])>maxdepth:
   maxdepth=len(st[2]);worst=(bank,pc,op,st[0],st[1],st[2]);print('DEPTH',maxdepth,'at',hex(pc),'bank',bank,flush=True)
  if st in seen:loop_edges+=1;continue
  seen.add(st);q.append(st)
reclaimed = [(2,0xf2af,0xf37a),(2,0xf480,0xf519),(3,0xf9a0,0xf9b2)]
hits=[(bank,hex(pc)) for bank,pc in visited if any(n==bank and lo<=pc<hi for n,lo,hi in reclaimed)]
assert not hits, hits
result={'reset_entries':starts,'max_stack_bytes':maximum_bytes,'min_sp':hex(255-maximum_bytes),
        'lowest_stack_write':hex(0x200-maximum_bytes),'retired_range_instruction_entries':hits,'seen_states':len(seen),'nodes_visited':sum(counts.values()),'branches_stopped':dict(errors),'terminal':dict(terminal),'max_stack_entries':maxdepth,'conservative_min_SP_if_2_per_JSR':hex(255-2*maxdepth),'witness_final':worst,'exhaustive':not bool(q) and not errors}
print(json.dumps(result,indent=2))
