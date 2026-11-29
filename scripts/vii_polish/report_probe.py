"""Summarize synthetic knockback steps without inferring pixels from RIOT."""
from pathlib import Path
import json,sys
root=Path(sys.argv[1])
for variant in ('control','candidate'):
 d=json.loads((root/variant/'probe/RESULTS.json').read_text())
 print(variant)
 for item in d:
  if item['case']!='double' or not item['same_Y']: continue
  print('L',item['level'])
  for key in ('k1','k2'):
   path=[r[key][:2] for r in item['rows'][:12]]
   hp=[r[key][5] for r in item['rows'][:12]]
   print(key,path,'HP',hp,'peak component step',max(
     max(abs(c-d) for c,d in zip(path[i-1],path[i])) for i in range(1,len(path))))
 print("directions")
 for l in (1,2,3):
  dirs=[s for s in d if s['case']=='direction' and s['level']==l]
  print(l,[(s['dx'],s['dy'],len(set(tuple(r['k1'][:2]) for r in s['rows'])),s['rows'][0]['k1'][5]) for s in dirs])
