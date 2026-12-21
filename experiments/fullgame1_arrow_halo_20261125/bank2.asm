; GAMEPLAY-5 A+C checkpoint: less overscan work, safe sword ray, invuln & stage pause.
; GAMEPLAY-4 integrated K1-T strike / R1 draw-release and M1 arrow trial.
; RIOT byte reuse documented; ROM/raster pass depends on actual Stella build.
; GAMEPLAY-3 K1-T/R1 experimental native P1, preserving GAMEPLAY-2 sequential playable loop.
; Warning/strike knight armor remains light blue; mask switching in bank1.
; GAMEPLAY-2: F8 bank0 stage-cycle/score/lives executable, from frozen GAMEPLAY-1
; F6 GAMEPLAY-1 bank code. F8 bank 1 remains the PLAY1-H visible kernel lineage.
; A-D uses the existing two knight slots and one shared-P1 Ranger at once.
        processor 6502
COLUP1      = $07
COLUPF      = $08
COLUBK      = $09
CTRLPF      = $0A
AUDC0       = $15
AUDF0       = $17
AUDV0       = $19
AUDV1       = $1A
PlayerX     = $80
PlayerY     = $81
Level       = $82
FrameCount  = $8D
ScoreTop    = $84
SWCHB       = $0282
OrbMask     = $9C
ArrowCool   = $9D      ; legitimate reuse: consumed OrbTimer never read GAMEPLAY-3
HaloFrames  = $9E
AttackState = $9F      ; bit 7 waits at start
ArrowMajor= $A1     ; bit 7 selects Y as the major axis
ArrowMinor= $A2     ; magnitude of the minor axis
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
BossRun     = $F1  ; low 3: visit within group; high 5: capped encounter count
ArrowDX     = $A3      ; unused old CheckDX byte, 0 or +/-1
ArrowDY     = $A4      ; unused old CheckDY byte, 0 or +/-1
KnightDir   = $A5      ; unused old HaloVisualMask storage, 0 right/8 left
HalfW       = $98
HalfH       = $99
HaloRadius  = $A0
ArrowX      = $B8
ArrowY      = $B9
EnemyRowPtr = $B6 ; $B6/B7 F8 bank1 dynamic ROM sprite table pointer
WorldPFPtr  = $EC
SoundFrames = $BF ; unused former BonusCount moved, preserving all collision bytes
; $B8,$B9 reused for in-flight arrow, obsolete unrendered RangerX/Y bookkeeping removed
OrbX        = $BA
OrbDirty    = $BB
BonusLo     = $BC  ; points since last 20,000-point extra life
BonusHi     = $BD
StagePause  = $BE  ; XXXVIII: $80 exits right, $C0 offscreen frame completed
ScratchY    = $EB
INPT4       = $3C

        SEG GameCode
        ORG $F000
; Active RESET uses Phase bit7, sampled only on a physical press edge.
; Phase bit6 (manual FIRE latch) and low gait bits are preserved.
ResetGate:
        lda SWCHB
        lsr
        bcc ResetPressed
        lda $86
        bpl ResetCheckStage
        and #$7F
        sta $86
        jmp ResetCheckStage
ResetPressed:
        lda $86
        bmi ResetCheckStage
        ora #$80
        sta $86
        jsr RecordBest
        lda Lives
        bne ResetClearStage
        ; result path does not run UpdateAttack, sample actual held FIRE.
        lda INPT4
        bmi ResetFireReleased
        lda $86
        ora #$40
        bne ResetFireStore
ResetFireReleased:
        lda $86
        and #$BF
ResetFireStore:
        sta $86
ResetClearStage:
        lda #0
        sta Stage
ResetCheckStage:
        lda Stage
        bne ResetRunning
        jmp GameStartNew
ResetRunning:
        lda Invulnerable
        bmi ResetLive
        lda Lives
        bne ResetLive
        jmp GameOverImpl
ResetLive:
        jmp GameInitialized
BudgetedSound:
        ; Multi-award, growth and projectile work can consume the last
        ; overscan lines. Leave TIA audio and both queued requests intact
        ; when there is too little time for both envelopes and the return.
        bit $0285
        bmi DeferSound
        lda $0284
        cmp #6
        bcc DeferSound
        ; TIM64T starts at 33. A higher value means TIMINT changed
        ; before the INTIM read, which can acknowledge the timeout.
        cmp #35
        bcs RearmExpiredSoundTimer
        jmp SoundBankEnter
RearmExpiredSoundTimer:
        jmp H9RearmSound
        nop
        nop
DeferSound:
        rts

; XVI: rendered-contact bounds measured from physical Stella masks.
; $E9 actor X, $EA bit3 facing and bit0 Ranger, $EB actor Y. X preserved.
; P0 is symmetric around x-3.5 (L1) / x-2.5 (L2/3).
; Mirror the target coordinate and invert L3 phase for reflected sprite.
XVIContact:
        ldy Level
        lda $EA
        and #8
        beq XVIContactRightFace
        lda $F4
        sec
        sbc $E9
        sec
        sbc XVIReflectionShift,y
        jmp XVIContactX
XVIContactRightFace:
        lda $E9
        sec
        sbc $F4
XVIContactX:
        eor #$80
        sta $E9
        lda $EB
        clc
        adc #1
        and #$FE
        sec
        sbc PlayerY
        clc
        adc XVIYBias,y
        cmp XVIYCount,y
        bcs XVIContactMiss
        adc XVIYOffset,y
        sta $EB
        cpy #3
        bne XVIContactIndex
        lda $EA
        and #8
        lsr
        lsr
        lsr
        eor FrameCount
        and #1
        bne XVIContactIndex   ; odd rendered left half after reflection
        lda $EB
        clc
        adc #71
        sta $EB
XVIContactIndex:
        ldy $EB
        lda $EA
        and #1
        bne XVIContactRanger
        lda $E9
        cmp XVIKMin,y
        bcc XVIContactMiss
        cmp XVIKMax,y
        jmp XVIContactExit
XVIContactRanger:
        lda $E9
        cmp XVIRMin,y
        bcc XVIContactMiss
        cpy #117
        bcs XVIContactRHigh
        cmp XVIRMaxLow,y
        jmp XVIContactExit
XVIContactRHigh:
        cmp XVIRMaxHigh-117,y
        jmp XVIContactExit
XVIContactMiss:
        sec
XVIContactExit:
        jmp XVIContactReturn
XVIReflectionShift: dc.b 0,8,6,6
XVIYBias: dc.b 0,18,25,34
XVIYCount: dc.b 0,39,53,71
XVIYOffset: dc.b 0,0,39,92
XXVResultTick:
        lda BonusHi
        beq XXVResultTickDone
        dec BonusHi
XXVResultTickDone:
        rts
        ds $F100-*,0
        ORG $F100
GameBankTick:
        jmp ResetGate
        nop
GameStartNew:
        jsr InitializeGame
        ; Stage-0 reset/initialization already performs two bank changes
        ; and map/actor setup. Avoid running all combat/sound work again
        ; inside the same overscan frame.
        jmp TitleSeedSelect
GameInitialized:
        bit AttackState
        bpl GameStarted
        jmp TitleSelectInput
GameStarted:
        lda Invulnerable
        bmi RunRespawnFrame
        lda StagePause
        beq StagePauseDone
        bit StagePause
        bvc GamePauseOnly
        jsr ExitFinish
        ; Finish this frame: first new-stage audio tick occurs next frame.
        jmp GameBankReturn
GamePauseOnly:
        ; Restore the orb's visual state without a pickup; FIRE latch still follows the physical button.
        jsr ExitKeepProps
        jsr EntryReturn
        jsr SetWorldColors
        jsr UpdateSound
        jmp GameBankReturn
StagePauseDone:
        lda Lives
        beq GameOverLocal
GameRunning:
        lda Invulnerable
        bmi RunRespawnFrame
        beq InvulnDone
        jsr XVIInvulnerabilityTick
InvulnDone:
        lda $F3          ; normal 0, boss-only dispatch $FC from offscreen HUD
        sta ScratchY
        jsr ActorBankEnter ; true F6 bank0 independent actor AI
        lda Invulnerable
        bmi XVICombatDone
        jsr UpdateArrow
XVICombatDone:
        jsr SetWorldColors
        jsr UpdateSound
        jmp GameBankReturn

RunRespawnFrame:
        jmp XVIDeathTick
GameOverLocal:
        jmp GameOver

InitializeGame:
        lda #1
        sta Stage
        sta StageDir
        sta Level
        lda #1
        sta Lives
        lda #0
        sta ScoreLo
        sta ScoreHi
        sta ScoreTop
        sta BossRun
        sta StageKills
        sta EnemyRowPtr
        sta EnemyRowPtr+1
        sta BonusLo
        sta BonusHi
        sta SwordWarn
        sta SwordStrike
        sta ArrowError
        sta Invulnerable
        sta SoundFrames
        sta $85
        sta StagePause
        sta HaloFrames
        sta AUDV0
        sta AUDV1
        lda #$80
        sta AttackState   ; return to FIRE prompt on cold start and RESET
        lda $86
        and #$F7          ; retain title choice and button latches on RESET
        sta $86
        lda #0
        sta ArrowCool
        sta ArrowDX
        sta ArrowDY
        sta KnightDir
        sta ArrowX
        sta ArrowY
        lda #125
        sta KnightX
        lda #2
        sta OrbMask
        bne InitPlayerPosition ; Z=0 after LDA #2; fixed suffix and return PCs
        ORG $F1B6             ; filled after checking listing
InitPlayerPosition:
        lda #80
        sta PlayerX
        lda #88
        sta PlayerY
        jsr SetWaveTarget
        jsr InstallStageLayout
        jsr PlaceStageOrb
        lda #1
        sta ScratchY
        jsr ActorBankEnter
        lda #$F0          ; restart cue after actor RAM clears
        sta SoundFrames
        rts

SetWaveTarget:
        ; Build total kill quota and stage-start reserve counts. B6/B7 are
        ; temporary until ActorInitialize copies them; LabInitFinish restores
        ; the visible-kernel pointer before rendering resumes.
        inc BossRun
        lda BossRun
        and #7
        cmp #5
        bne RegularWave
        lda BossRun
        cmp #$D8
        and #$F8
        bcs BossCountReady
        adc #8
BossCountReady:
        sta BossRun
        lsr
        adc #12                ; 16 HP on first boss, +4 per encounter; cap 120
        sta $B6                ; boss HP in existing stage-init mailbox
        lda #1
        sta KillsNeed
        rts
RegularWave:
        ldx Stage
        dex
        lda StageDir
        and #$60
        asl
        rol
        rol
        rol
        tay
        lda WaveKnightBase,x
        clc
        adc WaveKnightTier,y
        sta $B6
        lda WaveRangerBase,x
        clc
        adc WaveRangerTier,y
        sta $B7
        sec
        adc $B6
        adc #1
        sta KillsNeed
        rts
WaveKnightBase: dc.b 2,3,4,5,6,7,8,10
WaveRangerBase: dc.b 1,1,1,2,2,2,3,3
WaveKnightTier: dc.b 0,2,4
WaveRangerTier: dc.b 0,1,2

NextStage:
        ; Pendulum 1..8..1, no difficulty escalation by cycle.
        lda StageDir
        bmi StageReverse
        lda Stage
        cmp #8
        bne StageForward
        lda StageDir
        ora #$80
        sta StageDir
        jmp SetNewStage    ; duplicate endpoint 8, then reverse
StageForward:
        inc Stage
        jmp SetNewStage
StageReverse:
        lda Stage
        cmp #1
        bne StageBackOne
        lda StageDir
        and #$60
        cmp #$40
        beq TierSaturated
        adc #$20
TierSaturated:
        ora #1
        sta StageDir
        jmp SetNewStage    ; cap difficulty only after a full pendulum cycle
StageBackOne:
        dec Stage
SetNewStage:
        lda #0
        sta StageKills
        sta SwordWarn
        sta SwordStrike
        sta ArrowError
        sta ArrowCool
        sta ArrowDX
        sta ArrowDY
        sta KnightDir
        lda #$A0
        sta StagePause
        lda #2
        sta OrbMask
        lda #125
        sta KnightX
        lda #80
        sta PlayerX
        lda #88
        sta PlayerY
        lda #$0A
        sta COLUP1
        lda #$60          ; stage transition melody
        sta SoundFrames
        jsr SetWaveTarget
        jsr InstallStageLayout
        jsr PlaceStageOrb
        lda #1
        sta ScratchY
        jsr ActorBankEnter
        rts

; HEALTH V: reserved ROM $F2AF..$F379
KBX = $D0
KBY = $D1
KBWarn = $D2
KBStrike = $D3
KBRest = $D4
KBFacing = $D6
KBDX = $E8
KBDY = $E9
KBDir = $EB
KBNewX = $90
KBNewY = $91

; Bounded authentic title press; RESET has already run, SELECT is sampled first.
TitleMaybeStart:
        bit AttackState
        bvc TitleRemain
        lda #0
        sta AttackState
        sta ScoreTop
        jmp GameStarted
TitleRemain:
        jmp GameBankReturn
        ORG $F2AF
KnockInit:
        lda KBX,x
        sec
        sbc PlayerX
        sta KBDX
        lda KBY,x
        sec
        sbc PlayerY
        sta KBDY
        ; Actual hit radii are <128, so signed deltas are unambiguous.
        lda #0
        sta KBDir
        lda KBDX
        bpl KBXAbs
        eor #$FF
        clc
        adc #1
        inc KBDir
KBXAbs:
        sta KBDX
        lda KBDY
        bpl KBYAbs
        eor #$FF
        clc
        adc #1
        inc KBDir
        inc KBDir
KBYAbs:
        sta KBDY

        ; Packed rest: bit 7 active, bits 6:4 direction, bits 3:0 steps.
        ; 0/1 right/left, 2/3 down/up, 4..7 diagonal with X/Y sign bits.
        lda KBDX
        ora KBDY
        bne KBClassify
        lda #0
        beq KBPack
KBClassify:
        lda KBDX
        lsr
        cmp KBDY
        bcs KBInitX
        lda KBDY
        lsr
        cmp KBDX
        bcs KBInitY
        lda KBDir
        ora #4
        bne KBPack
KBInitX:
        lda KBDir
        and #1
        bpl KBPack
KBInitY:
        lda KBDir
        lsr
        ora #2
KBPack:
        asl
        asl
        asl
        asl
        ora #$80
        sta KBDir
        lda KBWarn,x
        ora KBStrike,x
        beq KBInitFaceNormal
        lda KBFacing,x
        and #8
        ora KBDir
        bne KBStoreFacing
KBInitFaceNormal:
        lda KBX,x
        cmp PlayerX
        lda KBDir
        bcc KBStoreFacing
        ora #8
KBStoreFacing:
        sta KBFacing,x
        ; KnockFreshImpact carries the strength-table index in Y.
        lda KnockSteps,y
        sta KBRest,x
        lda #0
        sta KBWarn,x
        sta KBStrike,x
        jmp KnockBankReturn
        ds 6,0
XVIInvulnerabilityTick:
        dec Invulnerable
        lda Invulnerable
        cmp #$40
        bne XVIInjuryArrow
        lda #28
        bne XVIInjuryStore
XVIInjuryArrow:
        cmp #$50
        bne XVIInjuryDone
        lda #52
XVIInjuryStore:
        sta Invulnerable
XVIInjuryDone:
        rts
        ORG $F351
; Diagnostic geometry-aware body mask after P1 admission. Preserve old phase mask for secondary handoff.
XXGeoTail:
        lda $B0
        bne XXGeoFallback
        lda XXGeoMasks,y
        jmp XXStoreMask
XXGeoFallback:
        lda FrameCount
        lsr
        lda #$55
        bcc XXGeoStore
        eor #$FF
XXGeoStore:
        jmp XXStoreMask
        ORG $F367
; XXXV: only FastBudget's BIT/INTIM underflow race enters here.
; Preserve exact read-to-TIM1T epoch translation (30 cycles), then
; use the existing late return: BudgetedSound would necessarily defer.
; No extra arrow, no audio write or discarded queued request.
XXXVFastRearm:
        sec
        sbc #30
        clc
        adc $8A
        sta $8A
        lda #0
        sta $0294
        jmp HXLateReturn
        ORG $F37A
ApplySwordDamage:
        ; XV: cancel old cast on actual projectile damage / relocation.
        lda #0
        sta HaloFrames
        sta HaloRadius
        lda #$58         ; XVIII-G: eight reaction frames, then 52 invulnerable
        sta Invulnerable
        lda #$D0
        cmp $85
        bcc DamageAlreadyQueued
        sta $85
DamageAlreadyQueued:
        lda Level
        cmp #1
        beq LoseLife
        dec Level
        rts
LoseLife:
        lda #0
        sta Lives
        lda #$E0          ; death cue; result cue queued on END entry
        sta $85
ExtraLifeStillHere:
        lda #$90
        sta Invulnerable
        rts

; The old unrendered RangerFleeDiagnostic was removed: B8/B9 are now
; independently positioned projectile X/Y; actual Ranger stays on P1 KnightX.

; Two *intentionally distinct provisional layouts* at stage boundaries.
; Unlike rejected PLAY1-H mirror hack, this is not an X-halo trick:
; we switch geometry together with its exact collision tables.
PlaceStageOrb:
        ldx Stage
        ; Fold visit time and score so regular pendulum play is not
        ; tied to one low-order frame-clock bit.
        lda FrameCount
        lsr
        lsr
        eor FrameCount
        eor ScoreHi
        eor ScoreLo
        eor StageDir
        and #1
        beq OrbPlaceLeft
        lda StageOrbRightX,x
        bne OrbPlaceChosen
OrbPlaceLeft:
        lda StageOrbX,x
OrbPlaceChosen:
        sta OrbX
        lda $86
        ora #4
        sta $86         ; orb dirty flag in phase bit2
        rts

InstallStageLayout:
        lda Stage
        and #1
        beq InstallRepeat
        ldx #15
CopyMirror:
        lda MirrorRects,x
        sta $C0,x
        dex
        bpl CopyMirror
        lda #$21
        sta CTRLPF       ; mirrored obstacle layout, original PLAY1-H
        rts
InstallRepeat:
        ldx #15
CopyRepeat:
        lda RepeatRects,x
        sta $C0,x
        dex
        bpl CopyRepeat
        lda #$20
        sta CTRLPF       ; repeated obstacle layout, changed at stage boundary
        rts

SetWorldColors:
        ; HEALTH-001: persist 1-based Stage REF when updating ball size.
        ; HEALTH-002 CORRECTED: D4/D5 = 00:1, 10:2, 20:4, 30:8 clocks.
        lda Stage
        and #1
        ora #$20
        sta CTRLPF
        ldx Stage
        lda WorldPFColors,x
        sta COLUPF
ColorHaloActive:
        lda WorldBGColors,x
        sta COLUBK
ColorKeepFlash:
        rts

UpdateSound:
        jmp BudgetedSound

GameOver:
        jmp GameOverImpl

WorldPFColors:
        dc.b $00,$C6,$C8,$86,$88,$66,$68,$82,$84
WorldBGColors:
        dc.b $00,$00,$00,$02,$02,$00,$00,$00,$00
HaloBLWidths:
        dc.b $00,$10,$20,$30 ; index 0 unused, L1=2 L2=4 L3=8 color clocks

; Full-body collision expanded rectangles. 3 levels, four solids, 4 bytes each.
; Mirrored copies are frozen original F01Diag_L1/L2/L3 values.
StageOrbX:
        dc.b 0,30,30,30,30,30,30,30,30
StageOrbRightX:
        dc.b 0,126,126,126,126,126,126,126,126

MirrorRects:
        dc.b 9,32,21,52,129,152,21,52,21,48,133,156,113,140,133,156
RepeatRects:
        dc.b 9,32,21,52,89,112,21,52,21,48,133,156,101,128,133,156

        ORG $F44C
XXGeoMasks:
        dc.b $7F,$3F,$3F,$3F,$3F,$1F,$1F,$1F,$1F,$0F,$0F,$0F,$8F,$87,$87,$87,$C7,$C3,$C3,$C3,$E3,$E1,$E1,$E1,$F1,$F0,$F0,$F0,$F8,$F8,$F8,$F8,$FC,$FC,$FC,$FC,$FE,$FE,$FE,$FE
KnockSteps:
        dc.b $88,$8A,$8A,$8C,$90,$94,$88,$8A,$8C,$88,$88
        ORG $F480
; XVI-A: former bank3 F8E1 code moved off the arrow table guard.
; All uses are VBLANK before P1 planner changes KnightX ($AF).
XVIClipPrimaryP1:
        lda $A7
        cmp #16
        bne XVIClipDone
        lda KnightX
        cmp #3
        bcc XVIClipLeft
        sbc #156
        bcc XVIClipDone
        bcs XVIClipIndex
XVIClipLeft:
        lda #2
        sec
        sbc KnightX
XVIClipIndex:
        tay
        lda XVIClipMasks,y
        sta HaloRadius
XVIClipDone:
        rts
XVIClipMasks: dc.b $7F,$3F,$1F,$0F
XVIRMaxLow:
        dc.b 0,0,0,129,129,131,131,133,133,133,134,134
        dc.b 134,134,134,134,134,134,134,134,134,134,134,134
        dc.b 133,132,132,132,132,132,132,132,130,130,130,128
        dc.b 128,0,0,0,0,0,129,133,133,137,137,138
        dc.b 139,139,141,141,142,142,142,142,142,142,142,142
        dc.b 142,142,142,142,142,142,142,142,142,142,142,142
        dc.b 142,142,140,140,140,140,140,140,140,140,136,136
        dc.b 136,136,136,132,132,128,0,0,0,0,0,0
        dc.b 127,127,128,128,128,128,128,128,128,128,128,128
        dc.b 128,128,128,128,128,128,128,128,128
        ORG $F519
UpdateArrow:
        lda ArrowCool
        beq ArrowCooldownDone
        dec ArrowCool
ArrowCooldownDone:
        lda ArrowDX
        bne ArrowIsActive
        rts
ArrowIsActive:
        jsr ArrowSubstep
        lda ArrowDX
        beq FastDone
        jmp FastBudget
FastDone:
        rts
ArrowSubstep:
        ; A single 6502 pixel step every active frame: 3/4-frame cadence
        ; in F1 was measured faster than the attempted #1-mask half-rate.
        jsr StepArrow
        lda ArrowX
        cmp #10
        bcs ArrowMinXOK
        jmp XXXLeftEdge
ArrowMinXOK:
        cmp #151
        bcc ArrowMaxXOK
ArrowBoundaryDestroy:
        jmp XXXRightEdge
ArrowMaxXOK:
        lda ArrowY
        cmp #6  ; upper arena margin, within the M1 row table guard
        bcc XXXBoundaryYDestroy
        cmp #176
        bcs XXXBoundaryYDestroy
        ; Halo intercepts projectile even through solids; checked first.
        lda HaloRadius
        beq TestArrowBody
        lda ArrowX
        sec
        sbc PlayerX
        bcs ArrowHaloAbsX
        eor #$FF
        clc
        adc #1
ArrowHaloAbsX:
        sta $E9
        lda ArrowY
        sec
        sbc PlayerY
        bcs ArrowHaloAbsY
        eor #$FF
        clc
        adc #1
ArrowHaloAbsY:
        tay
        lda $E9
        jsr OctagonOutside
        bcc ArrowShieldZap
TestArrowBody:
        lda ArrowCool
        bne TestArrowWalls
        lda Invulnerable
        bne TestArrowWalls
        lda ArrowX
        sec
        sbc PlayerX
        bcs ArrowBodyAbsX
        eor #$FF
        clc
        adc #1
ArrowBodyAbsX:
        ldy Level
        cmp ArrowCoreHalfW,y
        bcs TestArrowWalls
        lda ArrowY
        sec
        sbc PlayerY
        bcs ArrowBodyAbsY
        eor #$FF
        clc
        adc #1
ArrowBodyAbsY:
        cmp ArrowCoreHalfH,y
        bcs TestArrowWalls
AcceptArrowDamage:
        jsr ApplySwordDamage  ; shared level-down / lose-life / i-frames
XXXBoundaryYDestroy:
        jmp ArrowDestroy
TestArrowWalls:
        ; Two nonoverlapping vertical bands, with independent horizontal pairs.
        ldx #0
        lda ArrowY
        cmp $C2
        bcc ArrowDone
        cmp $C3
        bcc ArrowWallBand
        cmp $CA
        bcc ArrowDone
        cmp $CB
        bcs ArrowDone
        ldx #8
ArrowWallBand:
        lda ArrowX
        cmp $C0,x
        bcc ArrowDone
        cmp $C1,x
        bcc ArrowDestroy
        cmp $C4,x
        bcc ArrowDone
        cmp $C5,x
        bcc ArrowDestroy
ArrowDone:
        rts
ArrowShieldZap:
        lda #$20          ; actual magic interception only
        cmp SoundFrames
        bcc ArrowDestroy
        sta SoundFrames
ArrowDestroy:
ArrowSoundHigherPriority:
        lda #0
        sta ArrowDX
        sta ArrowDY
        rts

        ; Solid central torso, independent of the full movement box.
ArrowCoreHalfW:
        dc.b 0,4,7,13
ArrowCoreHalfH:
        dc.b 0,6,9,13

        ; Exact corresponding shared-address bank trampolines.
FastCadence:
        jsr ArrowSubstep
        lda ArrowDX
        beq FastCadenceDone
        jmp XXIVGuard3
FastCadenceDone:
        rts
        ORG $F5F7
        jmp PlanP1
PlanP1Return:
        lda $FFF9
XVIDeathTick:
        dec Invulnerable
        lda Invulnerable
        cmp #$80
        bne XVIDeathHold
        jmp XVIFinalDeath
XXVFinalResult:
        lda #31           ; first tick on death end, then 30 visible result frames
        sta BonusHi
        lda #$F0
        sta $85
        jmp GameOver
        ds $F619-*,0
XVIFinalDeath:
        lda #0
        sta Invulnerable
        jmp XXVFinalResult
XVIDeathHold:
        lda #3
XVIDeathActors:
        sta ScratchY
        lda #0
        sta ArrowDX
        sta ArrowDY
        sta ArrowCool
        sta HaloFrames
        sta HaloRadius
        jsr ActorBankEnter
        jsr SetWorldColors
        jsr UpdateSound
        jmp GameBankReturn
XVISkraunReaction:
        lda Invulnerable
        bpl XVIInjuryReaction
        ; 16 frames at original death position, four progressive heights.
        sec
        sbc #$81
        lsr
        lsr
        clc
        adc #3
XVIReactionHeight:
        sta $88
        lda #$59
        sta $8B
        lda #$F4
        sta $8C
        bne XVIEnemyReaction
XVIInjuryReaction:
        and #$40
        beq XVIEnemyReaction
        lda HaloFrames
        bne XVIEnemyReaction
        lda $88
        sec
        sbc #4
        sta $88
        lda $8B
        clc
        adc #4
        sta $8B
        bcc XVIEnemyReaction
        inc $8C
XVIEnemyReaction:
        lda $B0
        bpl XVIReactionDone
        and #$0F
        cmp #7
        bcs XVIReactionDone
        lda #8
        sta $A7
XVIReactionDone:
        rts
        ORG $F680
GameBankEnter:
        lda $FFF8
        jmp GameBankTick
        ORG $F690
GameBankReturn:
        lda $FFF9
        rts
EntryRelease:
        lda #0
        sta StagePause
        sta ArrowX
        rts
        ORG $F6A0
GameBankReset:
        lda $FFF9
        jmp $F000

        ; F6 independent bank0 call. Following JMP fetched after switch
        ; at same PC in bank0 ($F6C3); bank2 owns the return RTS at $F6D3.
        ORG $F6A6
FastBudget:
        bit $0285
        bmi HXLateTrampoline
        lda $0284
        cmp #14
        bcc FastBudgetDone
        cmp #35
        bcs FastBudgetRearm
        jmp FastCadence
FastBudgetRearm:
        jmp XXXVFastRearm
FastBudgetDone:
        rts
HXLateTrampoline:
        jmp HXLateReturn
        ORG $F6C0
ActorBankEnter:
        lda $FFF6
        ; XXX: bank2-only gap after the actor bank switch. No live code moved.
XXXLeftEdge:
        cmp #3
        bcc XXXEdgeDestroy
        bit ArrowDX
        bpl XXXEdgeContinue
        jmp XXXVerticalEdge
        ORG $F6D3
ActorBankReturn:
        rts

        ; Preserve the old outward stop, except exact vertical aim.
XXXRightEdge:
        cmp #156
        bcs XXXEdgeDestroy
        bit ArrowDX
        bmi XXXEdgeContinue
        jmp XXXVerticalEdge
        ORG $F6E0
SoundBankEnter:
        lda $FFF7
XXXVerticalEdge:
        lda ArrowMajor
        bpl XXXEdgeDestroy
        lda ArrowMinor
        beq XXXEdgeContinue
        bne XXXEdgeDestroy
        ORG $F6ED
SoundBankReturn:
        rts
        ORG $F6F1
        jmp XVIContact
XVIContactReturn:
        lda $FFF6
XXXEdgeContinue:
        jmp ArrowMaxXOK
XXXEdgeDestroy:
        jmp ArrowDestroy
        ORG $F700
; GAMEPLAY-5 C: exact 48-byte RIOT per-level rectangle gate.
; With current sequential training P1 Y=96 most obstacles do not cross its
; row, but the logic is directional and handles future art/actor Y properly.
; Source truth: only this physical stage's expanded solid cache is inspected.
; Live-range: TryX $90 (min endpoint), TryY $91 (max endpoint) are safe
; after visible frame VBLANK movement has finished, never during CandidateValid.
SwordLineClear:
        lda KnightX
        cmp PlayerX
        bcc SwordOrderA
        sta $91
        lda PlayerX
        sta $90
        jmp SwordStartRects
SwordOrderA:
        sta $90
        lda PlayerX
        sta $91
SwordStartRects:
        ldx #0
SwordRectLoop:
        lda #96          ; frozen current diagnostic P1 centre Y
        cmp $C2,x        ; rect min Y inclusive
        bcc SwordNextRect
        cmp $C3,x        ; rect max Y exclusive
        bcs SwordNextRect
        lda $90          ; min(KnightX, PlayerX)
        cmp $C1,x        ; rect max X exclusive
        bcs SwordNextRect
        lda $91          ; max(KnightX, PlayerX)
        cmp $C0,x        ; rect min X inclusive
        bcc SwordNextRect
        lda #0          ; real solid wall intersects the sword ray
        rts
SwordNextRect:
        txa
        and #$0F
        cmp #12
        beq SwordRayOpen
        inx
        inx
        inx
        inx
        jmp SwordRectLoop
SwordRayOpen:
        lda #1
        rts


; Shared octagonal radial metric: maximum of |dx|,|dy| + half minimum.
; Input A=unsigned |dx| and Y=unsigned |dy|. Output Carry=1 OUTSIDE,
; Carry=0 INSIDE. X is preserved; scratch E9/EA lives only during call.
OctagonOutside:
        sta $E9
        tya
        ldy Level
        cmp AuraHitHalfH,y
        bcs AuraHitOutside
        clc
        adc AuraHitOffset,y
        tay
        lda $E9
        cmp AuraHitWidths,y
        rts
AuraHitOutside:
        sec
        rts
XXVRestart:
        jsr InitializeGame
        lda #0
        sta AttackState
        jmp GameBankReturn
        ORG $F762
; FastBudget already observed the timeout; the later sound BIT would
; necessarily defer (no intervening timer access). Retain color writes.
HXLateReturn:
        pla
        pla
        ldx Stage
        txa
        and #1
        ora #$20
        sta CTRLPF
        lda WorldPFColors,x
        sta COLUPF
        lda WorldBGColors,x
        sta COLUBK
        jmp GameBankReturn
        ORG $F780
GameOverImpl:
        ; Consume presses during result lock, require a fresh edge after.
        jsr XXVResultTick
        lda INPT4
        bmi ResultReleased
        bit $86
        bvs ResultStay
        lda $86
        ora #$40
        sta $86
        lda BonusHi
        bne ResultStay
        jmp XXVRestart
ResultReleased:
        lda $86
        and #$BF
        sta $86
ResultStay:
        lda #0
        sta HaloFrames
        sta AttackState
        sta ArrowDX
        sta OrbMask
        lda #200
        sta $E8          ; suppress stale P1 even before the dedicated screen
        lda #$10
        sta $05          ; do not keep a pair or duplicated missile
        sta CTRLPF       ; no mirror for the END banner
        lda #$0E
        sta COLUPF
        lda #0
        sta COLUBK
        jsr UpdateSound
        jmp GameBankReturn

XVIRMaxHigh:
        dc.b 128,128,128,128,128,128,128,128,128,128,128,128
        dc.b 128,128,128,128,128,128,128,128,128,128,128,128
        dc.b 128,128,128,128,128,128,128,128,128,128,128,128
        dc.b 126,126,126,126,126,126,126,126,0,0,0,0
        dc.b 0,0,135,135,139,139,143,143,147,147,149,149
        dc.b 151,151,152,152,153,153,155,155,156,156,156,156
        dc.b 156,156,156,156,156,156,156,156,156,156,156,156
        dc.b 156,156,156,156,156,156,156,154,154,154,154,154
        dc.b 154,154,154,150,150,150,150,150,150,146,146,146
        dc.b 146,142,142,138,138,134,134,0,0
        ORG $F840
StepArrow:
        lda ArrowMajor
        and #$7F
        sta $EB            ; actor-bank mailbox is dead after ActorBankEnter
        lda ArrowError
        clc
        adc ArrowMinor
        cmp $EB
        bcc ArrowMajorOnly
        sbc $EB
        sta ArrowError
        lda ArrowY
        clc
        adc ArrowDY
        sta ArrowY
        jmp AdvanceArrowX
ArrowMajorOnly:
        sta ArrowError
        bit ArrowMajor
        bpl AdvanceArrowX
        lda ArrowY
        clc
        adc ArrowDY
        sta ArrowY
        rts
AdvanceArrowX:
        lda ArrowX
        clc
        adc ArrowDX
        sta ArrowX
        rts

AuraHitHalfH: dc.b 0,11,18,26
AuraHitOffset: dc.b 0,0,11,29
AuraHitWidths:
        dc.b $07,$07,$07,$07,$07,$07,$05,$05,$05,$03,$03,$0E,$0E,$0E,$0E,$0E
        dc.b $0E,$0E,$0E,$0E,$0E,$0A,$0A,$0A,$0A,$0A,$06,$06,$02,$1C,$1C,$1C
        dc.b $1C,$1C,$1C,$1C,$1C,$1C,$1C,$18,$18,$18,$18,$18,$18,$14,$14,$14
        dc.b $14,$10,$10,$0C,$0C,$08,$08

        ; XX: after both P1 planner exit paths; no work before admission.
        ; $F8B2..$F8FF is unused following the 54-entry halo width table.
        ; No new state; selected actor and player coords still live here.
XXPostPlanMask:
        lda Level
        cmp #3
        bne XXPlanReturn
        lda HaloFrames
        bne XXPlanReturn
        lda $BE
        bne XXPlanReturn
        lda $E4
        cmp #2
        bcs XXPlanReturn
        tax
        beq XXActorReady
        ldx #7
XXActorReady:
        lda $D2,x
        ora $D3,x
        bne XXCheckOverlap
        lda $D5,x
        bmi XXCheckOverlap
        lda $D6,x
        bpl XXPlanReturn
XXCheckOverlap:
        lda $D0,x
        sec
        sbc PlayerX
        clc
        adc #20
        cmp #40
        bcs XXPlanReturn
        tay
        lda $D1,x
        sec
        sbc PlayerY
        clc
        adc #24
        cmp #48
        bcs XXPlanReturn
        jmp XXGeoTail
XXStoreMask:
        sta $A6
XXPlanReturn:
        jmp PlanP1Return

KnockHitNear:
        jmp KnockFreshImpact
        ORG $F900
; Incremental swept knockback. Same two actor slots, no additional RIOT.
Knockback:
        cmp #$30
        beq KnockHitNear
        jmp KnockAdvance
KnockAdvance:
        ; Count down 12/16/20 frames. Direction/facing packed in old facing byte.
        and #$3F
        tay
        lda KBFacing,x
        lsr
        lsr
        lsr
        lsr
        and #7
        sta KBNewX
        cmp #4
        bcs KBDiagonalGate
        lda KnockPattern-1,y
        and #1
        bpl KBStepGate
KBDiagonalGate:
        lda KnockPattern-1,y
        and #2
KBStepGate:
        pha
        dec KBRest,x
        lda KBRest,x
        cmp #$80
        bne KBKeepCount
        lda #0
        sta KBRest,x
        lda KBFacing,x
        and #8
        sta KBFacing,x
KBKeepCount:
        pla
        bne KBStepNow
        jmp KBExit
KBStepNow:
        ldy KBNewX
        lda KBX,x
        clc
        adc KnockDX,y
        cmp #23
        bcc KBKeepX
        cmp #144
        bcc KBSaveX
KBKeepX:
        lda KBX,x
KBSaveX:
        sta KBNewX
        lda KBY,x
        clc
        adc KnockDY,y
        cmp #33
        bcc KBKeepY
        cmp #156
        bcc KBSaveY
KBKeepY:
        lda KBY,x
KBSaveY:
        sta KBNewY
KBSweep:
        ; If neither axis moved, don't cancel a strike.
        lda KBNewX
        cmp KBX,x
        bne KBBounds
        lda KBNewY
        cmp KBY,x
        beq KBExit
KBBounds:
        ; Bounding rectangle of entire path, inflated by knight half extents.
        ; More conservative than diagonal geometry, no wall tunnelling.
        lda KBNewX
        cmp KBX,x
        bcc KBXMinNew
        lda KBX,x
        sec
        sbc #4
        sta $E8
        lda KBNewX
        bcs KBXMax
KBXMinNew:
        sec
        sbc #4
        sta $E8
        lda KBX,x
KBXMax:
        clc
        adc #4
        sta $E9
        lda KBNewY
        cmp KBY,x
        bcc KBYMinNew
        lda KBY,x
        sec
        sbc #8
        sta $EA
        lda KBNewY
        bcs KBYMax
KBYMinNew:
        sec
        sbc #8
        sta $EA
        lda KBY,x
KBYMax:
        clc
        adc #8
        sta $EB
        ; All eight stages have paired rectangular solids sharing Y bands.
        ; A legal knight (Y33..155), even swept by 12 clocks, cannot span
        ; both bands (minimum gap >40). Check only the intersected band.
        ldy #0
        lda $EA
        cmp $C3
        bcc KBBand
        lda $EB
        cmp $CA
        bcc KBApply
        ldy #8
KBBand:
        lda $E9
        cmp $C0,y
        bcc KBApply          ; left of both rectangles
        cmp $C4,y
        bcc KBLeftRect
        lda $E8
        cmp $C5,y
        bcc KBExit
        bcs KBApply
KBLeftRect:
        lda $E8
        cmp $C1,y
        bcc KBExit
KBApply:
        lda KBNewX
        sta KBX,x
        lda KBNewY
        sta KBY,x

KBExit:
        jmp KnockBankReturn
KnockDX: dc.b 1,-1,0,0,1,-1,1,-1
KnockDY: dc.b 0,0,1,-1,1,1,-1,-1
KnockPattern: dc.b 0,3,0,3,0,3,0,3,3,3,3,3,3,3,3,3,3,3,3,3
        ; 20 is the maximum legal countdown. Keep the table address and
        ; replace only its unreachable suffix; preserve all other labels.
KnockFreshImpact:
        bit $F3               ; boss frame marker, never the blade verdict in F2
        bmi KnockBossInit
        lda KBRest,x
        bpl KnockNormalInit
        jmp KnockAdvance      ; normal knight keeps legacy treatment
KnockBossInit:
        ldy Level
        dey                   ; 0..2; no dependence on sword-hit pixel verdict
        jmp KnockInit
KnockNormalInit:
        ldy $F2               ; 3..5, with same-frame growth as before
        jmp KnockInit
        ORG $FA1A
; Only called while awaiting start, or when initialization enters that state.
; Phase bit 4 = SELECT held; bit 5 = Expert. RESET wins. A fresh FIRE
; consumes the mode selected by this frame before entering gameplay.
TitleSeedSelect:
        lda $86
        ora #$10
        sta $86
TitleSelectInput:
        lda SWCHB
        lsr
        lsr
        bcc TitleSelectDown
        lda $86
        and #$EF
        jmp TitleSelectStore
TitleSelectDown:
        lda #$10
        bit $86
        bne TitleSelectDone
        lda $86
        eor #$30
TitleSelectStore:
        sta $86
TitleSelectDone:
        jmp TitleMaybeStart
        ORG $FA40
; ScoreTop is a glyph offset (0..45); prompt 50 never counts.
RecordBest:
        lda Stage
        beq RecordDone
        bit AttackState
        bmi RecordDone
        lda ScoreTop
        cmp #50
        bcs RecordDone
        cmp $BB
        bcc RecordDone
        bne RecordStore
        lda ScoreHi
        cmp $99
        bcc RecordDone
        bne RecordStore
        lda ScoreLo
        cmp $98
        bcc RecordDone
        beq RecordDone
RecordStore:
        lda ScoreTop
        sta $BB
        lda ScoreHi
        sta $99
        lda ScoreLo
        sta $98
RecordDone:
        rts
        ORG $FA71
; Configure one second band. This only adds an actor to the selected
; primary frame. The actor bank owns selection, gameplay and strike gating.
; Zero is outside the descending odd second-row counter.
P1Switch    = $B0
P1NextY     = $AF
P1Delay     = $A5
P1Fine      = $87
P1Pose      = $8F
P1Origin    = $E8
P1P0Height  = $88
P1P0Bottom  = $97
P1Budget    = $0284
P1ScratchX  = $90
P1ScratchY  = $91
P1ScratchPose = $92

PlanP1:
        jsr XVIClipPrimaryP1
        jsr XVISkraunReaction
        lda #0
        sta P1Switch
        bit $0285
        bpl P1BudgetCheck
P1PlanEarlyReturn:
        jmp XXPostPlanMask
P1BudgetCheck:
        lda P1Budget
        cmp #13
        bcc P1PlanEarlyReturn
        cmp #44
        bcs P1PlanEarlyReturn
        lda $BE
        bne P1PlanEarlyReturn
        lda $D4
        and #$FC
        cmp #$70
        bne XEntryK2
        ldx #0
        jsr XEntryPartial
        bcs P1PlanEarlyReturn
XEntryK2:
        lda $DB
        and #$FC
        cmp #$70
        bne XEntryChecked
        ldx #7
        jsr XEntryPartial
        bcs P1PlanEarlyReturn
XEntryChecked:
        lda $E3
        cmp #$10
        bcs P1PlanEarlyReturn
        lda $A7
        cmp #16
        beq XIPlanSave
        cmp #52
        bne P1PlanEarlyReturn
        ; L3 halo owns P1 initially. Only release after its lower edge.
        ; The existing early HMOVE blanks 8 clocks on its raster row.
        ; Stages 3/4 have gray COLUBK; do not introduce a new visible bar.
        lda Stage
        cmp #3
        bcc XIHaloBackgroundOK
        cmp #5
        bcc P1PlanEarlyReturn
XIHaloBackgroundOK:
        lda ArrowDX
        bne P1PlanEarlyReturn
        lda PlayerX
        cmp #131
        bcs P1PlanEarlyReturn ; right clipped halo has non-FF P1 mask
        lda PlayerY
        cmp #151
        bcs P1PlanEarlyReturn ; no unsigned wrap in lower band
XIPlanSave:
        lda $90
        pha
        lda $91
        pha
        lda $92
        pha
        lda $A7
        cmp #52
        bne XIOrdinaryPick
        jmp XIHaloPick
XIOrdinaryPick:
        lda $E4
        cmp #2
        beq P1AfterRanger
        eor #1
        beq P1TryK1
        ldx #7
        bne P1TryKnight
P1AfterRanger:
        ldx #0
        lda $D5
        bne P1TryKnight
        ldx #7
        bne P1TryKnight
P1TryK1:
        ldx #0
P1TryKnight:
        lda $D5,x
        beq P1TryRanger
        bmi P1TryRanger
        lda $D6,x
        bmi P1TryRanger
        lda #170
        sec
        sbc $D1,x
        and #$FE
        sta P1ScratchY
        lda $D0,x
        sta P1ScratchX
        lda $D2,x
        bne P1KnightWarning
        lda $D3,x
        bne P1KnightStrike
        ; D6 sign was checked at P1TryKnight, no intervening writer.
        beq P1WalkNormal     ; Z=1 from the preceding strike check
        ORG $FB2D             ; preserve all suffix addresses
P1WalkNormal:
        lda $D6,x
        and #4
        beq P1KnightFacing
        lda #3
P1KnightFacing:
        tay
        lda P1ScratchX
        cmp PlayerX
        bcs P1Turn
        bcc P1PoseDone
P1KnightWarning:
        ldy #1
        bne P1Locked
P1KnightStrike:
        ldy #2
P1Locked:
        lda $D6,x
        and #8
        beq P1PoseDone
P1Turn:
        tya
        ora #8
        tay
P1PoseDone:
        ; Low 3 art bits and bit 3 REFP1 unchanged. Bit 4 identifies neutral K2.
        tya
        and #7
        cmp #4
        bcs XIVPoseReady  ; Ranger does not get knight identity bit
XIVNeutral:
        cpx #7
        bne XIVPoseReady
        tya
        ora #$10
        tay
XIVPoseReady:
        sty P1ScratchPose
        jmp P1Validate
P1BadRanger:
        jmp P1Reject
P1TryRanger:
        lda $A7
        cmp #52
        beq XIRangerAllowed
        lda $E4
        cmp #2
        beq P1BadRanger
XIRangerAllowed:
        lda $E3
        bmi P1BadRanger
        and #1
        beq P1BadRanger
        lda $DE
        sta P1ScratchX
        lda #170
        sec
        sbc $DF
        sta P1ScratchY
        ldy #4
        ; PlanP1 rejects E3 >= $10 before any planner entry; unchanged E3.
        bne P1RangerActive    ; Z=0 from LDY #4
        ORG $FB8C             ; preserve all suffix addresses
P1RangerActive:
        lda $E0
        beq P1RangerRelease
        iny
        bne P1RangerPlayerFace
P1RangerRelease:
        lda $E1
        beq P1RangerOldFace
        ldy #6
        lda ArrowDX
        beq P1RangerOldFace
        bmi P1Turn
        bpl P1PoseDone
P1RangerOldFace:
        lda $E3
        and #8
        bne P1Turn
        beq P1PoseDone
P1RangerPlayerFace:
        lda P1ScratchX
        cmp PlayerX
        bcs P1Turn
        bcc P1PoseDone

P1Validate:
        ; Active M1 shares COLUP1. Old qualified handoffs were neutral knight
        ; pairs only, now unequal in tint. Retain the primary actor/arrow.
        lda ArrowDX
        beq P1Geometry
P1RejectArrow:
        jmp P1Reject
        ORG $FBBA             ; keep all following code addresses stable
P1Geometry:
        lda P1ScratchX
        cmp #90
        bcs XFAbsoluteX
        cmp #14
        bcc XFAlternate
        ; P1Geometry can only be entered with ArrowDX=0; no intervening write.
        bcs P1BaseCheck      ; CMP #14 established carry; no redundant RAM read
        ORG $FBC8            ; preserve the JSR address and return stack bytes
P1BaseCheck:
        jsr XIBaseX         ; physical origin is PlayerX during aura
        sec
        sbc P1ScratchX
        clc
        adc #8
        cmp #16             ; -8..7 signed HMP1 displacement
        bcs XFAlternate
        bcc XFYGeometry
XFAbsoluteX:
        cmp #150
        bcc XFYGeometry
XFAlternate:
        jmp P1Alternate
XFYGeometry:
        lda P1ScratchY
        cmp #$A0
        bcs P1Reject
        ; Choose the odd sample five rows before the lower top.
        ora #1
        clc
        adc #18
        cmp #89
        beq P1Reject
        cmp #99
        beq P1Reject
        tay
        adc #4
        cmp P1Origin
        bcs P1Alternate
        tya
        sec
        sbc #1
        sec
        sbc P1P0Bottom
        cmp P1P0Height
        bcc P1Reject
        sbc #1
        cmp P1P0Height
        bcc P1Reject
        ; Precompute standard SEC/SBC #15 rough and fine, using the
        ; six-iteration offset of the physical RESP1 transition.
        lda P1ScratchX
        cmp #90
        bcc XFRelative
        ldx #0
        sec
        sbc #90
P1Rough:
        sbc #15
        bcc P1Finish
        inx
        bne P1Rough
P1Finish:
        eor #7
        asl
        asl
        asl
        asl
        jmp XFStore
XFRelative:
        jsr XIBaseX
        sec
        sbc P1ScratchX
        asl
        asl
        asl
        asl
        ldx #$80            ; negative delay selects fine-only handoff
XFStore:
        sta P1Fine
        stx P1Delay
        lda P1ScratchY
        sta P1NextY
        lda P1ScratchPose
        sta P1Pose
        sty P1Switch
        jmp P1Reject
P1Alternate:
        lda P1ScratchPose
        and #7
        cmp #4
        bcs P1Reject
        jmp P1TryRanger
P1Reject:
        pla
        sta $92
        pla
        sta $91
        pla
        sta $90
        jmp XXPostPlanMask

; Full-mask gate only for admitted entrant; signed top Y is rejected by unsigned bound.
XEntryPartial:
        lda $D0,x
        cmp #3
        bcc XEntryBad
        cmp #156
        bcs XEntryBad
        lda $D1,x
        cmp #1
        bcc XEntryBad
        cmp #169
        rts
XEntryBad:
        sec
        rts
; Halo branch chooses lowest legal actor in fixed tested absolute-X band.
; All entry/arrow/P0/timer guards remain. No new RAM.
XIBaseX:
        lda $A7
        cmp #52
        bne XIBaseKnight
        lda PlayerX
        rts
XIBaseKnight:
        lda $AF
        rts
; Carry clear = eligible physical X (absolute or fine-only). Scratch X is saved by caller.
XIActorX:
        cmp #90
        bcs XIAbsCheck
        cmp #14
        bcc XIBadX
        sta P1ScratchX
        lda PlayerX
        sec
        sbc P1ScratchX
        clc
        adc #8
        cmp #16
        rts
XIAbsCheck:
        cmp #150
        rts
XIBadX:
        sec
        rts
XIHaloPick:
        ldx #0
        lda $D5
        beq XIHaloSecond
        lda $D0
        jsr XIActorX
        bcs XIHaloSecond
        lda $DC
        beq XIHaloFirst
        lda $D7
        jsr XIActorX
        bcs XIHaloFirst
        lda $D1
        cmp $D8
        bcs XIHaloFirst
XIHaloSecond:
        ldx #7
        lda $DC
        beq XIHaloRanger
        lda $D7
        jsr XIActorX
        bcs XIHaloRanger
XIHaloFirst:
        lda $E3
        and #1
        beq XIHaloKnight
        lda $DE
        jsr XIActorX
        bcs XIHaloKnight
        lda $DF
        cmp $D1,x
        bcs XIHaloRanger
XIHaloKnight:
        jmp P1TryKnight
XIHaloRanger:
        jmp P1TryRanger
XVIKMin:
        dc.b 255,120,120,118,118,118,116,116,116,116,116,116
        dc.b 116,116,115,115,115,115,115,115,115,115,115,115
        dc.b 116,116,116,116,116,116,117,117,118,119,119,121
        dc.b 121,255,255,255,122,118,118,114,114,114,114,114
        dc.b 110,110,110,110,110,110,110,110,109,109,109,109
        dc.b 109,109,109,109,109,109,109,109,109,109,109,109
        dc.b 109,109,110,110,110,110,110,110,111,111,114,114
        dc.b 114,115,115,119,119,123,255,255,255,255,116,116
        dc.b 112,112,108,108,104,104,104,104,100,100,100,100
        dc.b 100,100,96,96,96,96,96,96,96,96,95,95
        dc.b 95,95,95,95,95,95,95,95,95,95,95,95
        dc.b 95,95,95,95,95,96,96,96,96,96,96,97
        dc.b 97,100,100,100,100,101,101,104,104,105,105,109
        dc.b 109,113,113,117,117,255,255,255,255,124,124,124
        dc.b 124,124,124,124,124,123,123,123,123,123,123,123
        dc.b 123,123,123,123,123,123,123,123,123,123,123,123
        dc.b 123,123,123,123,123,123,123,123,123,123,123,123
        dc.b 123,123,123,123,123,123,123,123,123,123,123,123
        dc.b 123,123,123,123,123,123,123,123,124,124,124,124
        dc.b 124,124,125,125,255,255
XVIKMax:
        dc.b 0,129,129,131,131,131,133,133,133,133,135,135
        dc.b 135,135,135,135,135,135,135,135,135,135,135,135
        dc.b 135,135,134,134,134,134,133,133,132,131,131,129
        dc.b 129,0,0,0,129,133,133,137,137,137,137,139
        dc.b 141,141,141,141,143,143,143,143,143,143,143,143
        dc.b 143,143,143,143,143,143,143,143,143,143,143,143
        dc.b 143,143,143,143,142,142,142,142,141,141,138,138
        dc.b 138,137,137,133,133,129,0,0,0,0,127,127
        dc.b 127,127,129,129,129,129,129,129,129,129,129,129
        dc.b 129,129,129,129,129,129,129,129,129,129,129,129
        dc.b 129,129,129,129,129,129,129,129,129,129,129,129
        dc.b 129,129,129,129,129,129,129,129,129,129,129,129
        dc.b 129,129,129,129,129,129,129,129,129,129,129,128
        dc.b 128,128,128,127,127,0,0,0,0,135,135,139
        dc.b 139,143,143,147,147,147,147,151,151,151,151,153
        dc.b 153,155,155,155,155,157,157,157,157,157,157,157
        dc.b 157,157,157,157,157,157,157,157,157,157,157,157
        dc.b 157,157,157,157,157,157,156,156,156,156,155,155
        dc.b 152,152,152,152,151,151,148,148,147,147,143,143
        dc.b 139,139,135,135,0,0
XVIRMin:
        dc.b 255,255,255,120,120,119,118,118,117,117,117,117
        dc.b 116,116,116,116,116,116,116,116,116,116,117,117
        dc.b 117,117,117,117,117,117,117,117,119,119,119,121
        dc.b 121,255,255,255,255,255,122,118,118,115,115,115
        dc.b 114,114,111,111,111,111,110,110,110,110,110,110
        dc.b 110,110,110,110,110,110,110,110,110,110,110,110
        dc.b 111,111,111,111,111,111,111,111,111,111,115,115
        dc.b 115,115,115,119,119,123,255,255,255,255,255,255
        dc.b 116,116,112,112,108,108,105,105,104,104,101,101
        dc.b 101,101,100,100,97,97,97,97,96,96,96,96
        dc.b 96,96,96,96,96,96,96,96,96,96,96,96
        dc.b 96,96,96,97,97,97,97,97,97,97,97,97
        dc.b 97,101,101,101,101,101,101,105,105,105,105,109
        dc.b 109,113,113,117,117,255,255,255,255,255,255,125
        dc.b 125,125,125,124,124,124,124,124,124,124,124,124
        dc.b 124,124,124,124,124,124,124,124,124,124,124,124
        dc.b 124,124,124,124,124,124,124,124,124,124,124,124
        dc.b 124,124,124,124,124,124,124,124,124,124,124,124
        dc.b 124,124,124,124,124,124,125,125,125,125,125,125
        dc.b 125,125,125,125,255,255
        ORG $FF96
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
        ORG $FFA4
XXIVGuard3:
        bit $0285
        bmi XXIVGuardDone
        lda $0284
        cmp #10
        bcc XXIVGuardDone
        cmp #35
        bcs XXIVGuardRearm
        jsr ArrowSubstep
        lda ArrowDX
        bne XXIVGuard3     ; guarded by real RIOT time, not an arbitrary step count
        jmp XXIVGuardDone

; Release in overscan after the centred frame. Exit may also cross X80.
EntryReturn:
        lda StagePause
        cmp #$A2
        bne EntryHold
        lda PlayerX
        cmp #80
        bne EntryHold
        jmp EntryRelease
EntryHold:
        rts
        ds $FFCE-*,0
XXIVGuardRearm:
        jmp H9RearmSound
XXIVGuardDone:
        rts
        ORG $FFD2
ExitFinish:
        lda #0
        sta HaloFrames
        sta HaloRadius
        jmp NextStage
        ORG $FFE0
KnockBankReturn:
        lda $FFF6
        jmp Knockback       ; entry fetched here after bank0 switch
        ORG $FFE6
ExitKeepProps:
        lda StagePause
        and #2
        sta OrbMask
        lda #0
        sta HaloFrames
        sta HaloRadius
        rts
        ORG $FFFC
        dc.w GameBankReset
        dc.w GameBankReset

