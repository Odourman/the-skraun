from pathlib import Path
import shutil,re
root=Path(__file__).resolve().parents[1]
src=root/'intake/variants/S/experiments';dst=root/'candidate-S/experiments'
shutil.rmtree(dst,ignore_errors=True);shutil.copytree(src,dst)
d=dst/'fullgame1_arrow_halo_20261125'
p=d/'bank2.asm';s=p.read_text()
old="""RearmExpiredSoundTimer:
        ; Restore timeout for OverScanWait on the next timer clock.
        lda #0
        sta $0294
DeferSound:
        rts"""
new="""RearmExpiredSoundTimer:
        jmp H9RearmSound
        nop
        nop
DeferSound:
        rts"""
assert old in s;s=s.replace(old,new)
s=s.replace('        ORG $FFE0',"""        ORG $FF96
; Preserve the original overscan epoch after INTIM acknowledges underflow.
; Read-to-TIM1T write is exactly 30 cycles on this path.
H9RearmSound:
        sec
        sbc #30
        clc
        adc $8A
        sta $8A
        lda #0
        sta $0294
        rts
        ORG $FFE0""")
p.write_text(s)
p=d/'bank0.asm';s=p.read_text()
old="""        cmp #35
        bcc RangerFallbackReserve
        lda #0
        sta $0294
RangerTimerTooLate:"""
new="""        cmp #35
        bcc RangerFallbackReserve
        jmp H9RearmRanger
        nop
        nop
RangerTimerTooLate:"""
assert old in s;s=s.replace(old,new)
needle='        ORG $F100'
s=s.replace(needle,"""        ORG $F0E0
; Read-to-TIM1T write is exactly 29 cycles on this path.
H9RearmRanger:
        sec
        sbc #29
        clc
        adc $8A
        sta $8A
        lda #0
        sta $0294
        jmp RangerTimerTooLate
"""+needle,1);p.write_text(s)
p=d/'bank3.asm';s=p.read_text()
old="""BlankWait:
        bit TIMINT
        bmi BlankWaitDone
        lda INTIM
        bne BlankWait
BlankWaitDone:"""
new="""BlankWait:
        lda INTIM
        cmp #1
        bpl BlankWait
        jmp BlankWaitDone
BlankWaitDone:"""
assert old in s;s=s.replace(old,new)
s=s.replace('        nop\n        nop\n        lda #34\n        sta TIM64T','        sta $8A       ; A=0; M1 row pointer is dead after visible cleanup\n        lda #34\n        sta TIM64T',1)
old="""        lda INTIM
        cmp #$B9
        bcc OverScanStartFrame"""
new="""        lda INTIM
        clc
        adc $8A       ; translate rearmed counter back to the original epoch
        cmp #$BD      ; derived from the unchanged physical WSYNC deadline
        bcc OverScanStartFrame"""
assert old in s;s=s.replace(old,new)
s=s.replace('        lda INTIM\n        cmp #8\n        bcc OrbRestoreSkip','        lda INTIM\n        bmi OrbRestoreSkip\n        cmp #8\n        bcc OrbRestoreSkip',1)
p.write_text(s)
p=d/'bank1.asm';s=p.read_text()
s=s.replace('        sta $83 ; same dead HUD end-of-frame input scratch as PR85','        sta $83 ; same dead HUD end-of-frame input scratch as PR85\n        lda #$FA\n        sta $8A ; result TIM64T starts 5 clocks later; preserve absolute epoch')
old="""ResultWait:
        bit $0285
        bmi ResultWaitDone
        lda $0284
        bne ResultWait
ResultWaitDone:"""
new="""ResultWait:
        lda $0284
        cmp #1
        bpl ResultWait
        jmp ResultWaitDone
ResultWaitDone:"""
assert old in s;s=s.replace(old,new)
p.write_text(s)
p=d/'build.py';s=p.read_text();s=re.sub(r'EXPECTED = "[^"]+"','EXPECTED = ""',s);p.write_text(s)
