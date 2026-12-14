from pathlib import Path
import hashlib, json, os, shutil, signal, subprocess, tempfile, time, uuid

base=Path(__file__).resolve().parents[2]
src=base/'experiments/fullgame1_arrow_halo_20261125'
expected='533204f6090ecdf2d55092564e9fd737e6a9d7dbb3809ce9dd74e722704f3509'
results=[]
with tempfile.TemporaryDirectory(prefix='repair-tests-',dir=base) as td:
    root=Path(td); game=root/'experiments/game'; game.parent.mkdir(parents=True); shutil.copytree(src,game)
    script=game/'build.py'; build=root/'build'; marker=build/'skraun-current-build.json'
    a=build/'arrow_halo_romdev4/THE_SKRAUN_FULLGAME1_ARROW_HALO_F6_NTSC.bin'
    b=build/'fullgame1/THE_SKRAUN_FULLGAME1_F6_NTSC.bin'
    sums=build/'arrow_halo_romdev4/SHA256SUMS.txt'
    env=os.environ.copy(); env['PATH']=os.environ['PATH']
    token=lambda:str(uuid.uuid4())
    def run(t, check=False, env0=None):
        return subprocess.run(['python3',str(script)]+(['--check'] if check else [])+['--invocation',t],env=env0 or env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    def good():
        t=token(); p=run(t); assert p.returncode==0,p.stderr; assert run(t,True).returncode==0
        assert a.read_bytes()==b.read_bytes() and hashlib.sha256(a.read_bytes()).hexdigest()==expected
        return t
    for i in range(2):
        clean=root/f'clean{i}'/'experiments/game'; clean.parent.mkdir(parents=True); shutil.copytree(src,clean)
        t=token(); p=subprocess.run(['python3',str(clean/'build.py'),'--invocation',t],env=env,capture_output=True,text=True)
        assert p.returncode==0,p.stderr
        out=clean.parents[1]/'build/arrow_halo_romdev4/THE_SKRAUN_FULLGAME1_ARROW_HALO_F6_NTSC.bin'
        assert len(out.read_bytes())==16384 and hashlib.sha256(out.read_bytes()).hexdigest()==expected
    results.append('two clean native builds in separate trees: identical to reference')
    old=good(); assert run(token(),True).returncode!=0
    results.append('wrong invocation rejected')
    old=good(); p=subprocess.run(['python3',str(script)],env=env,capture_output=True,text=True)
    assert p.returncode!=0 and not marker.exists() and not a.exists() and not b.exists()
    results.append('missing invocation invalidates prior publication')
    old=good()
    oldsum=sums.read_text(); sums.write_text('old manifest\n'); assert run(old,True).returncode!=0; sums.write_text(oldsum)
    orig=b.read_bytes(); b.write_bytes(orig[:-1]); assert run(old,True).returncode!=0; b.write_bytes(orig)
    results.append('altered SHA manifest and shortened alias rejected')
    old=good(); next_id=token(); old_marker=marker.read_bytes(); b.unlink()
    assert run(old,True).returncode!=0
    marker.write_bytes(old_marker)
    assert run(next_id,True).returncode!=0
    results.append('partial publication and reintroduced prior marker rejected')
    old=good(); original=(game/'bank0.asm').read_bytes(); (game/'bank0.asm').write_text('invalid opcode abc\n')
    assert run(token()).returncode!=0
    assert not marker.exists() and not a.exists() and not b.exists() and not sums.exists()
    assert not list((build/'arrow_halo_romdev4').glob('bank*.bin'))
    assert not list((build/'arrow_halo_romdev4').glob('bank*.lst'))
    assert not list((build/'arrow_halo_romdev4').glob('DASM*.log'))
    assert run(old,True).returncode!=0
    (game/'bank0.asm').write_bytes(original)
    results.append('success then assembler error: both ROMs, manifest, marker invalid; old check fails')
    old=good(); badenv=env.copy(); badenv['PATH']='/usr/bin:/bin'
    assert run(token(),env0=badenv).returncode!=0
    assert not marker.exists() and not a.exists() and not b.exists() and run(old,True).returncode!=0
    results.append('missing assembler rejected and prior publication invalidated')
    old=good(); fake=root/'fakebin'; fake.mkdir(); exe=fake/'dasm'
    exe.write_text('#!/bin/sh\nfor a in "$@"; do case "$a" in -o*) o=${a#-o};; esac; done\nprintf x > "$o"\n'); exe.chmod(0o755)
    badenv['PATH']=str(fake)+':/usr/bin:/bin'
    assert run(token(),env0=badenv).returncode!=0
    assert not marker.exists() and not a.exists() and not b.exists()
    results.append('short 1-byte bank rejected, no readiness')
    old=good(); original_script=script.read_text(); script.write_text(original_script.replace('533204f6090ecdf2d55092564e9fd737e6a9d7dbb3809ce9dd74e722704f3509','0'*64))
    assert run(token()).returncode!=0
    assert not marker.exists() and not a.exists() and not b.exists()
    script.write_text(original_script)
    results.append('incorrect pinned SHA rejected, no readiness')
    old=good(); exe.write_text('#!/bin/sh\nexec sleep 30\n'); exe.chmod(0o755)
    p=subprocess.Popen(['python3',str(script),'--invocation',token()],env=badenv,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
    time.sleep(.5); assert p.poll() is None
    os.killpg(p.pid,signal.SIGKILL); p.wait()
    assert not marker.exists() and not a.exists() and not b.exists() and run(old,True).returncode!=0
    results.append('SIGKILL during DASM: marker and both old aliases absent; consumer refuses')
    old=good(); marker.unlink(); assert run(old,True).returncode!=0
    results.append('missing completion marker refused')
print('\n'.join(results))
