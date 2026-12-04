"""Fail-closed native Stella VSYNC trap check. CLI: artifacts, bank3.lst, exact ROM."""
from pathlib import Path
import sys,re,json,hashlib
out,lst,rom=map(Path,sys.argv[1:4]); text=lst.read_text(); binary=rom.read_bytes();assert len(binary)==16384
# The actual DASM emitted bytes and following instruction must agree with ROM.
rows=[]
for line in text.splitlines():
 m=re.match(r'^\s*\d+\s+([fF][0-9a-fA-F]{3})\s+((?:[0-9a-fA-F]{2}\s+){1,3})(\w+)\s*(.*?)\s*(?:;.*)?$',line)
 if m:rows.append((int(m[1],16),bytes.fromhex(m[2]),m[3].lower(),m[4].strip().lower()))
# Unique asserted VSYNC write followed by exactly three WSYNCs, LDA #0, VSYNC clear.
patterns=[]
for i in range(len(rows)-6):
 block=rows[i:i+7]; a=block[0][0]
 if [r[1] for r in block]==[b'\x85\x00',b'\x85\x02',b'\x85\x02',b'\x85\x02',b'\xa9\x00',b'\x85\x00',b'\xa9\x2b']:
  assert all(r[0]==a+2*j for j,r in enumerate(block));assert all(binary[0x3000+r[0]-0xf000:0x3000+r[0]-0xf000+len(r[1])]==r[1] for r in block)
  assert i>=1 and rows[i-1][1]==b'\x85\x01' and rows[i-2][1]==b'\xa9\x02'
  patterns.append((a+2,a+12))
assert len(patterns)==1,patterns
rise,fall=patterns[0]; log=(out/'stella.log').read_text(); session=(out/'session.txt').read_text().replace('\n','')
pat=re.compile(r'^WTrap\[00\]:\s+(\d+)\s+(\d+)\s+(\d+)\s+(-?\d+)\s+\|\s+\S+\s+([0-9a-fA-F]{2})\s+\S+\s+\S+\s+\S+\s+\|\s+3/([0-9a-fA-F]{4})\s',re.M)
traps=[(int(f),int(s),int(c),int(a,16),int(pc,16)) for f,s,c,_,a,pc in pat.findall(log)]
up=[(f,s,c) for f,s,c,a,pc in traps if pc==rise and a==2 and f>=2]
down=[(f,s,c) for f,s,c,a,pc in traps if pc==fall and a==0]
old=[(f,s+3) for f,s,c,a,pc in traps if pc==0xf05b and f>=2]
assert len(up)>=633,(len(up),hex(rise)); assert len({f for f,s,c in up})==len(up),'duplicate rising frame'
assert [f for f,s,c in up]==list(range(up[0][0],up[-1][0]+1)),'missing frames'
assert all(s+3==262 for f,s,c in up),[x for x in up if x[1]+3!=262]
fallset={f for f,s,c in down if s==0}; assert all(f+1 in fallset for f,s,c in up[:-1]),'missing following VSYNC deassertion'
assert re.search(r'print _scanEnd.*?#\s*262\b',session),session
report={'rom_sha256':hashlib.sha256(binary).hexdigest(),'rise_trap_pc':hex(rise),'fall_trap_pc':hex(fall),'old_regex_matches':len(old),'complete':len(up),'scanlines':262,'first':up[0],'last':up[-1],'paired_falls':sum(f+1 in fallset for f,s,c in up),'session_scanEnd':262}
(out/'native_check.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
