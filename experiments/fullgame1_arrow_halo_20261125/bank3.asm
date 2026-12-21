; GAMEPLAY-5 A+C exact frozen source mask / visible kernel, unchanged for causal NTSC diff.
; GAMEPLAY-4 dynamic exact source pose tables + M1 two-row physical arrow trial.
; Zero-regression only after DASM/Stella evidence, never claim independent 3 actors.
; GAMEPLAY-3 PHYSICAL K1-T neutral/warning + R1 neutral; exact 8x16 source masks.
; WARNING: no K1 strike/R1 draw/release runtime table yet; those need diagnostic passes.
; GAMEPLAY-2 F8 bank1 - unchanged U1-LEG1 / PLAY1-H renderer, single-visit orb fix.
; GAMEPLAY-1 bank 1; exact original PLAY1-H bitmaps + bounded noncritical modifications.
; F8 8KiB prototype: PLAY1-H visible kernel retained; no new PF2 write.
; PLAY1-H DRAFT | Y-follow PF2 physical renderer diagnostic; strict bounded source copy of frozen PLAY1
; Derived exactly from frozen COL1 PR27 commit 90f89441b41a2e82408581b81d3743b1423e5cdb
; 4 KiB NTSC original 6507/TIA. One stationary P1 TRAINING dummy only; NO production enemy architecture.
; Original U1-LEG1 rows are frozen, top-first human input -> bottom-first ROM.
        processor 6502
VSYNC       = $00
VBLANK      = $01
WSYNC       = $02
NUSIZ0      = $04
NUSIZ1      = $05
ENAM0       = $1D
ENAM1       = $1E
RESM0       = $12
RESM1       = $13
HMM0        = $22
HMM1        = $23
COLUP0      = $06
COLUP1      = $07
COLUPF      = $08
COLUBK      = $09
CTRLPF      = $0A
PF0         = $0D
PF1         = $0E
PF2         = $0F
RESP0       = $10
RESP1       = $11
RESBL       = $14
GRP0        = $1B
GRP1        = $1C
REFP1       = $0C       ; TIA native per-bit horizontal mirroring
ENABL       = $1F
HMP0        = $20
HMP1        = $21
HMBL        = $24
VDELP1      = $26
RESMP0      = $28
HMOVE       = $2A
INPT4       = $3C
SWCHA       = $0280
SWCHB       = $0282
INTIM       = $0284
TIMINT      = $0285
TIM64T      = $0296

PlayerX     = $80   ; CENTRE x in TIA colour clocks, 0..159
PlayerY     = $81   ; CENTRE y in 176-line arena, 0 at top
Level       = $82   ; 1,2,3
JoyState    = $83
ScoreTop    = $84
HudLifePtr  = $95
Phase       = $86       ; gait bits 0..1, held FIRE bit 6, RESET bit 7
DiagonalSkip= $87
SpriteHeight= $88
BlankRowsLo = $42
BlankRowsHi = $F9
ArrowRowPtr = $89
WorldPFPtr = $EC   ; low/high dynamic physically visible M1 row pointer; old RowMapPtr unused
GfxPtr      = $8B   ; 2 bytes
FrameCount  = $8D
Facing      = $8E   ; 0 future RIGHT = source old LEFT, 1 future LEFT = source old RIGHT
StagePause  = $BE       ; high bit is set from clear through the blank exit frame
MotionDid   = $8F
TryX        = $90
TryY        = $91
TestLevel   = $92
RectPtr     = $93   ; 2 bytes
RectIndex   = $95
RenderX     = $96
RenderBottom= $97
HalfW       = $98
HalfH       = $99
BaseX       = $9B       ; original X for strict diagonal Y-projection
OrbMask     = $9C       ; 2 = BL visible, 0 = consumed temporarily
ArrowCool   = $9D       ; 0..180 actual release cooldown, unused GAMEPLAY-3 OrbTimer state
HaloFrames  = $9E       ; 12 NTSC frames when FIRE pressed
AttackState = $9F       ; bit 7 waits for FIRE; bits 0/1 tag the struck knights
HaloRadius  = $A0       ; logical 360-degree octagon radius
ArrowMajor= $A1     ; bit 7 selects Y as the major axis
ArrowMinor= $A2     ; magnitude of the minor axis
ArrowDX     = $A3  ; -1/+1 when flying, 0 inactive
ArrowDY     = $A4  ; -1/0/+1 fixed at release
KnightDir   = $A5  ; attack facing locked at warning initiation, old unused HaloVisualMask   ; previous level-dependent contour bits
HaloRowPtr = $A6  ; M0 side-arc FF guarded 2-scanline ROM pointer
OrbRowPtr = $A8   ; BL shown/hidden pointer
; GAMEPLAY-1 F8 extension. Physical screen still PLAY1-H PARTIAL.
Stage       = $AA
StageDir    = $AB
Lives       = $AC
ScoreLo     = $AD
ScoreHi     = $AE
KnightX     = $AF
SwordWarn   = $B0
SwordStrike = $B1
ArrowError= $B2     ; projectile error accumulator
Invulnerable= $B3
StageKills  = $B4
KillsNeed   = $B5
EnemyBottom = $E8
EnemyRowPtr = $B6    ; low/high actual F8 ROM P1 scan table page
SoundFrames = $BF
ArrowX      = $B8  ; retired unused Ranger bookkeeping in sequential diagnostic
ArrowY      = $B9
OrbX        = $BA
OrbDirty    = $BB
; Private between post-movement planning and the end of arena rendering.
; AF/B0/A5 are the already consumed selection mailbox. 87 and 8F have
; finished their movement roles. B1 stays live for the original damage gate.
SwitchRow   = $B0
NextBottom  = $AF
NextDelay   = $A5
NextFine    = $87
NextPose    = $8F

        SEG Code
        ORG $F000
Reset:
        sei
        cld
        ldx #$FF
        txs
        lda #0
        ldx #$7F
ClrRAM:
        sta $80,x
        dex
        bpl ClrRAM
        ldx #$2C
ClrTIA:
        sta $00,x
        dex
        bpl ClrTIA
        lda #80
        sta PlayerX
        lda #88
        sta PlayerY
        lda #1
        sta Level
        sta VDELP1       ; GRP0 at next WSYNC transfers previous GRP1 to delayed latch
        lda #$0C
        sta COLUP0
        lda #$86
        sta COLUPF
        lda #$00
        sta COLUBK
        lda #$21
        sta CTRLPF      ; original 4 mirrored obstacles; 4-clock BL orb
        lda #$0A
        sta COLUP1      ; light-blue diagnostic knight byte, NOT final palette
        lda #$20
        sta NUSIZ1      ; XVIII W: 4-pixel physical M1, while P1 stays 1x
        lda #2
        sta OrbMask
        lda #125
        jsr PositionP1
        lda #95
        jsr PositionBall
        sta WSYNC
        sta HMOVE
        lda #0
        sta HMP1
        sta HMBL

Frame:
        lda #2
        sta VBLANK
        sta VSYNC
        sta WSYNC
        sta WSYNC
        sta WSYNC
        lda #0
        sta VSYNC
        lda #43          ; 43*64 cycles; 37-line NTSC blank target
        sta TIM64T
        lda SWCHA
        sta JoyState
        jsr FrameDispatch
        inc Phase
        lda Phase
        and #$03
        cmp #3
        bne PhaseGood
        lda Phase
        and #$F4          ; preserve RESET, FIRE, selected mode, SELECT latch and orb dirty bit
        sta Phase
PhaseGood:
        jsr MovementAllowed
        beq MotionSkipDead
        jsr DetectDiagonal
        lda PlayerX
        sta BaseX
        lda #0
        sta MotionDid
        jsr MoveX
        jsr MoveY
MotionSkipDead:
        jsr UpdateScale
        jsr UpdateGait
        jsr SelectEnemyArtImpl ; original pose/facing mailbox before offscreen HUD overrides
        jsr HudBankEnter    ; prepare current score and lives after motion
HaloPointerReady:
        ldx Level
        lda PlayerX
        sec
        sbc WidthHalf,x
        sta RenderX
        lda #177            ; pre-offset P0 bottom; remove SBC #1 in scanline
        sec
        sbc PlayerY
        sec
        sbc HeightHalf,x
        sta RenderBottom
        ; Each object RESP and fine-HM register is set on its own WSYNC.
        ; One shared HMOVE after all three positions preserves the same
        ; physical X, while recovering 1-2 precious VBLANK scanlines.
        jsr NewHaloSetup
        lda #0
        sta HMP1
        sta HMM1
        sta HMBL
        lda RenderX
        jsr PositionP0
        lda ArrowRowPtr
        jsr PositionP1
        lda ArrowDX
        beq NoMissilePosition
        lda ArrowX
        jsr XXXPositionMissile1
NoMissilePosition:
        sta WSYNC
        sta HMOVE
        lda #0
        ; XVIII: wait for all shared HMOVE clocks before clearing latches.
        ldx #3
P1MotionWait:
        dex
        bne P1MotionWait
        sta HMM1
        sta HMBL
        sta HMP1
        sta HMP0
        jsr RestoreOrbIfVisible
        jsr SetBallWidth
        ; Point M1's two enabled raster bytes at a *fixed screen Y*.
        ; Blank pointer shares F942..F9A1 (indices 0..95 of the metatile table).
        lda ArrowDX
        beq MissileRowOff
        ; Only active arrows reach here; overscan logic validates bounds.
        ; Low seed pointer = $F92A + ceil(ArrowY / 8).
        ; Metatile Y = floor((176-ArrowY) / 8), so seed $F940
        ; enables one real 8-line missile band without per-line cost.
        ; 2-scanline render index independently of 8-line PF metatiles.
        ; Ypair = 88-ceil(ArrowY/2), so pointer = F8E8+ceil(Y/2).
        lda ArrowY
        clc
        adc #1
        lsr
        clc
        adc #$E8
        sta ArrowRowPtr
        lda #$F8
        adc #0
        sta ArrowRowPtr+1
        jmp MissileRowReady
MissileRowOff:
        lda #BlankRowsLo
        sta ArrowRowPtr
        lda #BlankRowsHi
        sta ArrowRowPtr+1
MissileRowReady:
        jsr PlanP1Enter
        jsr PrepareHudLife
BlankWait:
        lda INTIM
        cmp #1
        bpl BlankWait
        jmp BlankWaitDone
BlankWaitDone:
        sta WSYNC
        lda #0
        sta VBLANK
        sta PF2
        jmp VisibleGate ; gameover has dedicated no-sprite kernel
; Paired raster kernel: PF1 and BL change once per pair, M1 and M0
; on the second physical row. P0 stays full one-line, P1 uses VDEL
; and its native doubled bitmap rows. Color changes only on two blank rows.
SwitchBridge:
        jmp SwitchP1
Visible:
        sta WSYNC
        sta GRP0
        ldy WorldPFIndex,x
        bmi PairColorLine
        lda (WorldPFPtr),y
        sta PF1
        lda (OrbRowPtr),y
        sta ENABL
        jmp PairNextP0
PairColorLine:
        lda #0
        sta ENABL
        sta PF1
        cpy #$A7
        bne PairColorRestore
        lda $F0 ; XXXII orb color, transient below stack
        bne PairColorWrite
PairColorRestore:
        ldy Stage
        lda RasterWorldColors,y
PairColorWrite:
        sta COLUPF
PairNextP0:
        txa
        sec
        sbc RenderBottom
        cmp SpriteHeight
        bcs PairFirstBlank
        tay
        lda (GfxPtr),y
        and HaloRowPtr
        dex
        jmp PairSecond
PairFirstBlank:
        lda #0
        dex
PairSecond:
        sta WSYNC
        sta GRP0
        ldy WorldPFIndex,x
        lda (ArrowRowPtr),y
        sta ENAM1
        txa
        sec
        sbc EnemyBottom
        cmp HaloRowPtr+1
        bcs PairEnemyBlank
        tay
        lda (EnemyRowPtr),y
        and HaloRadius
        jmp PairEnemyWrite
PairEnemyBlank:
        cpx SwitchRow
        beq SwitchBridge
        lda #0
PairEnemyWrite:
        sta GRP1
PairSecondP0:
        txa
        sec
        sbc RenderBottom
        cmp SpriteHeight
        bcs PairSecondBlank
        tay
        lda (GfxPtr),y
        and HaloRowPtr
        dex
        bne Visible
        jmp VisibleDone
PairSecondBlank:
        lda #0
        dex
        bne Visible
VisibleDone:
        lda #2
        sta VBLANK
        lda #0
        sta GRP0
        sta GRP1
        sta GRP0          ; flush P1 delayed latch before HUD / next frame
        sta ENABL
        sta ENAM1
        sta ENAM0
        sta PF0
        sta PF1
        sta PF2
        ; Begin work in the blank line directly after visible cleanup.
        ; 34 ticks offset the removed WSYNC without reclaiming a visible row.
        sta $8A       ; A=0; M1 row pointer is dead after visible cleanup
        lda #34
        sta TIM64T
        jsr XVBeforeOrb
        jsr UpdateAttack
        jsr GameBankEnter ; F8 gameplay tick in overscan ONLY
OrbXPlaced:
        lda OrbMask
        bit FrameCount
        beq SelectOrbZero
        lda Level
        cmp #3
        bcs SelectOrbZero
        lda #$0D    ; FD0D + pairs 45..48 selects the eight orb scanlines
        sta OrbRowPtr
        lda #$FD
        sta OrbRowPtr+1
        bne OrbSelected       ; A is $FD, so this skips the blank-pointer path
SelectOrbZero:
        lda #BlankRowsLo
        sta OrbRowPtr
        lda #BlankRowsHi
        sta OrbRowPtr+1
OrbSelected:
OverScanWait:
        ; The underflow edge is near the end of row 257.
        ; Use the 1-cycle post-underflow RIOT countdown to tell when
        ; row 259 is already imminent. Preserve all visible rows.
        bit TIMINT
        bpl OverScanWait
        lda INTIM
        clc
        adc $8A       ; translate rearmed counter back to the original epoch
        cmp #$BD      ; derived from the unchanged physical WSYNC deadline
        bcc OverScanStartFrame
        sta WSYNC
OverScanStartFrame:
        jmp Frame
        ORG $F200

; 8 directions; two of each three diagonal frame updates, like P01.
DetectDiagonal:
        lda #0
        sta DiagonalSkip
        lda JoyState
        and #$C0
        cmp #$C0
        beq NoDiag
        lda JoyState
        and #$30
        cmp #$30
        beq NoDiag
        lda Phase
        and #$03
        cmp #2
        bne NoDiag
        lda #1
        sta DiagonalSkip
NoDiag:
        rts

; Strict K0 corner policy: X and Y projections from ORIGINAL position
; must both be clear before diagonal; then diagonal target must be clear.
; If only X clears, slide X; if only Y clears, slide Y.
; X preference on ambiguous corners is diagnostic, not final feel canon.
MoveX:
        lda DiagonalSkip
        bne MoveXDone
        lda JoyState
        and #$40
        beq WantLeft
        lda JoyState
        and #$80
        bne MoveXDone
        lda #0
        sta Facing
        lda PlayerX
        clc
        adc #1
        sta TryX
        jmp CheckMoveX
WantLeft:
        lda #1
        sta Facing
        lda PlayerX
        sec
        sbc #1
        sta TryX
CheckMoveX:
        lda PlayerY
        sta TryY
        lda Level
        sta TestLevel
        jsr CandidateValid
        beq MoveXDone
        lda TryX
        sta PlayerX
        lda #1
        sta MotionDid
MoveXDone:
        rts
MoveY:
        lda DiagonalSkip
        bne MoveYDone
        lda JoyState
        and #$10
        beq WantUp
        lda JoyState
        and #$20
        bne MoveYDone
        lda PlayerY
        clc
        adc #1
        sta TryY
        jmp CheckMoveY
WantUp:
        lda PlayerY
        sec
        sbc #1
        sta TryY
CheckMoveY:
        lda Level
        sta TestLevel
        ; If horizontal input was also pressed, require Y-only projection
        ; from original centre to be legal before trying diagonal goal.
        lda JoyState
        and #$C0
        cmp #$C0
        beq YGoalCheck
        lda BaseX
        sta TryX
        jsr CandidateValid
        beq MoveYDone
YGoalCheck:
        lda PlayerX
        sta TryX
        jsr CandidateValid
        beq MoveYDone
        lda TryY
        sta PlayerY
        lda #1
        sta MotionDid
MoveYDone:
        rts

SetBallWidth:
        ; BL belongs only to the orb. Its width and world reflection
        ; never depend on the player level or halo phase.
        lda Stage
        and #1
        ora #$20
        sta CTRLPF
        ldx Stage
        lda RasterWorldColors,x
        ldx HaloFrames
        beq OrbColorReady
        lda #$2E
OrbColorReady:
        sta $F0 ; XXXII orb color, transient below stack
        rts
RasterWorldColors:
        dc.b $00,$C6,$C8,$86,$88,$66,$68,$82,$84
; Life digit font (PF0 D4 first). Three pixels x five raster rows.
; For each candidate (TryX,TryY,TestLevel), K0 expanded rectangle
; tables: xmin inclusive, xmax exclusive, ymin inclusive, ymax exclusive.
; One source-only F01-inspired reflection-friendly scene, NOT canonical.
CandidateValid:
        ldx TestLevel
        lda TryX
        cmp MinCX,x
        bcc Invalid
        cmp MaxCX,x
        bcs Invalid
        lda TryY
        cmp MinCY,x
        bcc Invalid
        cmp MaxCY,x
        bcs Invalid
        lda WidthHalf,x
        sta RectPtr
        lda HeightHalf,x
        sta RectPtr+1
        ldx #0
RectLoop:
        ; Center bounding box intersects raw rectangle if the two axes
        ; overlap. The raw four rectangles live at C0..CF for all levels.
        lda TryX
        clc
        adc RectPtr
        cmp $C0,x
        bcc NextRect
        lda TryX
        sec
        sbc RectPtr
        cmp $C1,x
        bcs NextRect
        lda TryY
        clc
        adc RectPtr+1
        cmp $C2,x
        bcc NextRect
        lda TryY
        sec
        sbc RectPtr+1
        cmp $C3,x
        bcc Invalid
NextRect:
        txa
        clc
        adc #4
        tax
        cpx #16
        bcc RectLoop
        lda #1
        rts
Invalid:
        lda #0
        rts

UpdateScale:
        ldx Level
        lda SpriteHeights,x
        sta SpriteHeight
        lda PlayerSizes,x
        sta NUSIZ0
        ; P0 now has bit-exact pre-expanded ROM bitmap per level/pose;
        ; original source rows unchanged; no RowMapPtr lookup in scanline.
        rts

UpdateGait:
        lda #0
        sta RectIndex ; reused scratch: graphics index 0 A-right,1 B-right,2 A-left,3 B-left
        lda Facing
        beq FaceReady
        lda #2
        sta RectIndex
FaceReady:
        lda MotionDid
        beq GaitReady
        lda FrameCount
        and #8
        beq GaitReady
        inc RectIndex
GaitReady:
        lda Level
        sec
        sbc #1
        asl
        asl
        clc
        adc RectIndex
        tax
        lda PlayArtLo,x
        sta GfxPtr
        lda PlayArtHi,x
        sta GfxPtr+1
        rts

PositionP0:
        sta WSYNC
        sec
P0Loop:
        sbc #15
        bcs P0Loop
        eor #7
        asl
        asl
        asl
        asl
        sta HMP0
        sta RESP0
        rts

; All four user-approved bitmap tables are TOP_FIRST in source and
; reversed for the decreasing X visible kernel. RIGHT label uses the
; ORIGINAL U1-LEG1 LEFT source bitmap, and vice versa. Frozen bit-exact.
        ORG $F36D
EdgeMask2:
        dc.b $12,$12,$0C,$0C,$1D,$1D,$1D,$1D,$1F,$1D,$0D,$0C,$18,$18,$0E,$0E
EdgeMask4:
        dc.b $04,$04,$03,$03,$07,$07,$07,$07,$07,$07,$03,$03,$06,$06,$03,$03
EdgeMask6:
        dc.b $01,$01,$00,$00,$01,$01,$01,$01,$01,$01,$00,$00,$01,$01,$00,$00
        ORG $F3A0
; Visible sprite source in compact indexed ROM tables. Pixel-exact 16 rows.
; This replaces obsolete 193B standalone K1-warning profile (space for code).
SelectEnemyArtImpl:
        lda SwordWarn
        bmi XVISelectRecoil
        lda $E4
        cmp #2
        beq XVISelectRanger
        ldx #0
        bit KnightDir
        bmi XVISelectRecoil
        inx
        lda SwordWarn
        bne PoseChosen
        inx
        lda SwordStrike
        bne PoseChosen
        ldx #3
        lda KnightDir
        and #4
        bne PoseChosen
        ldx #0
        beq PoseChosen
XVISelectRanger:
        ldx #4
        lda SwordWarn
        beq XVIRangerNoDraw
        inx
        bne PoseChosen
XVIRangerNoDraw:
        lda SwordStrike
        beq PoseChosen
        ldx #6
        bne PoseChosen
XVISelectRecoil:
        ldx #7
PoseChosen:
        lda ExtraArtLo,x
        sta EnemyRowPtr
        lda ExtraArtHi,x
        sta EnemyRowPtr+1
        cpx #7
        beq IXLockedFace
        cpx #4
        bcc XVIKnightFace
        jmp RangerFace
XVIKnightFace:
        cpx #3
        beq NormalEnemyFace
        txa
        beq NormalEnemyFace
IXLockedFace:
        lda KnightDir
        sta REFP1
        rts
NormalEnemyFace:
        lda KnightX
        cmp PlayerX
        bcc FacingRight
FacingLeft:
        lda #8
        bne IXFaceStore
FacingRight:
        lda #0
IXFaceStore:
        sta REFP1
        rts
; Additional F6 bank3 visible loop: M1 takes place of PF2 halo for these frames.
; Pre-frame arrow/halo disjointness guaranteed by bank2 tick.
        ds $F409-*,0      ; keep the original visible entry and following data fixed
VisibleGate:
        jsr ModeHudDispatch
        ldy Stage
        lda RasterWorldColors,y
        sta COLUPF
        lda ArenaBackground,y
        sta COLUBK       ; X is set by the selected HUD: 184 play / 170 title
        bit Stage        ; make the original gameplay WSYNC phase exact
        lda #0
        jmp Visible
        ds $F421-*,0
HudLifeDigits:
        dc.b $70,$50,$50,$50,$70
        dc.b $20,$30,$20,$20,$70
        dc.b $70,$40,$70,$10,$70
        dc.b $70,$40,$70,$40,$70
        dc.b $50,$50,$70,$40,$40
        dc.b $70,$10,$70,$40,$70
        dc.b $70,$10,$70,$50,$70
        dc.b $70,$40,$40,$40,$40
        dc.b $70,$50,$70,$50,$70
        dc.b $70,$50,$70,$40,$70
        dc.b 0,0,0,0,0  ; blank leading glyph while FIRE replaces the score

        ORG $F459
XVISkraunCollapse:
        dc.b $3C,$7E,$7E,$3C,$66,$24
MinCX:  dc.b 0,8,12,20
MaxCX:  dc.b 0,153,149,141
MinCY:  dc.b 0,10,14,19
MaxCY:  dc.b 0,167,163,158
WidthHalf:
        dc.b 0,4,8,16
HeightHalf:
        dc.b 0,6,10,15
SpriteHeights:
        dc.b 0,12,20,30
PlayerSizes:
        dc.b 0,$10,$25,$37 ; M0 gold halo side thickness L1=2px, L2=4px, L3=8px
RestoreOrbIfVisible:
        lda Phase
        and #4
        beq OrbRestoreDone
        lda OrbRowPtr+1
        cmp #$FD
        bne OrbRestoreDone
        lda INTIM
        bmi OrbRestoreSkip
        cmp #8
        bcc OrbRestoreSkip
        lda OrbX
        clc
        adc #2               ; 4-clock BL, center preserved by -1 clock
        jsr PositionBall
        sta WSYNC
        sta HMOVE
        ; Allow the TIA motion clocks to finish before clearing HMBL.
        ldx #6
OrbMotionWait:
        dex
        bne OrbMotionWait
        lda #0
        sta HMBL
        lda Phase
        and #$FB
        sta Phase
OrbRestoreDone:
        rts
OrbRestoreSkip:
        lda #BlankRowsLo
        sta OrbRowPtr
        lda #BlankRowsHi
        sta OrbRowPtr+1
        rts
; ---- PLAY1 frame-independent gameplay: OVERSCAN, not critical scanlines ----
UpdateOrb:
        bit AttackState
        bmi OrbDone
        lda OrbMask
        beq OrbDone         ; exactly one orb per stage visit, never respawn after pickup
OrbCandidate:
        lda Level
        cmp #3
        bcs OrbDone       ; on L3 orb remains if it was already present
        ; Match the displayed P0 body to BL's 4 x 8 pixels. P0 draws
        ; left of the gameplay X anchor; the ball's visual Y is 83
        ; in the player's coordinate system (physical rows 110–117).
        tax
        lda PlayerX
        sec
        sbc OrbBodyShift,x
        sec
        sbc OrbX
        bcs OrbAbsX
        eor #$FF
        clc
        adc #1
OrbAbsX:
        cmp OrbTolX,x
        bcs OrbDone
        lda PlayerY
        sec
        sbc #83
        bcs OrbAbsY
        eor #$FF
        clc
        adc #1
OrbAbsY:
        cmp OrbTolY,x
        bcs OrbDone
        ldx Level
        inx
        stx TestLevel
        lda PlayerX
        sta TryX
        lda PlayerY
        sta TryY
        jsr CandidateValid     ; real COL1 full-size collision K0
        beq OrbDone
        inc Level
        inc $F2             ; reach snapshot must track this same-frame growth
        lda #$50          ; chime only after actual successful growth
        sta SoundFrames
        lda #0
        sta OrbMask
        ; consumed orb stays absent for whole stage visit; old OrbTimer retired
OrbDone:
        rts

FrameDispatch:
        lda Lives
        ora Invulnerable
        bne FrameAdvance
        pla
        pla ; discard FrameDispatch return, result path owns the frame
        jsr ResultBankEnter
        jmp ResultOverscan
FrameAdvance:
        jmp AdvanceFrame
ResultOverscan:
        lda #2
        sta VBLANK
        sta WSYNC
        lda #33
        sta TIM64T
        jsr GameBankEnter
        jmp OverScanWait
        ORG $F52F

PositionP1:
        sta WSYNC
        sec
P1PosLoop:
        sbc #15
        bcs P1PosLoop
        eor #7
        asl
        asl
        asl
        asl
        sta HMP1
        sta RESP1
        rts

PositionBall:
        sta WSYNC
        sec
BallPosLoop:
        sbc #15
        bcs BallPosLoop
        eor #7
        asl
        asl
        asl
        asl
        sta HMBL
        sta RESBL
        rts

OrbBodyShift:
        dc.b 0,3,2,2
OrbTolX:
        dc.b 0,8,12,0
OrbTolY:
        dc.b 0,12,16,0
; XV: reuse 20 bytes of dead legacy radius / PF-halo tables.
; $A0 is no longer a logical radius: outside visible time it is the level
; of an already-rendered aura (zero for no aura). No new RIOT allocation.
XVBeforeOrb:
        ; XV-B: P0 draws some aura on every active physical frame.
        lda HaloFrames
        beq XVSaveRendered
        lda Level
XVSaveRendered:
        sta HaloRadius
        lda Invulnerable
        bmi XVSkipOrb
        jmp UpdateOrb
XVSkipOrb:
        rts
AttackCooldownTotal: dc.b 72,96,120

; Source original R3 K1 exact eight bytes $18,$3C,$7E,$DB,$5A,$24,$66,$42,
; each displayed twice, in decreasing scanline X index order.
; Real TIA object line tables are relocated to aligned F-page ROM
; to guarantee no ABS,X page-crossing beyond 76c raster budget.

PlayL1P0:
        dc.b $06,$C4,$64,$3C,$3C,$3D,$FE,$7C,$66,$5A,$7E,$24
PlayL1P1:
        dc.b $60,$23,$26,$3C,$3C,$BE,$FE,$7C,$66,$5A,$7E,$24
PlayL1P2:
        dc.b $60,$23,$26,$3C,$3C,$BC,$7F,$3E,$66,$5A,$7E,$24
PlayL1P3:
        dc.b $06,$C4,$64,$3C,$3C,$7D,$7F,$3E,$66,$5A,$7E,$24
PrepareHudLife:
        lda #0
        sta COLUBK         ; the HUD is black even in the dark blue arenas
        lda #$21          ; duplicate after rows 0 and 5 of seven physical rows
        sta JoyState       ; movement input is dead until the next frame
        ldy #10
        bne HudLivePointer
        lda #1
        sta HudLifePtr
        lda #$FF
        sta HudLifePtr+1
        bne HudIndices
HudLivePointer:
        lda #50
        nop
        clc
        adc #<HudLifeDigits
        sec
        sbc ScoreTop
        sta HudLifePtr
        lda #>HudLifeDigits
        sbc #0
        sta HudLifePtr+1
HudIndices:
        ldy ScoreTop
        ldx #0
        rts
; Previous unreferenced HudLifeOffsets slot, exactly ten bytes.
ModeHudDispatch:
        bit AttackState
        bmi ModeHudDraw
        jmp HudDraw
ModeHudDraw:
        jmp ResultBankEnter
ArenaBackground:
        dc.b 0,0,0,2,2,0,0,0,0

PositionMissile1:
        sta WSYNC
        clc                 ; W: subtract one extra on first SBC to centre width4
MissilePosLoop:
        sbc #15
        bcs MissilePosLoop
        eor #7
        asl
        asl
        asl
        asl
        sta HMM1
        sta RESM1
        rts


        ORG $F5F4
PlanP1Enter:
        lda $FFF8
        ORG $F5FD
PlanP1Return:
        rts
        ORG $F600     ; GAMEPLAY-5 A: page-align L2 24-row bank1 P0 table.
                      ; A5 causal trial: old $F5FE crosses page for 22/24 rows.
PlayL2P0:
        dc.b $06,$06,$C4,$64,$64,$3C,$3C,$3C,$3D,$3D,$FE,$FE
        dc.b $7C,$66,$66,$5A,$5A,$7E,$24,$24
PlayL2P1:
        dc.b $60,$60,$23,$26,$26,$3C,$3C,$3C,$BE,$BE,$FE,$FE
        dc.b $7C,$66,$66,$5A,$5A,$7E,$24,$24
PlayL2P2:
        dc.b $60,$60,$23,$26,$26,$3C,$3C,$3C,$BC,$BC,$7F,$7F
        dc.b $3E,$66,$66,$5A,$5A,$7E,$24,$24
PlayL2P3:
        dc.b $06,$06,$C4,$64,$64,$3C,$3C,$3C,$7D,$7D,$7F,$7F
        dc.b $3E,$66,$66,$5A,$5A,$7E,$24,$24
; Three runtime collision tables live at RIOT $C0/$D0/$E0.
; They are written only by offscreen bank0 game code on stage transitions.
RectRAMLo:
        dc.b 0,$C0,$D0,$E0
        ORG $F654
EdgeBottomMask:
        dc.b $48,$48,$32,$32,$75,$75,$75,$75,$7D,$75,$36,$32,$60,$60,$38,$38
        ; XXIX: bottom-first neutral Ranger, 16 rows plus 14 blank guard rows.
        ; EdgeArtBottom offsets by RRelease=0,2,...,14. PairSecond reads
        ; up to 16 rows. The last legal byte is $F671 (same page).
        ; Reuse the unreachable legacy AttackCooldownTick routine only;
        ; preserve the live AttackRadiusImpl address and all kernel timing.
        ds 14,0
AttackRadiusImpl:
        ; Orb may have grown Skraun after the rendered image. Do not hit
        ; with the new radius until that geometry is actually displayed.
        lda HaloRadius
        cmp Level
        beq XVKeepRendered
        lda #0
        sta HaloRadius
XVKeepRendered:
        rts
HaloSound: dc.b 0,0,0
        ds $F680-*,0
        ORG $F680
GameBankEnter:
        lda $FFF8         ; F8: switch to bank 0 on read
        jmp $F100         ; fetched from bank 0 after hotspot
AdvanceFrame:
        bit AttackState
        bmi FrameHeld
        inc FrameCount
FrameHeld:
        rts
        ORG $F690
GameBankReturn:
        lda $FFF9         ; F8: switch back to original graphics bank
        rts               ; fetched from bank 1 after hotspot
MovementAllowed:
        lda AttackState
        ora Invulnerable
        ora StagePause
        eor #$80
        and #$80
        rts
        ORG $F6A0
GameBankReset:
        lda $FFF9
        jmp $F000
        ORG $F6A8
XVIRecoilBytes:
        ; bottom-first 8x16 crouched/leaning silhouette: weapon lowered, helmet tilted.
        dc.b $66,$66,$3C,$3C,$7E,$7E,$7C,$7C,$28,$38,$00,$00,$00,$00,$00,$00
        ORG $F6B8
HudBankEnter:
        lda $FFF7
        ORG $F6C3
HudBankReturn:
        rts
        ORG $F6C4
EdgeArt:
        lda $E3
        cmp #$10
        bcc EdgeArtDone
        and #$F0
        cmp #$40
        beq EdgeArtBottom
        cmp #$30
        beq EdgeArtDone
        ; Outward facing for left, right; inward entry uses same physical
        ; clipped pixels until clear of the edge (avoids opposite-side wrap).
        ldx #0
        cmp #$20
        beq EdgeArtFacing
        ldx #8
EdgeArtFacing:
        stx REFP1
        lda $E1
        beq EdgeArtDone
        asl
        asl
        asl
        clc
        adc #<EdgeMask2-16
        sta EnemyRowPtr
        lda #>EdgeMask2
        sta EnemyRowPtr+1
        rts
EdgeArtBottom:
        lda $E1
        clc
        adc #<EdgeBottomMask
        sta EnemyRowPtr
        lda #>EdgeBottomMask
        sta EnemyRowPtr+1
EdgeArtDone:
        rts
        ORG $F6FB
ResultBankEnter:
        lda $FFF7
        ORG $F700    ; all four x36 L3 bitmaps fit one ROM page
PlayL3P0:
        dc.b $06,$06,$C4,$C4,$C4,$64,$64,$3C,$3C,$3C,$3C,$3C
        dc.b $3D,$3D,$3D,$FE,$FE,$7C,$7C,$7C,$66,$66,$5A,$5A
        dc.b $5A,$7E,$7E,$24,$24,$24
PlayL3P1:
        dc.b $60,$60,$23,$23,$23,$26,$26,$3C,$3C,$3C,$3C,$3C
        dc.b $BE,$BE,$BE,$FE,$FE,$7C,$7C,$7C,$66,$66,$5A,$5A
        dc.b $5A,$7E,$7E,$24,$24,$24
PlayL3P2:
        dc.b $60,$60,$23,$23,$23,$26,$26,$3C,$3C,$3C,$3C,$3C
        dc.b $BC,$BC,$BC,$7F,$7F,$3E,$3E,$3E,$66,$66,$5A,$5A
        dc.b $5A,$7E,$7E,$24,$24,$24
PlayL3P3:
        dc.b $06,$06,$C4,$C4,$C4,$64,$64,$3C,$3C,$3C,$3C,$3C
        dc.b $7D,$7D,$7D,$7F,$7F,$3E,$3E,$3E,$66,$66,$5A,$5A
        dc.b $5A,$7E,$7E,$24,$24,$24

PlayArtLo:
        dc.b <PlayL1P0,<PlayL1P1,<PlayL1P2,<PlayL1P3,<PlayL2P0,<PlayL2P1,<PlayL2P2,<PlayL2P3,<PlayL3P0,<PlayL3P1,<PlayL3P2,<PlayL3P3
PlayArtHi:
        dc.b >PlayL1P0,>PlayL1P1,>PlayL1P2,>PlayL1P3,>PlayL2P0,>PlayL2P1,>PlayL2P2,>PlayL2P3,>PlayL3P0,>PlayL3P1,>PlayL3P2,>PlayL3P3


        ; PLAY1 combined original asymmetric PF obstacle source (mirror enabled)
        ; Halo is a *first visible centered static contour experiment*,
        ; NOT full P0-following sprite or full-scene claim.
        ; L1 source-baked visible profile, with real signed Y shift
AuraPhysicalHalf: dc.b 0,10,16,34
AuraRightLimit: dc.b 0,155,148,130
AuraLeftMasks: dc.b $7F,$3F,$1F,$0F
XIVPauseTintTail:
        lda #0
        sta REFP1
        lda #$0A
        sta COLUP1
        rts
        ORG $F7A8
K1NeutralBytes:
        dc.b $4C,$64,$25,$35,$5D,$CF,$EE,$CE,$DE,$9C,$3C,$38,$7C,$44,$7C,$38,$00
K1WarningBytes:
        dc.b $4C,$64,$24,$34,$5C,$CC,$EC,$EC,$DE,$DF,$1D,$39,$7D,$45,$7D,$39,$00
K1StrikeBytes:
        dc.b $4C,$64,$24,$34,$5C,$DC,$EF,$EF,$CC,$DC,$3C,$38,$7C,$44,$7C,$38,$00
R1NeutralBytes:
        dc.b $48,$48,$32,$32,$75,$75,$75,$75,$7D,$75,$36,$32,$60,$60,$38,$38,$00 ; 17th zero = out-of-16-row lookup
R1DrawBytes:
        dc.b $48,$48,$2A,$2A,$75,$75,$7F,$7F,$75,$75,$32,$32,$70,$60,$38,$38,$00 ; 17th zero = out-of-16-row lookup
R1ReleaseBytes:
        dc.b $48,$48,$2A,$2A,$71,$7D,$7F,$7F,$71,$71,$32,$32,$50,$40,$38,$38,$00 ; 17th zero = out-of-16-row lookup
K1WalkBBytes:
        dc.b $68,$2C,$25,$35,$5D,$CF,$EE,$EE,$DE,$DC,$3C,$38,$7C,$44,$7C,$38,$00
        ORG $F820
WorldPFIndex:
        ds 2,0
        ds 2,1
        ds 2,2
        ds 2,3
        ds 2,4
        ds 2,5
        ds 2,6
        ds 2,7
        ds 2,8
        ds 2,9
        ds 2,10
        ds 2,11
        ds 2,12
        ds 2,13
        ds 2,14
        ds 2,15
        ds 2,16
        ds 2,17
        ds 2,18
        ds 2,19
        ds 2,20
        ds 2,21
        ds 2,22
        ds 2,23
        ds 2,24
        ds 2,25
        ds 2,26
        ds 2,27
        ds 2,28
        ds 2,29
        ds 2,30
        ds 2,31
        ds 2,32
        ds 2,33
        ds 2,34
        ds 2,35
        ds 2,36
        ds 2,37
        ds 2,38
        ds 2,39
        ds 2,40
        ds 2,41
        ds 2,42
        ds 2,43
        dc.b $A2,44
        ds 2,45
        ds 2,46
        ds 2,47
        ds 2,48
        dc.b $A7,49
        ds 2,50
        ds 2,51
        ds 2,52
        ds 2,53
        ds 2,54
        ds 2,55
        ds 2,56
        ds 2,57
        ds 2,58
        ds 2,59
        ds 2,60
        ds 2,61
        ds 2,62
        ds 2,63
        ds 2,64
        ds 2,65
        ds 2,66
        ds 2,67
        ds 2,68
        ds 2,69
        ds 2,70
        ds 2,71
        ds 2,72
        ds 2,73
        ds 2,74
        ds 2,75
        ds 2,76
        ds 2,77
        ds 2,78
        ds 2,79
        ds 2,80
        ds 2,81
        ds 2,82
        ds 2,83
        ds 2,84
        ds 2,85
        ds 2,86
        ds 2,87
        ds 2,88
        ds 2,89
        ds 2,90
        ds 2,91
        ds 2,92
        ds 2,93
        ds 2,94
        ds 2,95
        ds 1,95
        ORG $F8E1
RangerFleeFace:
        lda KnightDir
        sta REFP1
        jmp EdgeArt
        ds $F900-*,0  ; XVI-A: complete zero guard for low ArrowRowPtr
        ORG $F900
ArrowSeedScan:
        ds 64,0
ArrowSeedCore:
        dc.b $02,$00         ; original banded M1 display, physically partial
        ds 96,0           ; F942..F9A1: all 96 actionable indices are blank
        ORG $F9A2
ExtraArtLo:
        dc.b <K1NeutralBytes,<K1WarningBytes,<K1StrikeBytes,<K1WalkBBytes
        dc.b <R1NeutralBytes,<R1DrawBytes,<R1ReleaseBytes,<XVIRecoilBytes
ExtraArtHi:
        dc.b >K1NeutralBytes,>K1WarningBytes,>K1StrikeBytes,>K1WalkBBytes
        dc.b >R1NeutralBytes,>R1DrawBytes,>R1ReleaseBytes,>XVIRecoilBytes
        ORG $F9B2
UpdateAttack:
        ; The release latch follows hardware even during RESET or loss.
        lda HaloFrames
        beq ReadFire
        dec HaloFrames
ReadFire:
        lda INPT4
        bpl FirePressed
        lda Phase
        and #$BF
        sta Phase
        jmp AttackRadius
FirePressed:
        bit Phase
        bvs AttackRadius
        lda Phase
        ora #$40
        sta Phase
        lda Invulnerable
        bmi AttackRadius
        lda AttackState
        bmi StartWaitPress
        lda HaloRadius
        bne AttackRadius
FreshAttack:
        lda #0
        sta AttackState
        lda #12
        sta HaloFrames
        jmp AttackRadius
StartWaitPress:
        ; Forward the fresh press after SELECT sampling on this same frame.
        lda #$C0
        sta AttackState
        nop
        nop
AttackRadius:
        jmp AttackRadiusImpl

; XXX: logical X3/4 are valid, but unmodified width4 wraps at left.
; Render only a 2-clock fragment at x0..1. No logical position or collision
; change. All other X use the original RESM1/HMM1 positioning instructions.
XXXPositionMissile1:
        cmp #5
        bcs XXXPositionNormal
        lda #$10
        sta NUSIZ1
        lda #5
XXXPositionNormal:
        jmp PositionMissile1
        ORG $FA00
PlayPF1:
        dc.b $00,$00,$00,$00,$00,$00,$00,$18,$18,$18,$18,$18,$18,$18,$3C,$3C
        dc.b $3C,$7E,$7E,$FF,$FF,$FF,$FF,$FF,$FF,$7E,$7E,$3C,$3C,$00,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        dc.b $00,$18,$18,$18,$18,$18,$18,$FF,$FF,$7E,$3C,$3C,$7E,$FF,$FF,$3C
        dc.b $7E,$7E,$3C,$3C,$18,$18,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$00,$18,$18,$18,$18,$18,$7F,$7F
        dc.b $7F,$3E,$3E,$3E,$7F,$7F,$7F,$1C,$3E,$3E,$1C,$1C,$08,$08,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$18
        dc.b $18,$18,$18,$18,$18,$18,$18,$18,$18,$18,$3C,$3C,$7E,$7F,$7F,$7F
        dc.b $7F,$7E,$3C,$18,$18,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$FF,$FF,$FF,$FF,$FF,$FF
        dc.b $FF,$FF,$FF,$FF,$7E,$7E,$7E,$3C,$3C,$3C,$00,$00,$00,$00,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        dc.b $00,$00,$00,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$7E,$7E,$7E
        dc.b $3C,$3C,$18,$18,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$7F,$7F,$7F,$7F,$7F
        dc.b $7F,$7F,$7F,$7F,$7F,$7F,$7F,$3E,$3E,$3E,$1C,$1C,$00,$00,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        dc.b $00,$00,$7F,$7F,$7F,$7F,$7F,$7F,$7F,$7F,$7F,$7F,$7F,$3E,$3E,$1C
        dc.b $08,$08,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$C3,$C3,$C3,$C3,$C3,$C3,$C3,$C3
        dc.b $C3,$C3,$C3,$C3,$C3,$FF,$FF,$FF,$7E,$7E,$3C,$3C,$00,$00,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        dc.b $00,$FE,$FE,$82,$82,$FA,$FA,$8A,$8A,$AA,$AA,$AE,$AE,$A0,$A0,$BE
        dc.b $BE,$82,$82,$FE,$FE,$FE,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$00,$41,$41,$7D,$7D,$45,$45,$45
        dc.b $55,$55,$57,$57,$51,$51,$51,$5F,$5F,$41,$41,$7F,$7F,$7F,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        dc.b $7E,$7E,$7E,$66,$66,$66,$66,$66,$66,$66,$66,$66,$66,$7E,$7E,$7E
        dc.b $3C,$3C,$18,$18,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$00,$FF,$FF,$FF,$FF,$FF,$FF,$FF
        dc.b $FF,$FF,$FF,$FF,$FF,$EF,$E7,$E7,$C7,$C7,$C3,$C3,$00,$00,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        dc.b $00,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF
        dc.b $DB,$DB,$DB,$DB,$DB,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$00,$7F,$7F,$7F,$7F,$7F,$7F,$7F
        dc.b $7F,$7F,$7F,$7F,$7F,$7F,$7F,$6D,$6D,$6D,$6D,$6D,$6D,$00,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        dc.b $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        dc.b $00,$7F,$7F,$7F,$7F,$7F,$7F,$7F,$7F,$7F,$7F,$7F,$7F,$77,$73,$73
        dc.b $63,$63,$63,$63,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00

        ORG $FD00
OrbScan:
        ds 58,0
        ds 4,2      ; compact eight physical lines around the orb collision center
        ds $FD70-*,0
AuraL1:
        dc.b $38,$38,$7C,$44,$7C,$82,$FE,$82,$BA,$82,$BA,$82,$BA,$82,$FE,$82,$7C,$44,$7C,$38,$38
AuraL2:
        dc.b $10,$38,$38,$44,$7C,$44,$7C,$44,$FE,$82,$FE,$82,$BA,$82,$BA,$82,$EE,$82,$EE,$82,$BA,$82,$BA,$82,$FE,$82,$FE,$44,$7C,$44,$7C,$44,$38,$38,$10
AuraL3:
        dc.b $03,$03,$07,$05,$0F,$09,$1D,$11,$1F,$11,$3B,$21,$3B,$21,$3F,$21,$7F,$41,$77,$41,$7D,$41,$77,$41,$77,$41,$77,$41,$77,$41,$7D,$41,$77,$41,$7F,$41,$3F,$21,$3B,$21,$3B,$21,$1F,$11,$1D,$11,$0F,$09,$07,$07,$03,$03
SuppressPauseP1:
        lda $BE              ; StagePause: no actor selection runs during pause
        beq PauseP1Done
        lda #200
        sta EnemyBottom      ; out of visible row range
        lda ArrowX           ; inactive projectile byte: clipping mask from bank 1
        sta HaloRowPtr
        jmp XIVPauseTintTail ; offscreen only, preserve all original writes
PauseP1Done:
        rts
        ORG $FDEC
ExtraTint:
        dc.b $0A,$0A,$0A,$0A,0,0,0,0
        dc.b 0,0,0,0,0,0,0,0
        dc.b $26,$26,$26,$26
        ORG $FE00
NewHaloSetup:
        jsr BossRenderHeight  ; boss height, original ordinary limit
        nop
        lda KnightX
        sta ArrowRowPtr        ; scratch until PositionP1 returns
        lda #$FF
        sta HaloRowPtr         ; P0 mask
        sta HaloRadius         ; P1 mask; UpdateAttack restores radius before logic
        lda #0
        sta ENAM0
        sta $0B              ; REFP0: body masks are already mirrored in ROM
        jsr SuppressPauseP1
        bne AuraDone         ; pause tail leaves A=$0A (nonzero), never draw the halo
        lda HaloFrames
        beq AuraDone
        ldx Level
        lda AuraHeights,x
        sta SpriteHeight
        lsr
        sta RenderBottom
        lda #177
        sec
        sbc PlayerY
        sec
        sbc RenderBottom
        sta RenderBottom
        lda AuraSize,x
        sta NUSIZ0
        ; XVII: bank1 sets cast luminance from actual hit tags before raster.
        nop
        nop
        nop
        nop
        lda AuraLo,x
        sta GfxPtr
        lda #$FD
        sta GfxPtr+1
        lda PlayerX
        sec
        sbc AuraInputHalf,x
        sta RenderX
        cpx #3
        bne AuraClip
        ; L3: alternate original left and reflected right P0 halves on
        ; successive physical frames. P1 remains an enemy on both.
        lda FrameCount
        and #1
        bne AuraClip
        lda #8
        sta $0B              ; REFP0
        lda PlayerX
        sta RenderX
        sec
        sbc AuraRightLimit,x
        bcc AuraDone
        beq AuraDone
        sec
        sbc #1
        lsr
        lsr
        tay
        lda AuraLeftMasks,y
        sta HaloRowPtr       ; reflected P0 right-edge clip
        bne AuraDone
AuraClip:
        jsr ClipAura
AuraDone:
        rts
AuraHeights: dc.b 0,21,35,52
AuraSize: dc.b 0,5,7,7
AuraInputHalf: dc.b 0,8,14,32
AuraLo: dc.b 0,<AuraL1,<AuraL2,<AuraL3
HudDraw:
        lda #$0E
        sta COLUPF
        lda #$10            ; repeat order, left half score, right half lives
        sta CTRLPF
HudDrawRow:
        sta WSYNC
        lda HudLifeDigits,y
        sta PF0
        lda $90,x
        sta PF1
        cpx #3
        bcs HudPF2Tail
        lda $E9,x
        jmp HudPF2Write
HudPF2Tail:
        lda $97,x
HudPF2Write:
        sta PF2
        lda #0
        sta PF0
        nop
        nop
        nop
        sta PF1             ; after all left PF1 pixels
        lda (HudLifePtr),y
        nop
        nop
        sta PF2             ; after left PF2, before right PF2 at X128
        lsr JoyState
        bcs HudDrawRow      ; repeat first and last glyph rows
HudAdvance:
        iny
        inx
        cpx #5
        bne HudDrawRow
        sta WSYNC
        lda #0
        sta PF0
        sta PF2
        lda Stage
        and #1
        ora #$20
        sta CTRLPF
        ldx #184
        rts

        ORG $FED2
; EnemyBottom = 170 - enemy Y. Both coordinates contribute, so
; opposite diagonal directions cannot cancel travel. A stopped knight
; retains its last pose. ExactNeutralPair requires equal Y and an X
; gap divisible by 16, so both hardware copies select the same pose.
RangerFace:
        cpx #5
        beq XVIJumpNormalFace
        bcc XVIRangerFleeJump
        lda ArrowDX
        beq XVIJumpNormalFace
        bmi XVIJumpLeftFace
        jmp FacingRight
XVIJumpNormalFace:
        jmp NormalEnemyFace
XVIJumpLeftFace:
        jmp FacingLeft
XVIRangerFleeJump:
        jmp RangerFleeFace
        ORG $FEEC
; Reject values above the loaded TIM64T range if the INTIM read
; acknowledges an underflow between BIT and LDA.
SwitchSetColor:
        lda NextPose
        and #$17
        tay
        lda ExtraTint,y
        bne SwitchTint
        ldy Stage
        lda RasterWorldColors,y
SwitchTint:
        sta COLUP1
        jmp PairSecondP0
        ORG $FF00
; MAIN XI: two boss poses interleaved per block. P1 selects odd raster indices.
BossArt:
        dc.b $00,$2C,$24,$3C,$3C,$3C,$3C,$7E,$7E,$76,$76,$42
        dc.b $42,$76,$76,$76,$76,$7E,$7F,$3C,$3D,$24,$25,$3C
        dc.b $3C,$3C,$3C,$18,$18
BossArtBlock1 = *-1
        dc.b $24,$34,$3C,$3C,$3C,$3C,$7F,$7E,$76,$76,$42,$42
        dc.b $76,$76,$76,$76,$7E,$7E,$3C,$3C,$24,$24,$3C,$3C
        dc.b $3C,$3C,$18,$18
BossArtBlock2 = *-1
        dc.b $28,$66,$38,$66,$38,$3C,$7F,$76,$68,$42,$48,$76
        dc.b $68,$3C,$68,$24,$78,$3C,$38,$18,$28,$00,$38,$00
        dc.b $38,$00,$30,$00
BossRenderHeight:
        lda #16
        ldx EnemyRowPtr+1
        inx
        bne BossStoreHeight
        lda #28
BossStoreHeight:
        sta HaloRowPtr+1
        rts
        ds $FF61-*,0
; Entry is on the second physical row, after ENAM1 and after delayed
; GRP1 is known empty. NextDelay is precomputed in the VBLANK planner.
SwitchP1:
        lda NextFine
        sta HMP1
        ldy NextDelay
        beq SwitchReset
        bmi SwitchNoResp
SwitchDelay:
        dey
        bne SwitchDelay
SwitchReset:
        sta RESP1
SwitchNoResp:
        lda #0
        dex
        sta WSYNC
        sta HMOVE
        sta GRP0
        ldy WorldPFIndex,x
        lda (WorldPFPtr),y
        sta PF1
        lda (OrbRowPtr),y
        sta ENABL
        lda NextBottom
        sta EnemyBottom
        lda NextPose
        sta REFP1
        and #7
        tay
        lda ExtraArtLo,y
        sta EnemyRowPtr
        lda ExtraArtHi,y
        sta EnemyRowPtr+1
        lda #$10
        sta NUSIZ1
        sta HaloRowPtr+1
        lda #0
        dex
        sta WSYNC
        sta GRP0
        ldy WorldPFIndex,x
        lda (ArrowRowPtr),y
        sta ENAM1
        jmp SwitchSetColor
        ds $FFB0-*,0
ClipAura:
        lda PlayerX
        sec
        sbc AuraPhysicalHalf,x
        bcs AuraRightCheck
        eor #$FF             ; missing pixels minus 1
        lsr
        cpx #1
        beq AuraLeftIndex
        lsr
AuraLeftIndex:
        tay
        lda AuraLeftMasks,y
        sta HaloRowPtr
        lda RenderX
        cmp #$E0
        bcc AuraRightCheck
        clc
        adc #160             ; signed position encoded modulo TIA width
        sta RenderX
AuraRightCheck:
        cpx #3               ; only the left L3 half reaches this routine
        beq AuraClipDone     ; do not change the enemy mask on the right
        lda PlayerX
        sec
        sbc AuraRightLimit,x
        bcc AuraClipDone
        beq AuraClipDone
        sec
        sbc #1
        lsr
        lsr
        tay
AuraRightP0:
        lda #$FE             ; only L2 can reach this path (one column)
        sta HaloRowPtr
AuraClipDone:
        rts
        ORG $FFF3
ColdGatewayContinuation:
        jmp Reset
        ORG $FFFC
        dc.w Reset
        dc.w Reset

