#!/usr/bin/env python3
"""Build frozen XXXV-C; successful consumers must validate the invocation marker."""
from pathlib import Path
import argparse, fcntl, hashlib, json, os, shutil, subprocess, tempfile, uuid

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BUILD = ROOT / 'build'
OUT = BUILD / 'arrow_halo_romdev4'
COMPAT = BUILD / 'fullgame1'
NAME = 'THE_SKRAUN_FULLGAME1_ARROW_HALO_F6_NTSC.bin'
ALIAS = 'THE_SKRAUN_FULLGAME1_F6_NTSC.bin'
EXPECTED = '533204f6090ecdf2d55092564e9fd737e6a9d7dbb3809ce9dd74e722704f3509'
MARKER = BUILD / 'skraun-current-build.json'
GENERATED = [OUT / NAME, COMPAT / ALIAS, OUT / 'SHA256SUMS.txt', OUT / 'BANK_USAGE.json']
GENERATED += [OUT / f'bank{n}.{ext}' for n in range(4) for ext in ('bin', 'lst', 'sym')]
GENERATED += [OUT / f'DASM{n}.log' for n in range(4)]

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def token(value):
    if not value or str(uuid.UUID(value)) != value:
        raise ValueError('invocation must be a canonical UUID')
    return value

def atomic(source, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dest.parent, prefix='.publish-', delete=False) as t:
        tmp = Path(t.name)
        t.write(source.read_bytes())
        t.flush()
        os.fsync(t.fileno())
    try:
        os.replace(tmp, dest)
    finally:
        tmp.unlink(missing_ok=True)

def invalidate():
    # Marker first: a crash during removal cannot leave a valid current status.
    MARKER.unlink(missing_ok=True)
    for path in GENERATED:
        path.unlink(missing_ok=True)

def validate(invocation):
    obj = json.loads(MARKER.read_text())
    if obj != {'invocation': token(invocation), 'sha256': EXPECTED, 'size': 16384}:
        raise ValueError('missing or stale build status')
    for p in (OUT / NAME, COMPAT / ALIAS):
        if p.stat().st_size != 16384 or digest(p) != EXPECTED:
            raise ValueError('missing or corrupt output: ' + str(p))
    manifest = (OUT / 'SHA256SUMS.txt').read_text()
    if manifest != EXPECTED + '  ' + NAME + '\n':
        raise ValueError('missing or corrupt SHA manifest')
    print('CURRENT_BUILD_VALID ' + invocation)

def build(invocation):
    invalidate()
    token(invocation)
    with tempfile.TemporaryDirectory(prefix='.skraun-stage-', dir=BUILD) as td:
        stage = Path(td)
        banks = []
        usage = []
        for n in range(4):
            binary = stage / f'bank{n}.bin'
            cmd = ['dasm', str(HERE / f'bank{n}.asm'), '-f3', f'-o{binary}', f'-l{stage / f"bank{n}.lst"}', f'-s{stage / f"bank{n}.sym"}']
            result = subprocess.run(cmd, capture_output=True, text=True, check=False)
            (stage / f'DASM{n}.log').write_text('COMMAND ' + ' '.join(cmd) + '\n' + result.stdout + result.stderr)
            if result.returncode:
                raise RuntimeError(f'DASM bank{n} exited {result.returncode}: {result.stdout}{result.stderr}')
            b = binary.read_bytes()
            if len(b) != 4096:
                raise ValueError(f'bank{n} length {len(b)}, expected 4096')
            banks.append(b)
            usage.append({'bank':n, 'size':len(b), 'nonzero_bytes':sum(x != 0 for x in b), 'sha256':hashlib.sha256(b).hexdigest()})
        rom = b''.join(banks)
        if len(rom) != 16384 or hashlib.sha256(rom).hexdigest() != EXPECTED:
            raise ValueError('ROM size or frozen SHA mismatch')
        (stage / NAME).write_bytes(rom)
        (stage / 'SHA256SUMS.txt').write_text(EXPECTED + '  ' + NAME + '\n')
        (stage / 'BANK_USAGE.json').write_text(json.dumps({'mapper':'F6 (NO SC RAM)', 'rom_sha256':EXPECTED, 'baseline_commit':'c3aae6eeca5cfe1eb3973fb56a8f330d99c956e9', 'banks':usage}, indent=2) + '\n')
        for p in stage.iterdir():
            if p.name != NAME:
                atomic(p, OUT / p.name)
        atomic(stage / NAME, OUT / NAME)
        atomic(stage / NAME, COMPAT / ALIAS)
        # Read back both aliases before committing the invocation marker last.
        for p in (OUT / NAME, COMPAT / ALIAS):
            if p.stat().st_size != 16384 or digest(p) != EXPECTED:
                raise ValueError('published ROM readback failed')
        (stage / 'marker.json').write_text(json.dumps({'invocation':invocation, 'sha256':EXPECTED, 'size':16384}) + '\n')
        atomic(stage / 'marker.json', MARKER)
    validate(invocation)
    print('DEVELOPER_EXPERIMENT_NOT_RELEASE sha256=' + EXPECTED + ' bytes=16384')

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--invocation')
    args = parser.parse_args()
    BUILD.mkdir(parents=True, exist_ok=True)
    with (BUILD / '.skraun-build.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_SH if args.check else fcntl.LOCK_EX)
        if args.check:
            validate(args.invocation)
        else:
            build(args.invocation)

if __name__ == '__main__':
    main()
