from pathlib import Path
import hashlib,subprocess,re,sys,os
base=Path('base/XXVI_A');root=Path('variants');raw=(base/'rom.bin').read_bytes();assert hashlib.sha256(raw).hexdigest()=='a9f33c90fb56089353e32a67c2eb39a774a5d97f5ed4a2c226762572fc60631c'
source=(base/'bank3.asm').read_text();
def one(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def mask(s,rows):
 assert len(rows)==52
 return re.sub(r'(AuraL3:\n)        dc.b [^\n]+',r'\g<1>        dc.b '+','.join('$%02X'%r for r in rows),s,count=1)
def setup(s,mode,offset,rows):
 s=mask(s,rows);s=one(s,'AuraSize: dc.b 0,5,7,7','AuraSize: dc.b 0,5,7,'+str(mode));s=one(s,'AuraInputHalf: dc.b 0,8,14,32','AuraInputHalf: dc.b 0,8,14,'+str(offset));a=s.index('        ; L3: alternate original');b=s.index('AuraClip:',a)
 return s[:a]+'''        ; XXVII experiment: no parity-dependent visual mask. L1/L2 clip unchanged.
        jmp AuraDone
'''+s[b:]
# Centered symmetric 32-clock ellipse, with original height.
# Full vertical extent kept; negative control for insufficient horizontal reach.
def oval():
 import math
 rows=[]
 for y in range(52):
  r=4*math.sqrt(max(0,1-((y-25.5)/26)**2));half=max(1,min(4,round(r)));bits=0
  for x in range(4-half,4+half):
   if y<3 or y>=49 or x in (4-half,3+half):bits|=1<<(7-x)
  rows.append(bits)
 return rows
# two 8-clock medium copies; the repeated mask is mirrored horizontally.
# Outer rails with sparse dashes; shape intentionally evaluated, not promoted.
rows2=[0xff if y<3 or y>=49 else 0x81 if y%4<2 else 0 for y in range(52)]
rows4=[0x81 if y<3 or y>=49 else 0x18 if y%4<2 else 0 for y in range(52)]
# D: four repeated 8-clock dash columns using P0 and M0 16 clocks apart.
# The width=56 and center matches the existing union. Straight dashed cage,
# no artificial collision changes. Try using already calculated GRP0 bit1 as ENAM0.
rowsD=[0xff if y<3 or y>=49 or y%8<3 else 0 for y in range(52)]
variants={'BASE':source,'A_quad32':setup(source,7,20,oval()),'B_medium40':setup(source,2,24,rows2),'C_wide72':setup(source,4,40,rows4)}
s=setup(source,0x32,32,rowsD)
# L3 only: unlock missile, position at P0+16 (two medium copies).
# RESMP0 locks/suppresses M0 during other levels; prove absence in tests.
s=one(s,'        sta ENAM0\n        sta $0B','        sta ENAM0\n        lda #2\n        sta RESMP0\n        lda #0\n        sta $0B')
s=one(s,'        jmp AuraDone\nAuraClip:','        lda #0\n        sta RESMP0\n        jmp AuraDone\nAuraClip:')
s=one(s,'        jsr PositionP0\n        lda ArrowRowPtr','        jsr PositionP0\n        jsr LabPositionM0\n        lda ArrowRowPtr')
s=one(s,'        sta HMP0\n        jsr RestoreOrbIfVisible','        sta HMP0\n        sta HMM0\n        jsr RestoreOrbIfVisible')
s=one(s,'Visible:\n        sta WSYNC\n        sta GRP0','Visible:\n        sta WSYNC\n        sta GRP0\n        sta ENAM0')
s=one(s,'PairSecond:\n        sta WSYNC\n        sta GRP0','PairSecond:\n        sta WSYNC\n        sta GRP0\n        sta ENAM0')
s=one(s,'        sta HMOVE\n        sta GRP0\n        ldy WorldPFIndex,x','        sta HMOVE\n        sta GRP0\n        sta ENAM0\n        ldy WorldPFIndex,x')
s=one(s,'        dex\n        sta WSYNC\n        sta GRP0\n        ldy WorldPFIndex,x','        dex\n        sta WSYNC\n        sta GRP0\n        sta ENAM0\n        ldy WorldPFIndex,x')
s=one(s,'        ORG $FF01\n        ds $FF61-*,0','''        ORG $FF01
LabPositionM0:
        lda Level
        cmp #3
        bne LabM0Done
        lda HaloFrames
        beq LabM0Done
        lda RenderX
        clc
        adc #16
        sta WSYNC
        sec
LabM0Loop:
        sbc #15
        bcs LabM0Loop
        eor #7
        asl
        asl
        asl
        asl
        sta HMM0
        sta RESM0
LabM0Done:
        rts
        ds $FF61-*,0''')
# Move offscreen ball-width subroutine into unused FF01..FF61 gap to recover 26 bytes.
a=s.index('SetBallWidth:\n');b=s.index('RasterWorldColors:',a);routine=s[a:b];s=s[:a]+s[b:];s=one(s,'        ORG $FF01\nLabPositionM0:', '        ORG $FF01\n'+routine+'LabPositionM0:')
s=one(s,"        ds $FFB0-*,0","        ds $FFB4-*,0")
variants['D_hybrid56']=s
# Center correction after first physical measurements (not assumed source geometry).
variants['A2_quad32']=setup(source,7,16,oval())
variants['B2_medium40']=setup(source,2,19,rows2)
variants['C2_wide72']=setup(source,4,35,rows4)
# D2 reuses FF01 only after off-pointer relocation. The actual arena index is
# 0..92 (color sentinel rows skip pointer reads); F941..F99D is all zero.
# Retain the F900 pre-guard and the active M1 pointer unchanged.
s=one(s,'AuraInputHalf: dc.b 0,8,14,32','AuraInputHalf: dc.b 0,8,14,27')
s=one(s,'        adc #16\n        sta WSYNC\n        sec\nLabM0Loop:', '        adc #17\n        sta WSYNC\n        sec\nLabM0Loop:')
for label,ptr in [('MissileRowOff','ArrowRowPtr'),('SelectOrbZero','OrbRowPtr'),('OrbRestoreSkip','OrbRowPtr')]:
 a=s.index(label+':');b=s.index('        sta '+ptr+'+1',a)+len('        sta '+ptr+'+1')
 t=s[a:b];assert ('#$FF' in t);t=t.replace('lda #$01','lda #$41').replace('lda #1\n','lda #$41\n').replace('lda #$FF','lda #$F9');s=s[:a]+t+s[b:]
variants['D2_hybrid56']=s
variants['D3_dense56']=mask(s,[0xff]*52)
for name,s in variants.items():
 d=root/name;d.mkdir(exist_ok=True)
 for n in range(4):
  p=d/f'bank{n}.asm';p.write_bytes((base/f'bank{n}.asm').read_bytes() if n!=3 else s.encode());
  for i in range(2):
   cmd=['dasm',str(p),'-f3',f'-o{d}/bank{n}-{i}.bin',f'-l{d}/bank{n}-{i}.lst',f'-s{d}/bank{n}-{i}.sym'];r=subprocess.run(cmd,capture_output=True,text=True);(d/f'build{n}-{i}.log').write_text(' '.join(cmd)+'\n'+r.stdout+r.stderr)
   if r.returncode:print(name,'FAIL',r.stdout[-3000:],flush=True);break
  if r.returncode:break
  assert (d/f'bank{n}-0.bin').read_bytes()==(d/f'bank{n}-1.bin').read_bytes()
 if r.returncode:continue
 b=b''.join((d/f'bank{n}-0.bin').read_bytes() for n in range(4));assert len(b)==16384
 (d/'rom.bin').write_bytes(b);print(name,hashlib.sha256(b).hexdigest(),sum(a!=v for a,v in zip(b,raw)),flush=True)
 if name=='BASE':assert b==raw
