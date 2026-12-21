#!/usr/bin/env python3
"""Build the Main VI arcade-overhaul candidate from four F6 bank sources.
REAL DASM required. Set EXPECTED after freezing a developer checkpoint.
"""
from pathlib import Path
import hashlib, subprocess, shutil, sys, json
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "build" / "arrow_halo_romdev4"
OUT.mkdir(parents=True, exist_ok=True)
EXPECTED = "49559b655b77d71808ce6c9880afa782997954bd6e3cdaa33fd797d27cb58b97" # approved Ranger graphics developer playtest
FROZEN_BASE = "3ada3869053281a5549cf70160637465d849de98"
# Pixel masks in bank1 must stay byte-for-byte identical to P0's displayed art.
import re
p0_src = (HERE / "bank3.asm").read_text()
body_src = (HERE / "boss_body_art.inc").read_text()
for level in (1, 2, 3):
    for pose in range(4):
        def pattern(name):
            return r"^" + name + r":\n((?: +dc\.b [^\n]+\n)+)"
        a = re.search(pattern(f"PlayL{level}P{pose}"), p0_src, re.M)
        b = re.search(pattern(f"BossBody{level}{pose}"), body_src, re.M)
        if not a or not b or a[1] != b[1]:
            raise RuntimeError(f"Stale bank1 boss contact mask L{level} pose {pose}")
parts = []
usage = []
for n in range(4):
    src = HERE / f"bank{n}.asm"
    binary = OUT / f"bank{n}.bin"
    cmd = ["dasm", str(src), f"-I{HERE}", "-f3", f"-o{binary}", f"-l{OUT/f'bank{n}.lst'}",f"-s{OUT/f'bank{n}.sym'}"]
    result = subprocess.run(cmd,capture_output=True,text=True)
    (OUT/f"DASM{n}.log").write_text("COMMAND "+" ".join(cmd)+"\n"+result.stdout+result.stderr)
    if result.returncode:
        raise RuntimeError(f"real DASM bank{n} failed: "+result.stdout+result.stderr)
    b=binary.read_bytes()
    if len(b)!=4096:raise ValueError(f"F6 bank{n} actual len {len(b)}, not 4096")
    if n==3 and (b[0xd85],b[0xe81]) != (16,32):
        raise ValueError("MAIN XI shared P1 heights must stay 16/32 at FD85/FE81")
    parts.append(b)
    nonfill=sum(v!=0 for v in b)
    usage.append({"bank":n,"size":len(b),"nonzero_bytes":nonfill,"sha256":hashlib.sha256(b).hexdigest()})
rom=b"".join(parts)
sha=hashlib.sha256(rom).hexdigest()
if EXPECTED and sha != EXPECTED:raise RuntimeError("OUTPUT ROM NOT FROZEN CHECKPOINT: "+sha)
(OUT/"THE_SKRAUN_FULLGAME1_ARROW_HALO_F6_NTSC.bin").write_bytes(rom)
(OUT/"SHA256SUMS.txt").write_text(sha+"  THE_SKRAUN_FULLGAME1_ARROW_HALO_F6_NTSC.bin\n")
(OUT/"BANK_USAGE.json").write_text(json.dumps({"mapper":"F6 (NO SC RAM)","rom_sha256":sha,"baseline_commit":FROZEN_BASE,"banks":usage},indent=2)+"\n")
compat = ROOT / "build" / "fullgame1"
compat.mkdir(parents=True, exist_ok=True)
shutil.copy2(OUT/"THE_SKRAUN_FULLGAME1_ARROW_HALO_F6_NTSC.bin",compat/"THE_SKRAUN_FULLGAME1_F6_NTSC.bin")
print(f"DEVELOPER_EXPERIMENT_NOT_RELEASE sha256={sha} bytes={len(rom)}")

