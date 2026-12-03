"""Summarize physical completion clocks, preserving raw phase transitions."""
import collections
import csv
import gzip
import json
import sys

by_frame=collections.defaultdict(list)
with gzip.open(sys.argv[1],'rt') as f:
    for r in csv.DictReader(f):
        frame,cycle,y,c,reg,value=map(int,(r[k] for k in ('host_frame','system_cpu_cycle','scanline','color_clock','register','value')))
        by_frame[frame].append((cycle,y,c%228,reg,value))
summary=collections.defaultdict(list)
witness={}
for frame,events in by_frame.items():
    visible_start=next((x for x in events if x[3:]==(1,0)),None)
    if not visible_start: continue
    blank=next(x for x in events if x[0]>visible_start[0] and x[3:]==(1,2))
    witness[frame]=[x for x in events if x[3] in (0,1)]
    for _,y,c,reg,_ in events:
        if 52<=y<blank[1]-1:
            summary[reg].append(c)
regnames={2:'WSYNC',5:'NUSIZ1',7:'COLUP1',8:'COLUPF',13:'PF0',14:'PF1',15:'PF2',27:'GRP0',28:'GRP1',29:'ENAM0',30:'ENAM1',31:'ENABL'}
print(json.dumps({'clock_reference':'TIA clocksThisLine after updateEmulation at CPU write','draw_window':'raster 52 through one row before blank',
 'registers':{regnames.get(r,str(r)):dict(n=len(v),min=min(v),max=max(v),distinct=sorted(set(v))) for r,v in summary.items()},
 'phase_witnesses':witness},indent=2))
