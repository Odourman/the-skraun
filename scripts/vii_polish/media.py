"""Build comparison clips from actual captured, unscaled Stella buffers."""
from pathlib import Path
import json, subprocess,sys
root,dest=map(Path,sys.argv[1:])
dest.mkdir(exist_ok=True,parents=True)
import tempfile
with tempfile.TemporaryDirectory() as tmp:
    tmp=Path(tmp)
    parts=[]
    for l in (1,2,3):
        tags=[]
        for v in ('control','candidate'):
            probe=root/v/'probe'
            item=next(s for s in json.loads((probe/'RESULTS.json').read_text()) if s['case']=='double' and s['level']==l and s['same_Y'])
            width,height=item['geometry']
            assert width*height*4==(probe/f'double_L{l}_Y88/00.bgra').stat().st_size
            output=tmp/f'{v}_{l}.mp4'
            files=sorted((probe/f'double_L{l}_Y88').glob('*.bgra'))
            args=['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','bgr0','-video_size',f'{width}x{height}',
                  '-framerate','6','-i','-','-vf',f'scale=480:360:flags=neighbor,setsar=1,drawtext=text={v} L{l}:x=12:y=10:fontcolor=white:fontsize=20',
                  '-c:v','libx264','-pix_fmt','yuv420p',str(output)]
            subprocess.run(args,input=b''.join(p.read_bytes() for p in files),check=True)
            tags.extend(['-i',str(output)])
        pair=tmp/f'pair{l}.mp4'
        subprocess.run(['ffmpeg','-v','error','-y',*tags,'-filter_complex','hstack=inputs=2',
                        '-c:v','libx264','-pix_fmt','yuv420p',str(pair)],check=True)
        parts.append(f"file '{pair}'\n")
    (tmp/'list.txt').write_text(''.join(parts))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(tmp/'list.txt'),'-c','copy',
                    str(dest/'THE_SKRAUN_VII_KNOCKBACK_10X_SLOW.mp4')],check=True)
