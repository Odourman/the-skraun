"""Generate trace-derived timing and complete static RIOT allocation inventory."""
from pathlib import Path
import collections
import csv
import gzip
import json
import re
import sys

sources=Path(sys.argv[1])
reference=Path(sys.argv[2])
out=Path(sys.argv[3])
out.mkdir(parents=True,exist_ok=True)
ram=collections.defaultdict(list)
phase=[]
for n in range(4):
    path=sources/f'bank{n}.asm'
    for i,line in enumerate(path.read_text().splitlines(),1):
        m=re.match(r'^([\w]+)\s*=\s*\$([0-9A-Fa-f]{2})\b',line)
        if m and 128<=int(m[2],16)<=255:
            ram[int(m[2],16)].append(f"B{n}:{m[1]}")
        if re.search(r'\b(Phase|OrbDirty|BestLo|BestHi|BestTop)\b|\$86\b',line):
            phase.append((n,i,line.strip()))
with (out/'RIOT_LIVENESS_MAP.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['RIOT','mirror','allocation','aliases_in_ASM','certainty'])
    categories=[(0x80,0x86,'persistent or flags'),(0x87,0x8f,'VBLANK / render / frame counter'),
                (0x90,0x97,'phase scratch / HUD'),(0x98,0x99,'BEST BCD, HalfW/H legacy aliases'),
                (0x9a,0x9b,'position scratch'),(0x9c,0xb7,'orb, magic, arrow, HUD, progress, visible P1'),
                (0xb8,0xba,'projectile / orb coordinates'),(0xbb,0xbb,'BEST high / OrbDirty legacy alias'),
                (0xbc,0xbf,'bonus, stage pause, audio'),
                (0xc0,0xcf,'collision bounds / result only'),
                (0xd0,0xdd,'two 7-byte knight slots / result only'),(0xde,0xe7,'Ranger / render / result only'),
                (0xe8,0xeb,'shared actor / render scratch'),(0xec,0xef,'persistent renderer pointers / audio'),
                (0xf0,0xff,'stack reserve')]
    for a in range(128,256):
        name=next(label for lo,hi,label in categories if lo<=a<=hi)
        w.writerow([f'${a:02X}',f'$01{a:02X}',name,' '.join(ram[a]),'static allocation, unstated lifetime NOT_TESTED'])
with (out/'PHASE_AND_BEST_REFERENCES.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['bank','source_line','line'])
    w.writerows(phase)
for n in range(4):
    b=(reference/f'bank{n}.bin').read_bytes()
    with (out/f'bank{n}-filler-runs.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['start','end_inclusive','bytes','pattern','qualification'])
        for m in re.finditer(rb'\xff{5,}|\x00{5,}',b):
            w.writerow([f'${0xf000+m.start():04X}',f'${0xefff+m.end():04X}',len(m[0]),
                        f'{m[0][0]:02X}','filler or intentional data, inspect pointers'])
