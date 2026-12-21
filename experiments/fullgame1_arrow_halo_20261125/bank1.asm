; FULLGAME-1 F6 bank1: two distinct TIA audio channels with 12f envelopes
; Channel0 gets event $10..$90; channel1 event $A0..$F0.
; Request $BF: highest event priority in frame; voice state $EE/$EF:
; upper nibble = sound ID, lower nibble = remaining frames.
; Both voice bytes are located below hardware stack $F0-$FF.
; $EE was WorldShift only during map setup, after which it is reusable.
; $EF was AuxMode; actor init mailbox moves to $EB.
        processor 6502
AUDC0     = $15
AUDC1     = $16
AUDF0     = $17
AUDF1     = $18
AUDV0     = $19
AUDV1     = $1A
SoundReq  = $BF
SoundReq1 = $85  ; former SELECT cheat byte, independent audio queue
Voice0    = $EE
Voice1    = $EF
ScoreHi   = $AE
ScoreLo   = $AD
        SEG AudioCode
        ORG $F000
AudioCold:
        jmp ColdGateway
        nop
        nop
        nop
        include "boss_body_art.inc"
        ORG $F100
AudioEngine:
        lda SoundReq
        beq NoNewEvent0
        lda Voice0
        and #$0F
        beq AcceptVoice0
        lda Voice0
        and #$F0
        cmp SoundReq
        bcc AcceptVoice0
        bne NoNewEvent0
AcceptVoice0:
        lda SoundReq
        lsr
        lsr
        lsr
        lsr
        tax
        lda AudioLengths0,x
        ora SoundReq
        sta Voice0
NoNewEvent0:
        lda #0
        sta SoundReq
        lda SoundReq1
        beq NoNewEvent1
        cmp #$C0
        bne XXVNotLaunch
        ldx $E1          ; only a current release, never stale launch queue
        cpx #6
        bcc NoNewEvent1
XXVNotLaunch:
        cmp #$D0
        bne CheckVoice1
        bit $B3
        bpl CheckVoice1
        lda #$E0
        sta SoundReq1
CheckVoice1:
        lda Voice1
        and #$0F
        beq AcceptVoice1
        lda Voice1
        and #$F0
        cmp SoundReq1
        bcc AcceptVoice1
        bne NoNewEvent1
AcceptVoice1:
        lda SoundReq1
        lsr
        lsr
        lsr
        lsr
        tax
        lda AudioLengths1,x
        ora SoundReq1
        sta Voice1
NoNewEvent1:
        lda #0
        sta SoundReq1
        lda Voice0
        and #$0F
        beq MuteVoice0
        tay
        dec Voice0
        lda Voice0
        and #$F0
        lsr
        lsr
        lsr
        lsr
        tax
        lda AudioTypes0,x
        sta AUDC0
        cpx #6
        beq Melody0
        cpx #4
        beq Fall0
        tya
        bne Sweep0
Fall0:
        tya
        eor #15
Sweep0:
        lsr
        lsr
        clc
        adc AudioPitches0,x
        bne Pitch0
Melody0:
        lda AudioMelody,y
Pitch0:
        sta AUDF0
        lda AudioEnvelope,y
        sta AUDV0
        jmp TickVoice1
MuteVoice0:
        lda #0
        sta Voice0
        lda $9E
        beq Silence0
        ldx $82
        lda #12
        sta AUDC0
        lda #31
        sta AUDF0
        lda HumVolume,x
        bne Volume0
Silence0:
        lda #0
Volume0:
        sta AUDV0
TickVoice1:
        lda Voice1
        and #$0F
        beq MuteVoice1
        tay
        dec Voice1
        lda Voice1
        and #$F0
        lsr
        lsr
        lsr
        lsr
        tax
        lda AudioTypes1,x
        sta AUDC1
        tya
        cpx #13
        bcc Sweep1
        eor #15
Sweep1:
        lsr
        lsr
        clc
        adc AudioPitches1,x
        sta AUDF1
        lda AudioEnvelope,y
        cpx #11
        bne VolumeVoice1
        cpy #9
        bcs VolumeVoice1
        cpy #6
        bcc VolumeVoice1
        lda #0
VolumeVoice1:
        sta AUDV1
        jmp AudioReturn
MuteVoice1:
        lda #0
        sta Voice1
        lda Voice0
        beq Silence1
        lda $9E
        beq Silence1
        ldx $82
        lda #12
        sta AUDC1
        lda #31
        sta AUDF1
        lda HumVolume,x
        bne VolumeIdle1
Silence1:
        lda #0
VolumeIdle1:
        sta AUDV1
AudioReturn:
        jmp AudioBankReturn
; New event IDs use old mailbox byte ordering: higher ID wins.
; ch0: launch 1, shield 2, hit 3, death 4, upgrade 5, clear 6, extra life 7, Ranger draw 8, start F.
; ch1: swing A, telegraph B, injury D, life loss E, Game Over F.
AudioTypes0:
        dc.b 0,4,1,8,8,4,4,4,12,0,0,0,0,0,0,4
AudioPitches0:
        dc.b 0,5,12,20,13,15,8,5,18,0,0,0,0,0,0,14
AudioLengths0:
        dc.b 0,3,4,4,8,12,15,14,12,0,0,0,0,0,0,10
AudioTypes1:
        dc.b 0,0,0,0,0,0,0,0,0,0,3,1,4,12,12,12
AudioPitches1:
        dc.b 0,0,0,0,0,0,0,0,0,0,6,26,5,15,21,27
AudioLengths1:
        dc.b 0,0,0,0,0,0,0,0,0,0,4,11,3,9,13,15
AudioEnvelope:
        dc.b 0,1,2,3,4,5,6,7,8,9,10,10,10,10,10,10
AudioMelody:
        dc.b 12,12,12,12,12,12,15,15,15,15,15,19,19,19,19,19
HumVolume:
        dc.b 0,4,7,10
        ORG $F299
BossFlank:
        ; The same side of the player's Y axis is held during an arc.
        ; Select inward near the arena boundaries. A cast can prompt a
        ; finite wider sidestep; the next phase still commits to pursuit.
        lda $81
        cmp #54
        bcc BossFlankDown
        cmp #132
        bcs BossFlankUp
        cmp $D1
        bcc BossFlankDown
BossFlankUp:
        sec
        sbc #17
        ldy $A0
        beq BossFlankY
        sbc #7
        bcs BossFlankY
BossFlankDown:
        clc
        adc #17
        ldy $A0
        beq BossFlankY
        adc #7
BossFlankY:
        sta $EB
        jmp BossMotion
BossPlanChoices:
        ; A player can stand closer to the top/bottom edge than the boss.
        ; Do not stare at the wall. Alternate two legal approach points
        ; while still permitting the original guard/strike test every tick.
        lda $81
        cmp #29
        bcc BossEdgeWatch
        cmp #159
        bcs BossEdgeWatch
        jmp BossLaneChoices
BossEdgeWatch:
        lda $8D
        and #$20
        beq BossWatchPress
        lda $81
        bne BossWatchStore
BossWatchPress:
        lda #88
BossWatchStore:
        sta $EB
        lda $80
        cmp #72
        bcc BossWatchLeft
        cmp #89
        bcs BossWatchRight
        lda $8D
        and #$40
        beq BossWatchLeft
BossWatchRight:
        lda #92
        bne BossWatchX
BossWatchLeft:
        lda #68
BossWatchX:
        sta $E8
        jmp BossMotion
        ORG $F300
        MAC HudCombineRow
        lda {1} + {3} * 10,x
        ora {2} + {3} * 10,y
        sta {4}
        ENDM

HudPrepare:
        bit $9F
        bpl HudScore
        jmp HudFire
HudScore:
        ; Split each packed BCD score byte once. Row tables already have
        ; the glyph bits in PF1/PF2 order, so rendering needs no bit shifts.
        lda ScoreHi
        and #$0F
        tay
        lda ScoreHi
        lsr
        lsr
        lsr
        lsr
        tax
        HudCombineRow HudPF1High,HudPF1Low,0,$90
        HudCombineRow HudPF1High,HudPF1Low,1,$91
        HudCombineRow HudPF1High,HudPF1Low,2,$92
        HudCombineRow HudPF1High,HudPF1Low,3,$93
        HudCombineRow HudPF1High,HudPF1Low,4,$94
        lda ScoreLo
        and #$0F
        tay
        lda ScoreLo
        lsr
        lsr
        lsr
        lsr
        tax
        HudCombineRow HudPF2High,HudPF2Low,0,$E9
        HudCombineRow HudPF2High,HudPF2Low,1,$EA
        HudCombineRow HudPF2High,HudPF2Low,2,$EB
        HudCombineRow HudPF2High,HudPF2Low,3,$9A
        HudCombineRow HudPF2High,HudPF2Low,4,$9B
        jmp PrepareHaloColor

        ORG $F372
BossLead:
        ; A 16-frame sample-and-hold does not inspect joystick input.
        lda $8D
        and #$0F
        bne LeadReady
        ldy #0
        lda $D7
        beq LeadRemember
        lda $80
        cmp $D7
        beq LeadRemember
        ldy #8
        bcs LeadRemember
        ldy #$F8
LeadRemember:
        sty $D8
        lda $80
        sta $D7
LeadReady:
        lda $E8
        clc
        adc $D8             ; player stays x>=8 and x<=153: no wrap
        sta $E8
        jmp BossMotion
        ORG $F400
PrepareHaloColor:
        lda #0
        sta $F5          ; REFP0 is already cleared by bank3 NewHaloSetup before any visible write
        lda $9E
        beq PlayerSilver
        jsr RangerGapCache
        lda $9F
        and #3
        bne XVIIConnectedGold
        lda $E3
        bpl XVIIUnconnectedGold
        lda $E2
        cmp #15
        beq XVIIConnectedGold
XVIIUnconnectedGold:
        lda $9E
        and #2
        ora #$1A
        bne WritePlayerColor
XVIIConnectedGold:
        lda #$1E
        bne WritePlayerColor
PlayerSilver:
        lda #$0E
SelectPlayerShade:
        ldx $B3
        beq WritePlayerColor
        tay
        lda $8D
        and #4
        beq FullPlayerShade
        tya
        and #$F8
        bne WritePlayerColor
FullPlayerShade:
        tya
WritePlayerColor:
        sta $06
        jmp HudExitToGraphics

HudFire:
        lda #50
        sta $84
        ; FIRE uses the existing left HUD glyph positions.
        lda #$EE
        sta $90
        lda #$84
        sta $91
        lda #$C4
        sta $92
        lda #$84
        sta $93
        lda #$8E
        sta $94
        lda #$77
        sta $E9
        lda #$15
        sta $EA
        lda #$73
        sta $EB
        lda #$15
        sta $9A
        lda #$75
        sta $9B
        jmp PrepareHaloColor

        ORG $F4A9
BossWaitReturn:
        bit $FFF6            ; $F4AC bank0 is XVICorpseDone RTS
        ORG $F4C5
BossPlan:
        lda $D5              ; alive and not a corpse
        beq BossStock
        bmi BossStock
        lda $D2
        ora $D3
        ora $D4
        ora $A0              ; don't add planner cost to halo/contact work
        bne BossStock
        jmp BossPreflight
BossStock:
        sec
        jmp BossPlanReturn
        ORG $F500
; Five rows per table. Each row is indexed by BCD digit 0 through 9.
; Preserve the original score font and the TIA's opposite PF bit orders.
HudPF1High:
        dc.b $E0,$40,$E0,$E0,$A0,$E0,$E0,$E0,$E0,$E0
        dc.b $A0,$C0,$20,$20,$A0,$80,$80,$20,$A0,$A0
        dc.b $A0,$40,$E0,$E0,$E0,$E0,$E0,$20,$E0,$E0
        dc.b $A0,$40,$80,$20,$20,$20,$A0,$20,$A0,$20
        dc.b $E0,$E0,$E0,$E0,$20,$E0,$E0,$20,$E0,$E0
HudPF1Low:
        dc.b $0E,$04,$0E,$0E,$0A,$0E,$0E,$0E,$0E,$0E
        dc.b $0A,$0C,$02,$02,$0A,$08,$08,$02,$0A,$0A
        dc.b $0A,$04,$0E,$0E,$0E,$0E,$0E,$02,$0E,$0E
        dc.b $0A,$04,$08,$02,$02,$02,$0A,$02,$0A,$02
        dc.b $0E,$0E,$0E,$0E,$02,$0E,$0E,$02,$0E,$0E
HudPF2High:
        dc.b $07,$02,$07,$07,$05,$07,$07,$07,$07,$07
        dc.b $05,$03,$04,$04,$05,$01,$01,$04,$05,$05
        dc.b $05,$02,$07,$07,$07,$07,$07,$04,$07,$07
        dc.b $05,$02,$01,$04,$04,$04,$05,$04,$05,$04
        dc.b $07,$07,$07,$07,$04,$07,$07,$04,$07,$07
HudPF2Low:
        dc.b $70,$20,$70,$70,$50,$70,$70,$70,$70,$70
        dc.b $50,$30,$40,$40,$50,$10,$10,$40,$50,$50
        dc.b $50,$20,$70,$70,$70,$70,$70,$40,$70,$70
        dc.b $50,$20,$10,$40,$40,$40,$50,$40,$50,$40
        dc.b $70,$70,$70,$70,$40,$70,$70,$40,$70,$70

RangerGapCache:
        lda $82
        cmp #3
        bne RangerGapReady
        lda $E3               ; only present ordinary ranger can start an LOS check
        and #$F1
        cmp #1
        bne RangerGapReady
        lda $DF
        cmp #55               ; all worlds have empty physical Y 52..117
        bcc RangerGapReady    ; three rows of margin, even for one actor movement
        cmp #115
        bcs RangerGapReady
        lda $81
        cmp #55
        bcc RangerGapReady
        cmp #115
        bcs RangerGapReady
        inc $F5
RangerGapReady:
        rts
ReachSnapshot:
        ldx #$FF
        stx $A0             ; baseline P1 ink mask
        ldy #0
        lda $80
        sta $F4          ; rendered player X for overscan halo test
        lda $82          ; Level, taken before overscan
        clc
        adc #2           ; ordinary 3..5, right boss 6..8, left strike 0..2
        ldx $B5          ; KillsNeed = 1 exclusively on boss visits
        dex
        bne OrdinaryReach
        clc
        adc #3
        pha
        lda $80
        cmp $D0
        bcc WiderHaloRight
        sbc #8
        cmp $D0
        bcs StoreBossHaloX
        bcc UseBossAnchor
WiderHaloRight:
        adc #8
        cmp $D0
        bcc StoreBossHaloX
UseBossAnchor:
        lda $D0
StoreBossHaloX:
        sta $F4          ; expand the horizontal magic core by eight clocks, no Y change
        lda #$27
        sta $05
        ldx #0
        lda $B0          ; original SwordWarn snapshot
        bmi BossDefeatedArt
        bne BossWarning
        lda $B1
        bne BossStrike
        lda $A5
        bmi BossImpact
        and #4
        beq BossPose
        ldx #3
        bne BossPose
BossWarning:
        ldx #1
        bne BossPose
BossStrike:
        ldx #2
        bne BossPose
BossDefeatedArt:
        ldx #5
BossPose:
        lda BossPoseOffsets,x
        sta $B6
        lda #$FF
        sta $B7
BossArtDone:
        ldx $AF
        txa
        sec
        sbc #13
        tax
        lda $B1
        beq StoreBossX
        jsr BossEdgeInk
        lda $A5
        and #8
        bne BossHugLeftX
        inx
        inx
        inx
        inx
        jmp StoreBossX
BossHugLeftX:
        dex
        dex
        dex
        dex
StoreBossX:
        stx $AF
        pla
        ldx $B1
        beq BossContactReady
        jsr BossBladeVisibleOverlap
BossContactReady:
        ldy #$FC
StoreReach:
        sty $F3
        sta $F2
        jmp StageExitHud
OrdinaryReach:
        ldx $E4
        cpx #2               ; Ranger may use the shared original recoil: protect it
        beq StoreReach
        ldx $B6
        cpx #$A8            ; old XVIRecoilBytes at bank 3 $F6A8
        bne StoreReach
        ldx $B7
        cpx #$F6
        bne StoreReach
        ldx #$40            ; defeated knight in odd bytes, interleaved with boss
        stx $B6
        ldx #$FF
        stx $B7
        bne StoreReach
BossPoseOffsets: dc.b $00,$01,$20,$21,$20,$41
BossImpact:
        lda #$0E          ; distinct even if a wall blocks the physical displacement
        sta $07
        bne BossPose      ; ldx #0 earlier: retain the armored silhouette
BossP0Origins: dc.b 0,7,10,18
BossP0Widths: dc.b 0,8,16,32
BossP0Heights: dc.b 0,12,20,30
BossP0HalfHeight: dc.b 0,6,10,15
        ORG $F6BB
HudEntryFromGraphics:
        jmp ReachSnapshot
        ORG $F6C0
HudExitToGraphics:
        lda $FFF9

        ORG $F6E3
AudioEntryTrampoline:
        jmp AudioEngine
        ORG $F6EA
AudioBankReturn:
        lda $FFF8       ; bank2 next fetch $F6ED is an RTS

        ORG $F6F1
BossPlanReturn:
        bit $FFF6
        ORG $F6FE
        jmp ModeResultOrHUD
        ORG $F701
ResultPrepare:
        lda #0
        sta $09 ; COLUBK
        sta $0A ; CTRLPF
        sta $04
        sta $05
        sta $1D
        sta $1E
        sta $1F
        sta $25 ; VDELP0
        sta $26 ; VDELP1
        sta $27 ; VDELBL
        sta $1B
        sta $1C
        sta $1B
        sta $2B ; HMCLR
        sta $0D
        sta $0E
        sta $0F
        lda $AA
        bne ResultReal
        jmp ResultCold
ResultReal:
        jsr ResultRecord
        ldx #39
        lda #0
ResultClear:
        sta $C0,x
        dex
        bpl ResultClear
        lda $84
        ldx ScoreHi
        ldy ScoreLo
        jsr ResultUnpack
        lda #0
        sta $96 ; target row index
        jsr ResultNumber
        lda $BB
        ldx $99
        ldy $98
        jsr ResultUnpack
        lda #5
        sta $96
        jsr ResultNumber
        jsr ResultWait
        ldx #16
        jsr ResultBlank
        lda #$46
        sta $08
        ldx #0
        lda #5
        ldy #6
        jsr ResultStatic
        ldx #13
        jsr ResultBlank
        lda #$0E
        sta $08
        ldx #5
        lda #10
        ldy #4
        jsr ResultStatic
        ldx #4
        jsr ResultBlank
        lda #$2E
        sta $08
        ldx #0
        lda #5
        ldy #6
        jsr ResultDigits
        ldx #11
        jsr ResultBlank
        lda #$0E
        sta $08
        ldx #10
        lda #15
        ldy #4
        jsr ResultStatic
        ldx #4
        jsr ResultBlank
        lda #$2E
        sta $08
        ldx #5
        lda #10
        ldy #6
        jsr ResultDigits
        ldx #10
        jsr ResultBlank
        jmp ResultExit
ResultCold:
        ; Preserve original pre-init frame/phase and sampled FIRE at boot.
        inc $8D
        inc $86
        lda $3C
        bmi ResultColdReleased
        lda $86
        ora #$40
        sta $86
ResultColdReleased:
        jsr ResultWait
        ldx #193
        jsr ResultBlank
ResultExit:
        lda #0
        sta $83 ; same dead HUD end-of-frame input scratch as PR85
        lda #$FA
        sta $8A ; result TIM64T starts 5 clocks later; preserve absolute epoch
        lda #1
        sta $26 ; normal gameplay expects VDELP1=1
        jmp HudExitToGraphics
ResultWait:
        lda $0284
        cmp #1
        bpl ResultWait
        jmp ResultWaitDone
ResultWaitDone:
        sta $02
        lda #0
        sta $01
        rts
ResultRecord:
        lda $84
        cmp #50
        bcs ResultRecordDone
        cmp $BB
        bcc ResultRecordDone
        bne ResultRecordStore
        lda ScoreHi
        cmp $99
        bcc ResultRecordDone
        bne ResultRecordStore
        lda ScoreLo
        cmp $98
        bcc ResultRecordDone
        beq ResultRecordDone
ResultRecordStore:
        lda $84
        sta $BB
        lda ScoreHi
        sta $99
        lda ScoreLo
        sta $98
ResultRecordDone:
        rts
ResultUnpack:
        ; A is 5*top digit, X/Y packed BCD.
        pha
        txa
        and #15
        sta $92
        txa
        lsr
        lsr
        lsr
        lsr
        sta $91
        tya
        and #15
        sta $94
        tya
        lsr
        lsr
        lsr
        lsr
        sta $93
        pla
        ldx #0
ResultTopLoop:
        cmp #5
        bcc ResultTopDone
        sbc #5
        inx
        bne ResultTopLoop
ResultTopDone:
        stx $90
        rts
ResultNumber:
        lda #0
        sta $95
ResultNumberRow:
        ldy $96
        lda $90
        clc
        adc $95
        tax
        lda ResultD0_1,x
        ora $C0,y
        sta $C0,y
        lda ResultD0_2,x
        ora $CA,y
        sta $CA,y
        lda $91
        clc
        adc $95
        tax
        lda ResultD1_2,x
        ora $CA,y
        sta $CA,y
        lda $92
        clc
        adc $95
        tax
        lda ResultD2_2,x
        ora $CA,y
        sta $CA,y
        lda ResultD2_3,x
        ora $D4,y
        sta $D4,y
        lda $93
        clc
        adc $95
        tax
        lda ResultD3_3,x
        ora $D4,y
        sta $D4,y
        lda ResultD3_4,x
        ora $DE,y
        sta $DE,y
        lda $94
        clc
        adc $95
        tax
        lda ResultD4_4,x
        ora $DE,y
        sta $DE,y
        inc $96
        lda $95
        clc
        adc #10
        sta $95
        cmp #50
        bcc ResultNumberRow
        rts
        ; all active line loops page-aligned to bound branch/index timing.
        ORG $F8BE
BossNearX: dc.b 126,126,21,8,12,18,12,16,22
BossNearXP: dc.b 253,253,43,17,25,37,25,33,45
BossNearY: dc.b 126,126,12,6,9,12,6,9,12
BossNearYP: dc.b 253,253,25,13,19,25,13,19,25
        ORG $F900
ResultBlank:
        lda #0
ResultBlankLoop:
        sta $02
        sta $0D
        sta $0E
        sta $0F
        dex
        bne ResultBlankLoop
        rts
ResultStatic:
        sta $97
        sty $9A
ResultStaticLine:
        sta $02
        lda ResultS0,x
        sta $0D
        lda ResultS1,x
        sta $0E
        lda ResultS2,x
        sta $0F
        REPEAT 7
        nop
        REPEND
        lda ResultS3,x
        sta $0D
        lda ResultS4,x
        sta $0E
        lda ResultS5,x
        sta $0F
        dey
        bne ResultStaticLine
        inx
        ldy $9A
        cpx $97
        bne ResultStaticLine
        sta $02
        lda #0
        sta $0D
        sta $0E
        sta $0F
        rts
ResultDigits:
        sta $97
        sty $9A
ResultDigitsLine:
        sta $02
        lda #0
        sta $0D
        lda $C0,x
        sta $0E
        lda $CA,x
        sta $0F
        REPEAT 8
        nop
        REPEND
        lda $D4,x
        sta $0D
        lda $DE,x
        sta $0E
        lda #0
        sta $0F
        dey
        bne ResultDigitsLine
        inx
        ldy $9A
        cpx $97
        bne ResultDigitsLine
        sta $02
        lda #0
        sta $0D
        sta $0E
        sta $0F
        rts
        ORG $F989
BossPreflight:
        ; Preserve a stock warning whenever the same contact box applies.
        ; Use the signed differences folded around each threshold. Bounds
        ; of the physical actors prevent a 256-cycle modulo alias.
        ldy $F2
        lda $80
        sec
        sbc $D0
        clc
        adc BossNearX,y
        cmp BossNearXP,y
        bcs BossPreflightGo
        lda $81
        sec
        sbc $D1
        clc
        adc BossNearY,y
        cmp BossNearYP,y
        bcc BossStockJump
BossPreflightGo:
        lda $86
        and #$20
        bne BossExpertRoute
        lda $8D
        and #7
        cmp #4
        beq BossPlanWait
        cmp #6
        beq BossPlanWait
        bne BossPlanTargets
BossExpertRoute:
        ; Keep the original double-tempo path in the two press windows.
        ; When the player hugs an unreachable far edge, route continuously
        ; instead of leaving the stock boss stuck between tactic windows.
        lda $81
        cmp #29
        bcc BossPlanTargets
        cmp #159
        bcs BossPlanTargets
        lda $8D
        eor $F1
        and #$60
        beq BossStockJump
        cmp #$60
        beq BossStockJump
BossPlanTargets:
        lda $D0
        sta $E9
        lda $D1
        sta $EA
        lda $80
        sta $E8
        lda $81
        sta $EB
        jmp BossPlanChoices
BossStockJump:
        jmp BossStock
BossPlanWait:
        jmp BossWaitReturn
        ; Range tables are defined below from the original boss boxes.
        ORG $FA00
ResultS0:
        dc.b $C0,$40,$40,$40,$C0,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
ResultS1:
        dc.b $92,$2B,$BB,$AA,$AA,$03,$02,$03,$00,$03,$00,$00,$00,$00,$00
ResultS2:
        dc.b $1D,$05,$0D,$05,$1D,$DD,$44,$45,$45,$DD,$73,$15,$33,$15,$73
ResultS3:
        dc.b $C0,$40,$40,$40,$C0,$D0,$50,$D0,$50,$50,$70,$10,$70,$40,$70
ResultS4:
        dc.b $AB,$AA,$AB,$AA,$93,$38,$A0,$30,$A0,$B8,$E0,$40,$40,$40,$40
ResultS5:
        dc.b $0D,$14,$0C,$14,$15,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
ResultD0_1:
        dc.b $03,$01,$03,$03,$02,$03,$03,$03,$03,$03,$02,$03,$00,$00,$02,$02,$02,$00,$02,$02,$02,$01,$03,$03,$03,$03,$03,$00,$03,$03,$02,$01,$02,$00,$00,$00,$02,$00,$02,$00,$03,$03,$03,$03,$00,$03,$03,$00,$03,$03
ResultD0_2:
        dc.b $01,$00,$01,$01,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$00,$00,$01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$01,$01,$00,$00,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01
ResultD1_2:
        dc.b $1C,$08,$1C,$1C,$14,$1C,$1C,$1C,$1C,$1C,$14,$0C,$10,$10,$14,$04,$04,$10,$14,$14,$14,$08,$1C,$1C,$1C,$1C,$1C,$10,$1C,$1C,$14,$08,$04,$10,$10,$10,$14,$10,$14,$10,$1C,$1C,$1C,$1C,$10,$1C,$1C,$10,$1C,$1C
ResultD2_2:
        dc.b $C0,$80,$C0,$C0,$40,$C0,$C0,$C0,$C0,$C0,$40,$C0,$00,$00,$40,$40,$40,$00,$40,$40,$40,$80,$C0,$C0,$C0,$C0,$C0,$00,$C0,$C0,$40,$80,$40,$00,$00,$00,$40,$00,$40,$00,$C0,$C0,$C0,$C0,$00,$C0,$C0,$00,$C0,$C0
ResultD2_3:
        dc.b $10,$00,$10,$10,$10,$10,$10,$10,$10,$10,$10,$00,$10,$10,$10,$00,$00,$10,$10,$10,$10,$00,$10,$10,$10,$10,$10,$10,$10,$10,$10,$00,$00,$10,$10,$10,$10,$10,$10,$10,$10,$10,$10,$10,$10,$10,$10,$10,$10,$10
ResultD3_3:
        dc.b $C0,$80,$C0,$C0,$40,$C0,$C0,$C0,$C0,$C0,$40,$C0,$00,$00,$40,$40,$40,$00,$40,$40,$40,$80,$C0,$C0,$C0,$C0,$C0,$00,$C0,$C0,$40,$80,$40,$00,$00,$00,$40,$00,$40,$00,$C0,$C0,$C0,$C0,$00,$C0,$C0,$00,$C0,$C0
ResultD3_4:
        dc.b $80,$00,$80,$80,$80,$80,$80,$80,$80,$80,$80,$00,$80,$80,$80,$00,$00,$80,$80,$80,$80,$00,$80,$80,$80,$80,$80,$80,$80,$80,$80,$00,$00,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
ResultD4_4:
        dc.b $38,$10,$38,$38,$28,$38,$38,$38,$38,$38,$28,$30,$08,$08,$28,$20,$20,$08,$28,$28,$28,$10,$38,$38,$38,$38,$38,$08,$38,$38,$28,$10,$20,$08,$08,$08,$28,$08,$28,$08,$38,$38,$38,$38,$08,$38,$38,$08,$38,$38
        ORG $FC00
ModeResultOrHUD:
        bit $9F
        bmi TitleHUD
        jmp ResultPrepare
TitleHUD:
        lda #$0E
        sta $08
        lda #0
        sta $0A
        ldx #0
        ldy #21
        lda $86
        and #$20
        beq TitleHudRange
        ldx #21
        ldy #42
TitleHudRange:
        sty $94
TitleHudLine:
        sta $02
        lda TitleHUD0,x
        sta $0D
        lda TitleHUD1,x
        sta $0E
        lda TitleHUD2,x
        sta $0F
        REPEAT 7
        nop
        REPEND
        lda TitleHUD3,x
        sta $0D
        lda TitleHUD4,x
        sta $0E
        lda TitleHUD5,x
        sta $0F
        inx
        cpx $94
        bne TitleHudLine
        sta $02
        lda #0
        sta $0D
        sta $0E
        sta $0F
        sta $83    ; original title consumed its private HUD row-repeat mask
        lda $AA
        and #1
        ora #$20
        sta $0A
        ldx #170          ; 14 extra menu lines replace only blank arena top margin
        jmp HudExitToGraphics
        ORG $FC64
BossLaneChoices:
        ; When crossing a top/bottom band, seek the centre of its opening
        ; before turning towards a player behind a wall.
        lda $D1
        sec
        sbc #8
        cmp $C3
        bcc BossTryMid
        adc #15
        cmp $CA
        bcs BossTryMid
        lda $81
        cmp $C3
        bcc BossLane
        cmp $CA
        bcs BossLane
BossTryMid:
        lda $D0
        sec
        sbc $80
        clc
        adc #41
        cmp #83
        bcs BossMotion
        lda $8D
        eor $F1
        and #$60
        cmp #$40
        beq BossLeadStub
        cmp #$20
        bne BossMotion
        jmp BossFlank
BossLane:
        lda #80
        sta $E8
        jmp BossMotion
BossLeadStub:
        jmp BossLead
BossMotion:
        ; Close horizontal deadband avoids one-pixel direction chatter
        ; from alternating controller nudges while tracking vertically.
        lda $D0
        sec
        sbc $E8
        clc
        adc #2
        cmp #5
        bcc BossMoveY
        lda $D0
        cmp $E8
        beq BossMoveY
        bcc BossMoveRight
        cmp #24
        bcc BossMoveY
        dec $D0
        bne BossMoveY
BossMoveRight:
        cmp #143
        bcs BossMoveY
        inc $D0
BossMoveY:
        lda $EB
        cmp $D1
        beq BossLeave
        bcs BossMoveDown
        lda $D1
        cmp #34
        bcc BossLeave
        dec $D1
        bne BossLeave
BossMoveDown:
        lda $D1
        cmp #155
        bcs BossLeave
        inc $D1
BossLeave:
        ldx #0
        clc
        jmp BossPlanReturn
        ORG $FD00
TitleHUD0:
        dc.b $40,$40,$C0,$C0,$C0,$C0,$C0,$C0,$40,$40,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$40,$40,$C0,$C0,$C0,$C0,$C0,$C0,$40,$40
TitleHUD1:
        dc.b $0E,$0E,$08,$08,$88,$88,$08,$08,$0E,$0E,$00,$0E,$0E,$08,$08,$0C,$0C,$08,$08,$0E,$0E,$0E,$0E,$08,$08,$08,$08,$08,$08,$0E,$0E,$00,$0E,$0E,$08,$08,$8C,$8C,$08,$08,$0E,$0E
TitleHUD2:
        dc.b $21,$21,$51,$51,$71,$71,$51,$51,$57,$57,$00,$35,$35,$55,$55,$32,$32,$15,$15,$15,$15,$21,$21,$51,$51,$71,$71,$51,$51,$57,$57,$00,$35,$35,$55,$55,$32,$32,$15,$15,$15,$15
TitleHUD3:
        dc.b $70,$70,$10,$10,$70,$70,$40,$40,$70,$70,$00,$70,$70,$10,$10,$30,$30,$10,$10,$70,$70,$70,$70,$10,$10,$70,$70,$40,$40,$70,$70,$00,$70,$70,$10,$10,$30,$30,$10,$10,$70,$70
TitleHUD4:
        dc.b $EE,$EE,$84,$84,$E4,$E4,$24,$24,$EE,$EE,$00,$CE,$CE,$A4,$A4,$C4,$C4,$A4,$A4,$A4,$A4,$EE,$EE,$84,$84,$E4,$E4,$24,$24,$EE,$EE,$00,$CE,$CE,$A4,$A4,$C4,$C4,$A4,$A4,$A4,$A4
TitleHUD5:
        dc.b $07,$07,$01,$01,$01,$01,$01,$01,$07,$07,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$07,$07,$01,$01,$01,$01,$01,$01,$07,$07,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
; Runs in the existing HUD bank visit, before the graphics bank positions P0.
; During StagePause ArrowX is dead; it carries the pre-shifted P0 GRP mask.
; 4-clock aligned interior steps give pixel-exact size-1/2/4 edge clipping.
StageExitHud:
        bit $BE
        bmi StageExitRun
        jmp HudPrepare
StageExitRun:
        lda $9C
        ora $BE
        sta $BE     ; retain the actual orb state in the exit's spare bit 1
        lda #0
        sta $9C     ; no pickup along a forced path; bank 2 restores display state this frame
        ldx $82
        lda $BE
        and #$20
        bne EnterStage
        lda $80
        clc
        adc #4
        and #$FC
        cmp ExitEndX,x
        bcc ExitPositionReady
        lda ExitEndX,x
        ldy #$C0
        sty $BE
ExitPositionReady:
        sta $80
        eor #$FF
        sec
        adc ExitEndX,x
        cpx #1
        beq ExitSampleColumns
        lsr
        cpx #2
        beq ExitSampleColumns
        lsr
ExitSampleColumns:
        cmp #8
        bcc ExitMaskIndex
        lda #8
ExitMaskIndex:
        tay
        lda ExitPixelMasks,y
RunMask:
        sta $B8
        lda #0
        sta $8E  ; facing right, no joystick reaches motion
        sta $9E  ; render the body, even if a stale diagnostic halo was armed
        sta $A3  ; retired projectile cannot overlap the exit sprites
        sta $A4
        txa
        asl
        tax
        lda $8D
        and #8
        beq ExitGaitA
        inx
ExitGaitA:
        lda ExitGaitLo,x
        sta $8B
        lda ExitGaitHi,x
        sta $8C
        jmp HudPrepare
ExitEndX:
        dc.b 160,164,168,176
ExitPixelMasks:
        dc.b $00,$80,$C0,$E0,$F0,$F8,$FC,$FE,$FF
; Exact existing bank 3 right-facing A and B sprite addresses.
ExitGaitLo:
        dc.b 0,0,$72,$7E,$00,$14,$00,$1E
ExitGaitHi:
        dc.b 0,0,$F5,$F5,$F6,$F6,$F7,$F7
; XXXIX: initial centre 80 is a sentinel only on the first frame.
; Render partial P0 via the low GRP bits at the TIA wrap boundary.
; At the first fully visible pose convert back to ordinary coordinates.
EnterStage:
        lda $80
        cmp #80
        bne EnterAdvance
        lda EntrySeed,x
EnterAdvance:
        clc
        adc #4
        cmp EntryEndX,x
        bcc EnterStore
        sbc #160
EnterStore:
        sta $80
        cmp #128
        bcc EnterFull
        sta $B8
        lda EntryEndX,x
        sec
        sbc $B8
        cpx #1
        beq EnterColumn
        lsr
        cpx #2
        beq EnterColumn
        lsr
EnterColumn:
        tay
        lda ExitPixelMasks,y
        eor #$FF
        jmp RunMask
EnterFull:
        cmp #80
        bcc EnterReady
        lda #80
        sta $80
EnterReady:
        lda #$FF
        jmp RunMask
EntrySeed:
        dc.b 0,159,154,146
EntryEndX:
        dc.b 0,167,170,178
BossBladeVisibleOverlap:
        ; Before HUD overwrites $90-$94 and $E9-$EB. Actual P1 blade
        ; rows are ceil-even(K1Y)+22..25; P0 is bottom-up.
        ldx $82
        lda $80
        sec
        sbc BossP0Origins,x
        sta $92
        ldy $A0
        cpy #$FE
        bcs BossBladeHasInk
        lda #9
        rts
BossBladeHasInk:
        lda $A5
        and #8
        bne BossLeftInterval
        lda $D0
        clc
        adc #13
        sta $90
        ldx #7
        cpy #$FF
        beq BossRightWidth
        ldx #3
BossRightWidth:
        txa
        clc
        adc $90
        bne BossIntervalEnd
BossLeftInterval:
        lda $D0
        sec
        sbc #12
        sta $91
        ldx #19
        cpy #$FF
        beq BossLeftWidth
        ldx #15
BossLeftWidth:
        stx $90
        lda $D0
        sec
        sbc $90
        sta $90
        lda $91
BossIntervalEnd:
        ldx $82
        sec
        sbc $92
        bcs BossBladeLoRange
        lda #9
        rts
BossBladeLoRange:
        cmp BossP0Widths,x
        bcc BossBladeHi
        lda BossP0Widths,x
        sbc #1
BossBladeHi:
        sta $91
        lda $90
        sec
        sbc $92
        bcs BossBladeLo
        lda #0
BossBladeLo:
        cmp BossP0Widths,x
        bcs BossBladeMiss
        dex
        beq BossBladeLoShifted
BossBladeLoLoop:
        lsr
        lsr $91
        dex
        bne BossBladeLoLoop
BossBladeLoShifted:
        tay
        lda BladeFrom,y
        ldy $91
        and BladeTo,y
        sta $94
        ldx $82
        lda $D1
        clc
        adc #1
        and #$FE
        sec
        sbc #8               ; blade moved eight raster rows up
        sta $92
        lda $81
        sec
        sbc $92
        clc
        adc BossP0HalfHeight,x
        sta $93
        dex
        txa
        asl
        asl
        ora $95              ; native P0 pose chosen by UpdateGait
        tay
        lda BossBodyLo,y
        sta $E9
        lda BossBodyHi,y
        sta $EA
        ldx $82
        ldy $93
        lda #4
        sta $93
BossBladeRows:
        tya
        bmi BossBladeMiss
        cmp BossP0Heights,x
        bcs BossBladeNext
        lda ($E9),y
        and $94
        bne BossBladeHit
BossBladeNext:
        dey
        dec $93
        bne BossBladeRows
        beq BossBladeMiss
BossBladeHit:
        lda #0               ; wide gate allowed only for a pixel-confirmed strike
        rts
BossBladeMiss:
        lda #9               ; no sword contact, including body-only overlaps
        rts
BladeFrom: dc.b $FF,$7F,$3F,$1F,$0F,$07,$03,$01
BladeTo: dc.b $80,$C0,$E0,$F0,$F8,$FC,$FE,$FF
BossBodyLo: dc.b <BossBody10,<BossBody11,<BossBody12,<BossBody13,<BossBody20,<BossBody21,<BossBody22,<BossBody23,<BossBody30,<BossBody31,<BossBody32,<BossBody33
BossBodyHi: dc.b >BossBody10,>BossBody11,>BossBody12,>BossBody13,>BossBody20,>BossBody21,>BossBody22,>BossBody23,>BossBody30,>BossBody31,>BossBody32,>BossBody33
BossEdgeInk:
        lda $A5
        and #8
        beq BossEdgeRight
        lda #158
        sec
        sbc $D0
        bcs BossEdgeLimit
        rts
BossEdgeRight:
        lda $D0
BossEdgeLimit:
        cmp #140
        bcc BossEdgeClear
        sbc #140
        lsr
        lsr
        tay
        lda BossEdgeMasks,y
        sta $A0
BossEdgeClear:
        rts
BossEdgeMasks: dc.b $FE,$FC,$F8,$F0,$E0
        ORG $FFE8
ColdGateway:
        nop
        nop
        nop
        nop
        jmp ColdSwitch     ; 11 cycles of compensation before F6 switch
        ORG $FFF0
ColdSwitch:
        lda $FFF9          ; following opcode in bank3
        ORG $FFFC
        dc.w ColdGateway
        dc.w ColdGateway
