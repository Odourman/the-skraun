import re,csv,json,collections
from pathlib import Path
root=Path('audit/independent/source/run/C'); rom=Path('audit/original.bin').read_bytes(); assert len(rom)==16384
ops=set('adc and asl bcc bcs beq bit bmi bne bpl brk bvc bvs clc cld cli clv cmp cpx cpy dec dex dey eor inc inx iny jmp jsr lda ldx ldy lsr nop ora pha php pla plp rol ror rti rts sbc sec sed sei sta stx sty tax tay tsx txa txs tya'.split())
report=[];gaps=[];totalchecked=0; mismatches=[];overlaps=[]
with open('audit/new/rom_map_16384.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['offset','bank','address','rom_byte','classification','source_line','statement'])
 for b in range(4):
  source=(root/f'bank{b}.asm').read_text().splitlines();listing=(root/f'bank{b}.lst').read_text().splitlines(); classes=['structural_gap_unclassified']*4096;lineid=['']*4096;stmts=['']*4096
  for l in listing:
   m=re.match(r'^\s*(\d+)\s+([0-9a-f]{4})\s+(.*)',l,re.I)
   if not m:continue
   n=int(m[1]);addr=int(m[2],16)
   if not (0xf000<=addr<=0xffff):continue
   rest=m[3].lstrip();raw=re.match(r'((?:[0-9a-f]{2}(?:\s+|\*|$)){1,4})',rest,re.I);emitted=re.findall(r'[0-9a-f]{2}',raw[1],re.I) if raw else []
   original=(rest[raw.end():] if raw else rest).split(';')[0].strip(); lower=original.lower()
   if not original or '=' in original:continue
   mt=re.search(r'\b(dc\.b|dc\.w|ds|'+ '|'.join(sorted(ops))+r')\b',lower)
   if not mt:continue
   op=mt[1];operand=original[mt.end():].strip()
   if op in ops:
    if not emitted:continue
    count=len(emitted);kind='instruction'
   elif op in ('dc.b','dc.w'):
    count=len(operand.split(','))*(2 if op=='dc.w' else 1);kind='declared_data'
   else:
    x=operand.split(',')[0].strip();z=re.fullmatch(r'\$([0-9a-f]+)\s*-\s*\*',x,re.I)
    if z:count=int(z[1],16)-addr
    else:
     try:count=int(x,0)
     except ValueError:continue
    kind='explicit_ds_allocation'
   if count<0 or addr+count>0x10000:raise ValueError((b,n,addr,count))
   for j in range(count):
    p=addr-0xf000+j
    if classes[p]!='structural_gap_unclassified':overlaps.append((b,hex(addr+j),lineid[p],n))
    classes[p]=kind;lineid[p]=str(n);stmts[p]=original
   for j,byte in enumerate(emitted[:count]):
    totalchecked+=1
    if rom[b*4096+addr-0xf000+j]!=int(byte,16):mismatches.append((b,n,hex(addr+j),byte))
  for p in (0xff6,0xff7,0xff8,0xff9):classes[p]='hotspot_reserved';lineid[p]='';stmts[p]='F6 hotspot; underlying bytes are not free'
  for p in range(0xffa,0xffc):classes[p]='nmi_vector_reserved';lineid[p]='';stmts[p]='vector address reserved (6507 has no NMI input)'
  for p in range(0xffc,0x1000):classes[p]='reset_irq_vector';lineid[p]='';stmts[p]='reset/IRQ vector bytes'
  c=collections.Counter(classes); report.append({'bank':b,'counts':dict(c)})
  i=0
  while i<4096:
   if classes[i]!='structural_gap_unclassified':i+=1;continue
   j=i+1
   while j<4096 and classes[j]=='structural_gap_unclassified':j+=1
   data=rom[b*4096+i:b*4096+j];gaps.append({'bank':b,'start':hex(0xf000+i),'end_inclusive':hex(0xf000+j-1),'bytes':j-i,'values':sorted(set(data)),'certified_free':False});i=j
  for i in range(4096):w.writerow([b*4096+i,b,f'${0xf000+i:04X}',f'{rom[b*4096+i]:02X}',classes[i],lineid[i],stmts[i]])
print(json.dumps({'counts':report,'listing_bytes_checked':totalchecked,'mismatches':mismatches[:20],'overlaps':overlaps[:20],'overlap_count':len(overlaps),'gaps':gaps},indent=2)); assert totalchecked>8000 and not mismatches
