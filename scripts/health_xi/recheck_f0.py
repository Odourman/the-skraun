from pathlib import Path
import numpy as np, collections, json, sys
if len(sys.argv) != 2: raise SystemExit('usage: recheck_f0.py PATH_TO_EXTRACTED_ARCHIVE/output')
base=Path(sys.argv[1])
paths=list((base/'witness').glob('*/*.bus'))+list((base/'overlap').glob('*/*.bus'))+list((base/'natural').glob('*/bus.bin'))
summary=collections.Counter(); examples=[]
for p in paths:
    raw=np.fromfile(p,dtype='<u8'); assert len(raw)%4==0
    z=raw.reshape(-1,4); kind=z[:,1]&0xffffffff; addr=z[:,3]>>32; pc=z[:,2]&65535
    writes=np.where((kind==2)&(addr==0xf0)&(pc==0xf2bb))[0]
    for i,w in enumerate(writes):
        end=int(writes[i+1]) if i+1<len(writes) else len(z)
        reads=np.where((kind[w+1:end]==1)&(addr[w+1:end]==0xf0)&(pc[w+1:end]==0xf14a))[0]+w+1
        if len(reads)==0:
            summary['no_matching_read']+=1; continue
        last=int(reads[-1]); chunk=z[w+1:last]; k=chunk[:,1]&0xffffffff; a=chunk[:,3]>>32
        # All bus writes to zero-page $f0 and the CPU stack mirror $01f0.
        conflicts=np.where((k==2)&((a==0xf0)|(a==0x1f0)))[0]
        stack=a[(k==2)&(a>=0x180)&(a<=0x1ff)]
        summary['live_windows']+=1; summary['f0_write_conflicts']+=len(conflicts)
        summary['read_value_mismatch']+=int((z[w,3]&np.uint64(255)) != (z[last,3]&np.uint64(255)))
        if len(stack):
            v=int(stack.min()); summary['min_stack_address']=min(summary.get('min_stack_address',0x200),v)
        if len(conflicts): examples.append({'file':str(p.relative_to(base)), 'indices':conflicts.tolist()})
    summary['traces']+=1
    if not len(z): summary['empty_traces']+=1
print(json.dumps({'summary':dict(summary),'conflicts':examples},indent=2))
