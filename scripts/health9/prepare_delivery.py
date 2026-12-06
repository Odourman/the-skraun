"""Recreate the original test paths from an unpacked HEALTH IX complete ZIP.
Usage: python3 PREPARE_REPLAY.py EXTRACTED_DIR NEW_WORK_DIR
No change to the archived input tree; generated outputs go into NEW_WORK_DIR.
"""
from pathlib import Path
import sys,shutil
src=Path(sys.argv[1]).resolve();dst=Path(sys.argv[2]).resolve();dst.mkdir(parents=True,exist_ok=True)
def link(a,b):
 a=src/a;b=dst/b;b.parent.mkdir(parents=True,exist_ok=True)
 if not b.exists():b.symlink_to(a,target_is_directory=a.is_dir())
link('SOURCE','candidate');link('S_CONTROL_SOURCE','candidate-S');shutil.copytree(src/'TESTS',dst/'tests',dirs_exist_ok=True);shutil.copytree(src/'REPLAY_FRONTEND',dst/'run',dirs_exist_ok=True);link('INTAKE/fixture_frontend.py','intake/fixture_frontend.py');link('ORIGINAL_OBSERVER','intake/g/observer');link('ORIGINAL_WITNESS','intake/regs/timing-witness');link('OBSERVERS/timer-observer.so','timer-observer.so');link('OBSERVERS/unit-observer.so','unit-observer.so')
for n in ('replay-A','replay-T','heavy-aggressive-A','heavy-aggressive-T','heavy-novice-A','heavy-novice-T'):link('REPLAY/'+n,n)
for n in ('grid-A','grid-T','wide-A','wide-T','aa-original','aa-filtered','aa-unit-T'):link('TEST_OUTPUT/'+n,n)
for p in (src/'REFERENCE_ROMS').glob('*.bin'):link('REFERENCE_ROMS/'+p.name,'xix/'+p.name)
# Existing XIX runners use cwd relative paths. Copy scripts into writable directory.
for p in (src/'XIX_TESTS').glob('*.py'):shutil.copyfile(p,dst/'xix'/p.name)
link('XIX_TESTS/base/source','xix/base/source');link('ORIGINAL_OBSERVER','xix/g/observer');link('SOURCE/build/arrow_halo_romdev4/THE_SKRAUN_FULLGAME1_ARROW_HALO_F6_NTSC.bin','xix/H9.bin')
(dst/'analysis').mkdir(exist_ok=True)
print('Prepared',dst)
print('Single-frame witness: python3',dst/'tests/run_state.py',dst/'xix/T.bin',dst/'fresh-T-witness')
print('Repair witness: python3',dst/'tests/run_state.py',dst/'xix/H9.bin',dst/'fresh-A-witness')
print('RAM sweep: python3',dst/'tests/sweep_ram_wide.py',dst/'xix/H9.bin',dst/'fresh-wide-A')
print('Synthetic timer grid: python3',dst/'tests/timer_grid.py',dst/'xix/H9.bin',dst/'fresh-grid-A')
print('Replay: python3',dst/'run/replay_xviii.py',dst/'timer-observer.so',dst/'xix/H9.bin',dst/'replay-A/profile.json','18000',dst/'fresh-replay-A')
