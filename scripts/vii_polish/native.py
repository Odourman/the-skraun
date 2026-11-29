"""Individually measure three directed PR81 raster fixtures in native Stella."""
from pathlib import Path
import json, os, re, shutil, subprocess, sys, time
root=Path(sys.argv[1]).resolve()
root.mkdir(exist_ok=True)
source=Path(sys.argv[2]).resolve()
for i,variant in enumerate(("control","candidate")):
    d=root/variant/"native"
    d.mkdir(exist_ok=True)
    rom=d/"skraun.bin"
    build=root/variant/"build/arrow_halo_romdev4"
    shutil.copyfile(build/"THE_SKRAUN_FULLGAME1_ARROW_HALO_F6_NTSC.bin",rom)
    for ext in ("sym","lst"): shutil.copyfile(build/f"bank3.{ext}",rom.with_suffix(f".{ext}"))
    display=f":{97+i}"
    env=dict(os.environ, DISPLAY=display, XDG_CONFIG_HOME=str(d/"config"), SDL_AUDIODRIVER="dummy")
    with (d/"xvfb.log").open("w") as xvlog, (d/"stella.log").open("w") as stlog:
        xv=subprocess.Popen(["Xvfb",display,"-ac","-screen","0","1400x1000x24"],stdout=xvlog,stderr=xvlog)
        p=None
        try:
            time.sleep(.7)
            p=subprocess.Popen(["stella","-debug","-audio.enabled","0","-logtoconsole","1","-video","software",str(rom)],env=env,stdout=stlog,stderr=stlog)
            wid=subprocess.check_output(["xdotool","search","--sync","--onlyvisible","--pid",str(p.pid)],env=env,timeout=20).decode().splitlines()[0]
            time.sleep(2)
            current=subprocess.check_output(["xdotool","search","--onlyvisible","--pid",str(p.pid)],env=env,timeout=5).decode().splitlines()
            for handle in reversed(current):
                hit=subprocess.run(["xdotool","windowfocus",handle],env=env,capture_output=True,timeout=5)
                if hit.returncode==0:
                    break
            subprocess.run(["xdotool","mousemove","155","650","click","1"],env=env,check=True)
            def send(s):
                subprocess.run(["xdotool","type","--clearmodifiers","--delay","1",s],env=env,check=True)
                subprocess.run(["xdotool","key","Return"],env=env,check=True)
                time.sleep(.1)
            for level in (1,2,3):
                out=d/f"L{level}.txt"
                send("cls")
                send("exec "+str(source/f"setup-L{level}.script"))
                send("print sp")
                send("ram f0 c1 c2 c3 c4 c5 c6 c7 c8 c9 ca cb cc cd ce cf d1")
                for _ in range(16):
                    send("frame #1")
                    send("print _scanEnd")
                send("ram");send("print sp")
                send("saveSes "+str(out))
                time.sleep(.25)
                raw=out.read_text()
                points=[int(x) for x in re.findall(r"> print _scanEnd\s*\n[^\n]*?#(\d+)",raw)]
                assert points==[262]*16,(variant,level,points)
                assert "80: 50 58" in raw or re.search(r"^80: (?:[0-9a-f]{2} ){2}0"+str(level),raw,re.M), (variant,level,"RAM missing")
                stack=re.findall(r"^f0:\s+((?:[0-9a-f]{2}\s*){16})$",raw,re.M|re.I)
                changed=[]
                if stack:
                    sentinel=bytes.fromhex("c1 c2 c3 c4 c5 c6 c7 c8 c9 ca cb cc cd ce cf d1")
                    changed=[hex(0x1f0+j) for j,(a,b) in enumerate(zip(sentinel,bytes.fromhex(stack[-1]))) if a!=b]
                (d/f"L{level}.json").write_text(json.dumps(dict(raster=points,sentinel_modified=changed)))

        finally:
            if p is not None:p.terminate();p.wait(timeout=10)
            xv.terminate();xv.wait(timeout=10)
