"""Directed native Stella pose evidence; no code patches or redraw to create a screenshot."""
import argparse, hashlib,json,subprocess,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from front import start

def sha(p):
 return hashlib.sha256(Path(p).read_bytes()).hexdigest()

ap=argparse.ArgumentParser()
ap.add_argument('--observer',type=Path,required=True)
ap.add_argument('--base',type=Path,required=True)
ap.add_argument('--candidate',type=Path,required=True)
ap.add_argument('--references',type=Path,required=True)
ap.add_argument('--out',type=Path,required=True)
ap.add_argument('--worker',nargs=2)
args=ap.parse_args()
out=args.out; originals=out/'native-full'; originals.mkdir(parents=True,exist_ok=True)
areas=(62,85,98,136)
assert args.base.stat().st_size==args.candidate.stat().st_size==16384
K=[('step-a','Steg A'),('step-b','Steg B'),('warning','Varning'),('slash','Svärdshugg'),('defeated','Besegrad')]
R=[('neutral','Neutral'),('draw','Spänner'),('release','Släpp')]
common={0x80:116,0x81:92,0x82:1,0x8d:8,0x8e:0,0x9e:0,0x9f:0,0xa0:0,0xab:0,0xaf:80,0xb0:0,0xb1:0,0xb3:0,0xb4:0,0xb5:5,0xbe:0,0xac:1,0xd0:80,0xd1:88,0xd2:0,0xd3:0,0xd4:0,0xd5:0,0xd6:0,0xdc:0,0xde:80,0xdf:88,0xe0:0,0xe1:0,0xe2:0,0xe3:0,0xe4:0,0xe5:0,0xe8:82,0xf1:1}
rows=[]
crop={}
def count(img):
 p=img.crop(areas)
 from collections import Counter
 c=Counter(p.get_flattened_data())
 attrs=[]
 for color,n in c.most_common():
  if color==(0,0,0): continue
  mask=Image.new('L',p.size);mask.putdata([255 if z==color else 0 for z in p.get_flattened_data()])
  box=mask.getbbox()
  attrs.append({'rgb':color,'pixel_count':n,'bbox':tuple(v+areas[i%2] for i,v in enumerate(box)),'width_color_clocks':box[2]-box[0],'height_raster_lines':box[3]-box[1]})
 return attrs
if args.worker:
 for tag,mode in [args.worker]:
  path=args.base if tag=='base' else args.candidate
  m=start(args.observer,path,out)
  for _ in range(12):m.tick()
  if mode=='EXPERT':m.tick(8);m.tick()
  m.tick(1)
  for _ in range(4):m.tick()
  assert bool(m.ram()[6]&32)==(mode=='EXPERT')
  def capture(actor,pose,side,values):
   for j in range(3):
    for a,v in (common|values).items():m.set(a,v)
    regs=m.tick()
   assert m.raster[-1]==262, (tag,mode,actor,pose,side,m.raster[-1])
   z=m.img(); name=f'{tag}-{mode}-{actor}-{pose}-{side}.png'
   assert z.size==(160,228)
   z.save(originals/name)
   known=count(z)
   assert known, (actor,pose,side,regs.hex())
   assert len(known)==1, ('unexpected color in diagnostic crop',tag,mode,actor,pose,side,known)
   rows.append({'rom_variant':tag,'mode':mode,'actor':actor,'pose':pose,'side':side,'raster':m.raster[-1],'image':name,'sha256':sha(originals/name),'color_clusters_in_crop':known,'RAM_after':regs.hex()})
   crop[tag,mode,actor,pose,side]=z.crop(areas)
  for side in ('R','L'):
   f=0 if side=='R' else 8
   px=116 if side=='R' else 44
   for actor in ('knight','boss'):
    for idx,(p,label) in enumerate(K):
     w=8 if idx==2 else 0
     h=8 if idx==3 else 0
     hp=0x8e if idx==4 else (12 if actor=='boss' else 4)
     fd=f|(4 if idx==1 else 0)
     d={0x80:px,0xa5:fd,0xb0:(hp if hp&128 else w),0xb1:h,0xd2:w,0xd3:h,0xd5:hp,0xd6:fd}
     if actor=='boss':d[0xb5]=1;d[0xf1]=0x0d
     capture(actor,p,side,d)
   for i,(p,label) in enumerate(R):
    capture('ranger',p,side,{0x80:px,0xe4:2,0xe3:1|f,0xe0:8 if i==1 else 0,0xe1:8 if i==2 else 0,0xb0:8 if i==1 else 0,0xb1:8 if i==2 else 0,0xa5:f})
  for lv in (1,2,3):
   capture('skraun',f'nivå-{lv}','R',{0x80:80,0x81:88,0x82:lv,0x8e:0,0xe8:200})
  m.close()
if args.worker:
 (out/('rows-'+'-'.join(args.worker)+'.json')).write_text(json.dumps(rows,ensure_ascii=False))
 sys.exit(0)
for tag in ('base','candidate'):
 for mode in ('CLASSIC','EXPERT'):
  subprocess.run([sys.executable,__file__,*sys.argv[1:],'--worker',tag,mode],check=True)
  result=json.loads((out/f'rows-{tag}-{mode}.json').read_text())
  rows.extend(result)
  for rec in result:
   crop[tag,mode,rec['actor'],rec['pose'],rec['side']]=Image.open(originals/rec['image']).crop(areas)
(out/'NATIVE_POSE_MANIFEST.json').write_text(json.dumps({'observer_sha256':sha(args.observer),'base_sha256':sha(args.base),'candidate_sha256':sha(args.candidate),'reference_SHA256':{f.name:sha(f) for f in args.references.glob('*.png')},'role':'DIAGNOSTIC_RAM_FIXTURE / NATIVE STELLA / NOT NATURAL GAMEPLAY','native_crop_LTRB':areas,'proof':rows},indent=2,ensure_ascii=False)+'\n')

def f(sz,b=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',sz)
def header(img,title,subtitle):
 d=ImageDraw.Draw(img);d.text((24,16),title,font=f(28,True),fill='white')
 d.text((25,55),subtitle,font=f(14),fill='#b5c5d6')
 return d
ref={}
for k in ('boss','knight'):
 p=next(args.references.glob('*'+('Bossriddaren' if k=='boss' else '_Riddaren_')+'*.png'))
 ref[k]=Image.open(p).convert('RGB')
ref['ranger']=Image.open(next(args.references.glob('ranger*.png'))).convert('RGB')
def stage(im,shape,x,y,scale):
 p=shape.resize((shape.width*scale,shape.height*scale),Image.Resampling.NEAREST); im.paste(p,(x,y))
for who,desc,poses in [('knight','Riddaren',K),('boss','Bossriddaren',K),('ranger','Rangern',R)]:
 nc=len(poses); W=max(950,208+158*nc)
 H=960 if nc==5 else 900
 im=Image.new('RGB',(W,H),'#11151d'); d=header(im,desc+' i Stella','Utvecklingsprov · riktade emulatorlägen, inte naturligt gameplay · bara utsnitt och heltalsförstoring')
 refim=ref[who]
 if who=='ranger':
  offset=25
  for i in range(6):
   q=refim.crop((0,i*105,94,(i+1)*105)); im.paste(q,(offset+i*104,84))
  d.text((665,115),'Originalreferens',font=f(14,True),fill='#b5c5d6')
  ystart=211
 else:
  refim.thumbnail((W-50,205))
  im.paste(refim,(25,84))
  d.text((25,86+refim.height),'Originalreferens',font=f(14),fill='#b5c5d6')
  ystart=near=116+refim.height
 for j,(_,label) in enumerate(poses):
  d.text((222+j*158,ystart+13),label,anchor='ma',font=f(14,True),fill='white')
 sub=[('base','R','Fryst bas · höger'),('candidate','R','Ny · höger'),('base','L','Fryst bas · vänster'),('candidate','L','Ny · vänster')]
 for i,(tag,side,caption) in enumerate(sub):
  y=ystart+38+i*151
  head,tail=caption.split(' · '); d.text((25,y+31),head,font=f(16,True),fill='white'); d.text((25,y+56),tail.capitalize(),font=f(14),fill='#b5c5d6')
  for j,(p,_) in enumerate(poses):stage(im,crop[tag,'CLASSIC',who,p,side].crop((5,7,32,49)),178+j*158,y,3)
 im.save(out/f'{who.upper()}_NATIVE_REFERENS.png')

im=Image.new('RGB',(1050,607),'#11151d');d=header(im,'Storleken i faktisk NTSC-rendering','Samma Stella-skala: fyra bildpunkter per färgklocka och per rasterrad. CLASSIC, riktade prov.')
items=[('skraun','nivå-1','Skraun 1'),('skraun','nivå-2','Skraun 2'),('skraun','nivå-3','Skraun 3'),('knight','step-a','Riddare'),('ranger','neutral','Ranger'),('boss','step-a','Bossriddare')]
for j,(who,p,label) in enumerate(items):
 x=25+j*169
 for i,tag in enumerate(('base','candidate')):
  y=111+i*233
  d.text((x+65,y+(0 if i==0 else -2)),label if i==0 else 'Ny',anchor='ma',font=f(17,True),fill='white')
  stage(im,crop[tag,'CLASSIC',who,p,'R'],x,y+21,4)
im.save(out/'SAMMA_SKALA_NATIVE.png')
print(json.dumps({'count':len(rows),'raster':'all 262','observer_sha256':sha(args.observer),'tested_ROM_sha256':sha(args.candidate),'path':str(out)},ensure_ascii=False))
