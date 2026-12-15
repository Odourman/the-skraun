import csv,collections,json
from pathlib import Path
rom=Path('audit/original.bin').read_bytes()
rows=list(csv.DictReader(open('audit/new/rom_map_16384.csv'))); entries=[]
modes={}
def add(mode,access,items):
 for x in items.split():modes[int(x,16)]=(mode,access)
add('zp','R','05 25 45 65 a5 a4 a6 c5 c4 e5 e4 24')
add('zp','W','85 84 86')
add('zp','RW','06 26 46 66 c6 e6')
add('zpx','R','15 35 55 75 b5 b4 d5 f5')
add('zpx','W','95 94')
add('zpx','RW','16 36 56 76 d6 f6')
add('zpy','R','b6');add('zpy','W','96')
add('abs','R','0d 2d 4d 6d ad ac ae cd cc ed ec 2c')
add('abs','W','8d 8c 8e');add('abs','RW','0e 2e 4e 6e ce ee')
add('absx','R','1d 3d 5d 7d bd bc dd fd');add('absx','W','9d');add('absx','RW','1e 3e 5e 7e de fe')
add('absy','R','19 39 59 79 b9 be d9 f9');add('absy','W','99')
add('indx','R','01 21 41 61 a1 c1 e1');add('indx','W','81')
add('indy','R','11 31 51 71 b1 d1 f1');add('indy','W','91')
stack={0x20:'W',0x60:'R',0x40:'R',0x48:'W',0x08:'W',0x68:'R',0x28:'R',0x00:'W'}
def phys(a):
 a &= 0x1fff
 return (0x80+(a&0x7f)) if not(a&0x1000) and (a&0x80) and not(a&0x200) else None
byaddr={i:collections.Counter() for i in range(128,256)}
last=None
for i,row in enumerate(rows):
 if row['classification']!='instruction': last=None; continue
 key=(row['bank'],row['source_line'],row['statement'])
 if key==last:continue
 last=key;pc=int(row['address'][1:],16);op=rom[i];bank=int(row['bank']); info=modes.get(op)
 if op in stack:
  targets=set(range(128,256));typ='stack_dynamic';access=stack[op]
 elif info:
  typ,access=info
  if typ in ('zp','zpx','zpy','indx','indy'):base=rom[i+1]
  else:base=rom[i+1]+256*rom[i+2]
  if typ in ('indx','indy'):
   targets=set(range(128,256)) # unknown pointer target; pointer fetch also included conservatively
  elif typ=='zp':targets={phys(base)}
  elif typ in ('zpx','zpy'):targets={phys((base+x)&255) for x in range(256)}
  elif typ=='abs':targets={phys(base)}
  else:targets={phys(base+x) for x in range(256)}
  targets.discard(None)
 else:continue
 if not targets:continue
 for t in targets:byaddr[t][f'b{bank}:{typ}:{access}']+=1
 entries.append({'bank':bank,'pc':f'${pc:04X}','opcode':f'{op:02X}','statement':row['statement'],'address_mode':typ,'access':access,'possible_riot_bytes':len(targets),'possible_targets':';'.join(f'{v:02X}' for v in sorted(targets)),'certainty':'exact_direct' if typ in ('zp','abs') else 'conservative_not_proven_reachable'})
with open('audit/new/ram_opcode_instructions.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=entries[0].keys());w.writeheader();w.writerows(entries)
with open('audit/new/ram_128_opcode_map.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['physical_RIOT_address','direct_read_count','direct_write_count','indexed_indirect_stack_may_access_count','bank_mode_counts','limits'])
 for addr,c in byaddr.items():
  rd=sum(v for k,v in c.items() if (':zp:' in k or ':abs:' in k) and k.endswith((':R',':RW')))
  wr=sum(v for k,v in c.items() if (':zp:' in k or ':abs:' in k) and k.endswith((':W',':RW')))
  maybe=sum(v for k,v in c.items() if not (':zp:' in k or ':abs:' in k))
  w.writerow([f'${addr:02X}',rd,wr,maybe,json.dumps(c,sort_keys=True),'overapproximation; phase lifetimes and dynamic bank constraints unresolved'])
print(json.dumps({'instruction_sites':len(entries),'modes':dict(collections.Counter(e['address_mode'] for e in entries)),'direct_reads_and_writes_are_instruction_sites_not_runtime_frequency':True}))
