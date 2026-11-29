"""Reject changed bytes outside named health candidate regions."""
from pathlib import Path
import hashlib
import json
import sys

a,b = (Path(p).read_bytes() for p in sys.argv[1:3])
assert len(a) == len(b) == 16384
digest = lambda r: hashlib.sha256(r).hexdigest()
assert digest(a) == "1acd9669722eaccf714266d09b72195da9e2dbf77cd1637945e4ad66db6c4531"
ranges = [(2,0xf2af,0xf37a), (2,0xf480,0xf519), (3,0xf9a0,0xf9b2)]
allowed = {bank*4096+addr-0xf000 for bank,start,end in ranges for addr in range(start,end)}
changed = [i for i,(left,right) in enumerate(zip(a,b)) if left != right]
assert changed and set(changed) <= allowed, [hex(i) for i in changed if i not in allowed]
for bank,start,end in ranges:
    region = b[bank*4096+start-0xf000:bank*4096+end-0xf000]
    assert len(set(region)) == 1, (bank,start,region.hex())
result = dict(baseline_sha256=digest(a), candidate_sha256=digest(b),
              changed_bytes=len(changed), regions=[dict(bank=n,start=hex(s),end_inclusive=hex(e-1),size=e-s)
              for n,s,e in ranges], changed_offsets=[hex(x) for x in changed])
print(json.dumps(result,indent=2))
