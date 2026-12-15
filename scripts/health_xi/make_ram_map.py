from pathlib import Path
import collections,csv,re,sys
if len(sys.argv) != 3: raise SystemExit('usage: make_ram_map.py PATH_TO_ASM_DIRECTORY OUTPUT_CSV')
root=Path(sys.argv[1])
out=Path(sys.argv[2])
banks=[(root/f'bank{i}.asm').read_text().splitlines() for i in range(4)]
equate=re.compile(r'^\s*([A-Za-z_][\w]*)\s*=\s*\$([0-9A-Fa-f]{2})\b')
syms=collections.defaultdict(list)
for i,lines in enumerate(banks):
 for n,l in enumerate(lines,1):
  m=equate.match(l.split(';')[0])
  if m and 0x80<=int(m[2],16)<=0xff: syms[(i,m[1])].append((int(m[2],16),n))
with out.open('w',newline='') as f:
 w=csv.writer(f); w.writerow(['address','bank','symbol','definition_lines','textual_reads','textual_writes','other_references'])
 for (i,s),defs in sorted(syms.items(),key=lambda x:(x[1][0][0],x[0])):
  reads=[]; writes=[]; other=[]
  for n,line in enumerate(banks[i],1):
   code=line.split(';')[0]
   if equate.match(code) or not re.search(r'(?<![\w])'+re.escape(s)+r'(?![\w])',code): continue
   m=re.search(r'\b(lda|ldx|ldy|sta|stx|sty|inc|dec|asl|lsr|rol|ror|cmp|cpx|cpy|adc|sbc|and|ora|eor|bit)\b',code,re.I)
   op=m.group(1).lower() if m else ''
   if op in ('sta','stx','sty','inc','dec','asl','lsr','rol','ror'): writes.append(n)
   if op in ('lda','ldx','ldy','inc','dec','asl','lsr','rol','ror','cmp','cpx','cpy','adc','sbc','and','ora','eor','bit'): reads.append(n)
   if not op: other.append(n)
  w.writerow([f'${defs[0][0]:02X}',i,s,';'.join(str(d[1]) for d in defs),';'.join(map(str,reads)),';'.join(map(str,writes)),';'.join(map(str,other))])
print('defined bank-local symbols',len(syms),'distinct physical bytes',len({v[0][0] for v in syms.values()}),'of 128; raw literal/indirect/indexed accesses not included')
