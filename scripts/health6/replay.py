"""Frame-boundary observers and reproducible controller-only stress on exact ROM."""
from pathlib import Path
import collections
import csv
import gzip
import json
import os
import random
import sys
import hashlib

source=Path(__file__).with_name('fixture_frontend.py').read_text()
profile=sys.argv[6] if len(sys.argv)>6 else 'fixed'
seed=int(sys.argv[7]) if len(sys.argv)>7 else 860603
# The long test retains framebuffer metadata and RIOT on each retro_run.
# Fixed replay also hashes all raw video bytes and PCM for A/A and instrumentation calibration.
video_hash=hashlib.sha256()
if profile!='fixed':
    a=source.index('  buf=C.string_at')
    b=source.index('  geometry[:]',a)
    source=source[:a]+source[b:]
else:
    source=source.replace('  geometry[:] =', '  video_hash.update(last)\n  geometry[:] =')
exec(source)
pcm.close()
(out/'probe.wav').unlink()
class FingerprintPCM:
    def __init__(self):
        self.hash=hashlib.sha256()
    def writeframesraw(self,data):
        self.hash.update(data)
pcm=FingerprintPCM()
lines=getattr(core,'retro_health_scanlines',None)
stack=getattr(core,'retro_health_stack_floor',None)
tap=getattr(core,'retro_health_tia_observe',None)
bus=getattr(core,'retro_health_riot_observe',None)
if lines: lines.restype=C.c_uint
if stack: stack.restype=C.c_uint
if profile.startswith('cold'):
    forced=int(profile[-1])
    start=core.retro_health_start_bank
    start.argtypes=[C.c_uint]
    start.restype=C.c_uint
    assert start(forced)==forced
if profile=='fixed':
    tape=json.loads(route.read_text())
    inputs=[f['input'] for f in tape['frames']][:count]
    assert len(inputs)==count
else:
    rng=random.Random(seed)
    dir_choices=(0,16,32,64,128,16|64,16|128,32|64,32|128)
counts=collections.Counter()
levels=set()
stages=set()
watch={160,3135,*range(3267,3274),*range(3307,3314),*range(3346,3356),43,87,211,213,215,500,700,1100,2520,2553,2713,4601,4678,4858}
trace=None
if os.getenv('HEALTH_FRAMES'):
    watch=set(map(int,os.environ['HEALTH_FRAMES'].split(',')))
if tap and (profile=='fixed' or os.getenv('HEALTH_FRAMES')):
    CB=C.CFUNCTYPE(None,C.c_ulonglong,C.c_uint,C.c_uint,C.c_uint,C.c_uint)
    trace=gzip.open(out/'tia-writes.csv.gz','wt')
    log=csv.writer(trace);log.writerow(('host_frame','system_cpu_cycle','scanline','color_clock','register','value'))
    @CB
    def callback(cycle, scan, clock, reg, value):
        log.writerow((frame,cycle,scan,clock,reg,value))
    tap.argtypes=[C.c_void_p]
    if bus:
        BUS=C.CFUNCTYPE(None,C.c_ulonglong,C.c_uint,C.c_uint,C.c_uint,C.c_uint,C.c_uint)
        events=gzip.open(out/'riot-events.csv.gz','wt')
        events_log=csv.writer(events)
        events_log.writerow(('host_frame','system_cpu_cycle','pc_after_operand','bank','addr','value','write'))
        @BUS
        def bus_callback(cycle,pc,bank,address,value,write):
            events_log.writerow((frame,cycle,pc,bank,address,value,write))
        bus.argtypes=[C.c_void_p]
tag=hashlib.sha256()
last_joy=0
with gzip.open(out/'frames.tsv.gz','wt') as stream:
    for frame in range(count):
        previous=mem()
        if profile.startswith('cold'):
            inp=1 if frame in (18, 30) else 0
        elif profile=='fixed':
            inp=inputs[frame]
        else:
            if frame%17==0:
                last_joy=rng.choice(dir_choices)
            if frame<12:
                inp=int(frame%4==0)
            elif not previous[44] and previous[42] and frame%37==0:
                inp=1
            elif profile=='idle':
                inp=1 if frame%900==0 else 0
            else:
                inp=last_joy|(frame%29 in (0,1))
                if profile=='fuzz' and frame%613==0:
                    inp=8|int(frame%2==0)
        keys.clear()
        keys.update({bit:1 for bit in (0,3,4,5,6,7) if inp&(1<<bit)})
        if tap and trace:
            tap(C.cast(callback,C.c_void_p) if frame in watch else None)
            if bus:
                bus(C.cast(bus_callback,C.c_void_p) if frame in watch else None)
        first=pcm_samples
        core.retro_run()
        state=mem()
        tag.update(state)
        raster=lines() if lines else -1
        counts[raster]+=1
        counts['played']+=bool(state[44] and not state[31]&128)
        counts['result']+=bool(state[42] and not state[44])
        counts['double_live']+=bool(state[85] and state[92])
        counts['dual_knock']+=bool(state[84]&128 and state[91]&128)
        counts['arrow']+=bool(state[35])
        counts['halo']+=bool(state[30])
        levels.add(state[2]);stages.add(state[42])
        stream.write(f'{frame}\t{inp}\t{raster}\t{pcm_samples-first}\t{state.hex()}\n')
if trace:
    tap(None)
    trace.close()
    if bus:
        bus(None)
        events.close()
report=dict(rom_sha256=hashlib.sha256(raw).hexdigest(),frames=count,seed=seed,profile=profile,
            scans=dict(counts),stack_floor=hex(stack()) if stack else None,
            riothash=tag.hexdigest(),video_hash=video_hash.hexdigest() if profile=='fixed' else None,
            pcm_hash=pcm.hash.hexdigest(),pcm_samples=pcm_samples,levels=sorted(levels),stages=sorted(stages))
(out/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
