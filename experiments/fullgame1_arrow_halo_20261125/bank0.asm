; MAIN VI A-D arcade-overhaul candidate, derived from byte-exact PR80/F1.
; F6/NTSC: two knight actor slots plus one sequential Ranger, shared P1 path.
; Candidate is developer-observed; see the handoff for measured limits.
        processor 6502
COLUP1    = $07
NUSIZ1    = $05
AUDC0     = $15
AUDF0     = $17
AUDV0     = $19
PlayerX   = $80
PlayerY   = $81
Level     = $82
FrameCount= $8D
JoyState  = $83
HalfW     = $98
HalfH     = $99
HaloFrames= $9E
AttackState = $9F     ; bit 7 waits for FIRE, bits 0/1 track hit knight slots
HaloRadius= $A0
ArrowMajor= $A1     ; bit 7 selects Y as the major axis
ArrowMinor= $A2
ArrowDX   = $A3
ArrowDY   = $A4
KnightDir = $A5
Stage     = $AA
StageDir  = $AB
Lives     = $AC
ScoreLo   = $AD
ScoreHi   = $AE
ScoreTop  = $84      ; high decimal digit as five-row glyph offset
KnightX   = $AF
SwordWarn = $B0
SwordStrike=$B1
ArrowError= $B2     ; projectile error accumulator
Invuln    = $B3
StageKills= $B4
KillsNeed = $B5
ArrowX    = $B8
ArrowY    = $B9
BonusLo   = $BC
BonusHi   = $BD
StagePause= $BE
SoundFrames=$BF
K1X       = $D0
K1Y       = $D1
K1Warn    = $D2
K1Strike  = $D3
K1Rest    = $D4
K1Alive   = $D5
K1Facing  = $D6
K2X       = $D7
K2Y       = $D8
K2Warn    = $D9
K2Strike  = $DA
K2Rest    = $DB
K2Alive   = $DC
K2Facing  = $DD
RX        = $DE
RY        = $DF
RDraw     = $E0
RRelease  = $E1
RCool     = $E2
RAlive    = $E3
DrawSlot  = $E4
Reserves  = $E5
ResWait   = $E6
NextSlot  = $E7
EnemyBottom = $E8
ScratchIX = $E8
ScratchMin=$E9
ScratchMax=$EA
ScratchY  = $EB
WorldPFPtr= $EC
WorldShift= $EE
AuxMode   = $EF
        SEG GameAux
        ORG $F000
ColdBoot:
        jmp ColdGateway
        nop
        nop
        nop
; Bounded two-segment refinement of the conservative LOS (old fast path first).
; ScratchMin/Max = x bounds; ScratchIX/Y = y bounds. No new RAM.
RangerLaneRefined:
        ; Exact same decision: both rounded half boxes are subsets of the
        ; whole bounding box, so a clear whole box implies clear halves.
        ; For axis-aligned shots preserve the original whole-box test.
        lda RX
        cmp PlayerX
        beq LaneAxisOnly
        lda RY
        cmp PlayerY
        bne RefineYDiff
LaneAxisOnly:
        jmp RangerHasClearLane
RefineYDiff:
        lda RX
        cmp PlayerX
        bcs Half0XHigh
        sta ScratchMin
        clc
        adc PlayerX
        ror
        adc #0
        sta ScratchMax
        jmp Half0XDone
Half0XHigh:
        sta ScratchMax
        clc
        adc PlayerX
        ror
        sta ScratchMin
Half0XDone:
        lda RY
        cmp PlayerY
        bcs Half0YHigh
        sta ScratchIX
        clc
        adc PlayerY
        ror
        adc #0
        sta ScratchY
        jmp Half0YDone
Half0YHigh:
        sta ScratchY
        clc
        adc PlayerY
        ror
        sta ScratchIX
Half0YDone:
        jsr LaneHalfBox
        beq RefineBlocked
        lda PlayerX
        cmp RX
        bcs Half1XHigh
        sta ScratchMin
        clc
        adc RX
        ror
        adc #0
        sta ScratchMax
        jmp Half1XDone
Half1XHigh:
        sta ScratchMax
        clc
        adc RX
        ror
        sta ScratchMin
Half1XDone:
        lda PlayerY
        cmp RY
        bcs Half1YHigh
        sta ScratchIX
        clc
        adc RY
        ror
        adc #0
        sta ScratchY
        jmp Half1YDone
Half1YHigh:
        sta ScratchY
        clc
        adc RY
        ror
        sta ScratchIX
Half1YDone:
        jmp LaneHalfBox
RefineBlocked:
        lda #0
        rts
LaneHalfBox:
        ldx #0
LaneBand:
        lda ScratchY
        cmp $C2,x
        bcc LaneNextBand
        lda ScratchIX
        cmp $C3,x
        bcs LaneNextBand
        lda ScratchMax
        cmp $C0,x
        bcc LaneNextBand
        lda ScratchMin
        cmp $C1,x
        bcc RefineBlocked
        lda ScratchMax
        cmp $C4,x
        bcc LaneNextBand
        lda ScratchMin
        cmp $C5,x
        bcc RefineBlocked
LaneNextBand:
        cpx #8
        beq RefineClear
        ldx #8
        bne LaneBand
RefineClear:
        lda #1
        rts

AuraMaxXLevel3:
        dc.b 127,135,135,139,139,143,143,147,147,147,147,151
        dc.b 151,151,151,151,151,155,155,155,155,155,155,155
        dc.b 155,155,155,155,155,155,155,155,155,155,155,155
        dc.b 155,155,155,155,155,155,155,155,155,155,155,151
        dc.b 151,151,151,151,151,147,147,147,147,143,143,139
        dc.b 139,135,135
        ORG $F100
ActorEntry:
        lda ScratchY
        beq ActorsRunning
        cmp #2
        beq ActorsRespawning
        jmp ActorInitialize
        nop
        nop
        nop
ActorsRespawning:
        jsr RepositionSurvivors
        jsr ChooseP1
        jmp AuxiliaryReturn
ActorsRunning:
        jsr Knight1Tick
        jsr Knight2Tick
        jsr RangerTick
        jsr ReserveTick
        jsr ChooseP1
        jmp AuxiliaryReturn

ActorInitialize:
        ldx #7
        lda #0
ClearActorRAM:
        sta $D0,x
        sta $D8,x
        sta $E0,x
        sta $E8,x
        dex
        bpl ClearActorRAM
        lda #3
        sta K1Alive
        ldx #0
        jsr SpawnKnight
        ldx #7
        jsr SpawnKnight
        lda #3
        sta K2Alive
        lda $B6                 ; stage setup's remaining knight quota
        sta Reserves
        lda $B7                 ; pack future Rangers into the high nibble
        asl
        asl
        asl
        asl
        ora Reserves
        sta Reserves
        lda #0
        sta NextSlot
        jmp LabInitFinish

Knight1Tick:
        ldx #0
        jmp KnightTick
Knight2Tick:
        ldx #7
KnightTick:
        lda K1Alive,x
        bne KnightExists
        rts
KnightExists:
        jmp IXEntryGate
IXKnightCombat:
        lda HaloFrames
        beq KnightTimer
        lda KnightAttackBit,x
        bit AttackState
        bne KnightTimer
        jsr KnightWithinHalo
        bcs KnightTimer
        lda KnightAttackBit,x
        ora AttackState
        sta AttackState
        lda K1Alive,x
        sec
        sbc Level
        beq KnightDefeated
        bcc KnightDefeated
        sta K1Alive,x
        lda #$90               ; short existing impact envelope
        jsr QueueSound
        jmp KnockBankEnter
KnightDefeated:
        lda #0
        sta K1Rest,x
        sta K1Facing,x
        sta K1Alive,x
        jmp AwardKnight
KnightTimer:
        lda K1Warn,x
        beq KnightTryStrike
        dec K1Warn,x
        bne KnightReturn
        jsr SwordAdvance
        lda #11
        sta K1Strike,x
        ; Audible sword hit-window cue. Strike outranks prior warning.
        lda #$A0
        jsr QueueSound
KnightReturn:
        rts
KnightTryStrike:
        lda K1Strike,x
        beq KnightTryRest
        dec K1Strike,x
        jsr KnightCanHit
        beq NoKnightHit
AcceptKnightDamage:
        jsr DamagePlayer
NoKnightHit:
        lda K1Strike,x
        bne KnightReturn
        ldy Level
        lda KnightRestByLevel,y ; shorter rest tracks Skraun power, not a slower player
        sta K1Rest,x
        rts
KnightTryRest:
        jmp KnightRestDispatch
KnightReady:
        jsr KnightInRange
        beq KnightChase
        lda #14
        sta K1Warn,x
        ; Short telegraph cue: never interrupt an existing sound event.
        lda #$B0
        jsr QueueSound
        lda K1X,x
        cmp PlayerX
        bcc FaceRight
        lda #8
        sta K1Facing,x
        rts
FaceRight:
        lda #0
        sta K1Facing,x
        rts
KnightChase:
        ; Keep actual K1/K2 collision rectangles consistent with the world.
        ; All three trials run offscreen in F6 bank0, not in the 76c kernel.
        txa
        eor FrameCount
        and #7
        tay
        lda K1X,x
        cmp PlayerX
        beq IXAxisStep
        lda K1Y,x
        cmp PlayerY
        beq IXAxisStep
        tya
        and #1
        beq KnightReturn
        bne KnightMoveStart
IXAxisStep:
        lda IXAxisCadence,y
        beq KnightReturn
KnightMoveStart:
        lda K1X,x
        sta ScratchMin
        lda K1Y,x
        sta ScratchMax
        lda K1X,x
        cmp PlayerX
        beq KnightStepY
        bcc KnightMoveRight
        cmp #24
        bcc KnightStepY
        dec K1X,x
        jmp KnightStepY
KnightMoveRight:
        cmp #143
        bcs KnightStepY
        inc K1X,x
KnightStepY:
        lda PlayerY
        cpx #0
        beq KnightTargetReady
        ldy K1Alive           ; preserve Z across JSR
        jsr PairTargetY       ; bounded trailing flank
KnightTargetReady:
        cmp K1Y,x
        beq KnightMovementCheck
        bcs KnightMoveDown
        lda K1Y,x
        cmp #34
        bcc KnightMovementCheck
        dec K1Y,x
        jmp KnightMovementCheck
KnightMoveDown:
        lda K1Y,x
        cmp #155
        bcs KnightMovementCheck
        inc K1Y,x
KnightMovementCheck:
        ; Prefer full diagonal step; else X-only; else Y-only.
        ; These are actual logical actor positions used by combat and shots.
        jsr KnightBlocked
        beq KnightMovementDone
        lda K1Y,x
        cmp ScratchMax
        beq KnightRejectX
        sta ScratchY
        lda ScratchMax
        sta K1Y,x
        lda K1X,x
        cmp ScratchMin
        beq KnightMovementDone
        jsr KnightBlocked
        beq KnightMovementDone
        lda ScratchMin
        sta K1X,x
        lda ScratchY
        sta K1Y,x
        jsr KnightBlocked
        beq KnightMovementDone
        lda ScratchMax
        sta K1Y,x
KnightMovementDone:
        jmp IXGaitIfMoved
KnightRejectX:
        lda ScratchMin
        sta K1X,x
        rts

KnightBlocked:
        ; Select the vertical band first; stage 5 has different X ranges.
        ; Normal actor movement and spawns keep Y in 33..155 inclusive:
        ; y+8 is always >= top min; y-8 is always < bottom max.
        ldy #0
        lda K1Y,x
        sec
        sbc #8
        cmp $C3
        bcc KnightCheckX
        adc #15
        cmp $CA
        bcc KnightNotBlocked
        ldy #8
KnightCheckX:
        lda K1X,x
        clc
        adc #4
        cmp $C0,y
        bcc KnightNotBlocked
        cmp $C4,y
        bcc KnightCheckLeft
        sbc #8
        cmp $C5,y
        bcc KnightBlockedYes
        bcs KnightNotBlocked
KnightCheckLeft:
        sbc #7
        cmp $C1,y
        bcc KnightBlockedYes
KnightNotBlocked:
        lda #0
        rts
KnightBlockedYes:
        lda #1
        rts
        ; Knight damage moves the following local helpers.

KnightInRange:
        lda PlayerX
        sec
        sbc K1X,x
        bcs KnightAbsX
        eor #$FF
        clc
        adc #1
KnightAbsX:
        ldy Level
        cmp SwordWarnX,y
        bcs KnightOut
        lda PlayerY
        sec
        sbc K1Y,x
        bcs KnightAbsY
        eor #$FF
        clc
        adc #1
KnightAbsY:
        cmp SwordWarnY,y
        bcs KnightOut
        lda #1
        rts
KnightOut:
        lda #0
        rts
KnightWithinHalo:
        ; The P1 artwork is offset within its 8 clocks. Decode real
        ; facing as SelectEnemyArtImpl does, including the locked poses.
        lda K1Warn,x
        ora K1Strike,x
        bne KnightBodyLocked
        lda K1Facing,x
        bmi KnightBodyLocked
        lda K1X,x
        cmp PlayerX
        bcc KnightBodyRight
        bcs KnightBodyLeft
KnightBodyLocked:
        lda K1Facing,x
        and #8
        beq KnightBodyRight
KnightBodyLeft:
        lda #2
        bne KnightBodyOffset
KnightBodyRight:
        lda #$FF
KnightBodyOffset:
        clc
        adc K1X,x
        ldy K1Y,x
        jmp BodyWithinAura
        ds $F314-*,0

KnightCanHit:
        lda $A7            ; render-owned P1 height; 52 means borrowed for aura
        cmp #52
        beq KnightIsHidden
        cpx #0
        bne KnightCheck2Visible
        lda DrawSlot
        beq KnightIsVisible
        bne KnightIsHidden
KnightCheck2Visible:
        lda DrawSlot
        cmp #1
        beq KnightIsVisible
KnightIsHidden:
        lda #0
        rts
KnightIsVisible:
        lda SwordStrike    ; snapshot drawn during the current visible frame
        beq KnightOut
KnightHitWindow:
        lda Invuln
        bne KnightOut
KnightHitCheck:
        jsr SwordOverlapsBody
        beq KnightOut
KnightHitObstacleCheck:
SwordTestObstacles:
        ; Physical solids $C0-$CF are now unexpanded 4 x 4B.
        ; Test horizontal cast from attackerY through each rectangle.
        stx ScratchIX
        lda K1X,x
        cmp PlayerX
        bcc OrderKnightFirst
        sta ScratchMax
        lda PlayerX
        sta ScratchMin
        jmp SwordOrderDone
OrderKnightFirst:
        sta ScratchMin
        lda PlayerX
        sta ScratchMax
SwordOrderDone:
        lda K1Y,x
        sta ScratchY
        ldx #0
SwordObstacleLoop:
        lda ScratchY
        cmp $C2,x
        bcc SwordNextObstacle
        cmp $C3,x
        bcs SwordNextObstacle
        lda ScratchMin
        cmp $C1,x
        bcs SwordNextObstacle
        lda ScratchMax
        cmp $C0,x
        bcc SwordNextObstacle
        ldx ScratchIX
        lda #0
        rts
SwordNextObstacle:
        txa
        clc
        adc #4
        tax
        cpx #16
        bcc SwordObstacleLoop
        ldx ScratchIX
        lda #1
        rts

DamagePlayer:
        lda Invuln
        bne DamageDone
        lda #36
        sta Invuln
        lda #$C0
        jsr QueueSound
        lda Level
        cmp #1
        beq DamageLife
        dec Level
DamageDone:
        rts
DamageLife:
        lda Lives
        beq DamageDone
        dec Lives
        bne LifeRemains
        lda #$E0
        jsr QueueSound
LifeRemains:
        lda #$BC          ; respawn flag plus 60 frame protection
        sta Invuln
        lda #80
        sta PlayerX
        lda #88
        sta PlayerY
        rts

AuraMaxXLevel12:
        dc.b 129,129,131,131,131,133,133,133,133,133,133,133
        dc.b 133,133,133,133,133,133,133,133,133,133,133,133
        dc.b 133,133,131,131,131,129,129,129,133,133,137,137
        dc.b 137,137,137,141,141,141,141,141,141,141,141,141
        dc.b 141,141,141,141,141,141,141,141,141,141,141,141
        dc.b 141,141,141,141,141,141,141,141,137,137,137,137
        dc.b 137,133,133,129
        ORG $F400
; Exact neutral dual-knight copies. Only when Y, facing, neutral art and
; spacing match the hardware. Never enable duplicates with an active M1.
; Ranger scheduling remains intact; it is never replaced with a copy.
ExactNeutralPair:
        sta ScratchMax
        lda #$10
        sta NUSIZ1
        lda ScratchMax
        cmp #2
        bcs PairReturn
        lda ArrowDX
        bne PairReject
        lda K1Alive
        beq PairReject
        lda K2Alive
        beq PairReject
        lda K1Rest
        and #$FC
        cmp #$70
        beq PairReject
        lda K2Rest
        and #$FC
        cmp #$70
        beq PairReject
        ldx #0
        lda K2X
        sec
        sbc K1X
        bcs PairGap
        eor #$FF
        clc
        adc #1
        inx
PairGap:
        ldy #$11
        cmp #16
        beq PairAccept
        ldy #$12
        cmp #32
        beq PairAccept
        ldy #$14
        cmp #64
        bne PairReject
PairAccept:
        jsr PairSampleY
        bne PairReject
        jsr PairCompatiblePose
        bne PairReject
        sty NUSIZ1
        txa
PairReturn:
        rts
PairReject:
        lda ScratchMax
        rts

; Warning masks share locked facing, fixed tint and identical 16 source rows.
; Neutral masks face the player and are only paired when on the same side.
DuelNear: dc.b 0,12,19,28
DuelFar: dc.b 0,40,47,96
DuelHoldRange: dc.b 0,24,29,38

RangerDuel:
        lda Reserves
        bne DuelOpening
        ; The reserve countdown has ended. Count active solo decision
        ; ticks in the retired byte, saturating before it can wrap.
        lda ResWait
        bmi DuelPress
        inc ResWait
DuelOpening:
        ldx Level
        tya
        cmp DuelNear,x
        bcc DuelBackOff
        cmp DuelFar,x
        bcs DuelApproach
        lda RCool
        beq DuelAim
        ; During cooldown alternate a fast close-in phase and a brief
        ; stationary recovery. Neither phase restarts the shot timer.
        and #$20
        bne DuelStay
        tya
        cmp DuelHoldRange,x
        bcs DuelApproach
DuelStay:
        rts
DuelAim:
        jmp RangerAimWindow
DuelBackOff:
        jmp RangerRetreat
DuelApproach:
        jmp RangerApproach
DuelPress:
        jmp RangerPress
RangerPress:
        ldx Level
        tya
        cmp DuelPressNear,x
        bcc DuelBackOff
        cmp DuelFar,x
        bcs DuelApproach
        lda RCool
        bne DuelApproach
        jmp RangerAimWindow

DuelPressNear: dc.b 0,6,12,22
        ORG $F4B0
PairLeadRange:
        ; K1 must already be in the actual level-specific sword-warning envelope.
        ; K2 is only a flanker when >27 clocks away in X. K1 therefore leads.
        ldx #0
        jsr KnightInRange
        ldx #7
        lsr                    ; C=1 iff actual warning range
        rts
        ORG $F4B9
; HEALTH IV: direct entry saves 3 cycles; this JMP restores that cost.
; The original init return + caller JMP costs 9 cycles; keep that envelope.
LabInitFinish:
        jsr InstallWorldMap
        jsr ChooseP1
        jmp ApplyWorldHP
        ORG $F4C5
; Stage 1-2 forest, 3-4 mountain, 5-6 dream, 7-8 night.
; This gap follows the HEALTH cycle-compensated init routine.
ApplyWorldHP:
        ldx Stage
        dex
        txa
        lsr
        sta ScratchMin
        asl
        clc
        adc ScratchMin
        tax
        lda StageDir
        and #$60
        lsr
        lsr
        lsr
        lsr
        lsr
        clc
        adc #0
        tay
        txa
        clc
        adc TierOffset,y
        tax
        lda KnightHealth,x
        sta K1Alive
        sta K2Alive
        jmp AuxiliaryReturn
TierOffset:
        dc.b 0,1,2
KnightHealth:
        dc.b 2,3,4,3,4,5,3,4,5,4,5,6
        ORG $F500
; Forward blade and inflated player body overlap. The 8-clock P1
; strike mask extends only a few clocks beyond the centre of the knight.
SwordOverlapsBody:
        lda K1Facing,x
        bne SwordLeftDelta
        lda PlayerX
        sec
        sbc K1X,x
        jmp SwordForwardDelta
SwordLeftDelta:
        lda K1X,x
        sec
        sbc PlayerX
SwordForwardDelta:
        bcc SwordMiss
        ldy Level
        cmp SwordBodyX,y
        bcs SwordMiss
SwordCheckY:
        lda PlayerY
        sec
        sbc K1Y,x
        bcs SwordAbsY
        eor #$FF
        clc
        adc #1
SwordAbsY:
        cmp SwordBodyY,y
        bcs SwordMiss
SwordBodyHit:
        lda #1
        rts
SwordMiss:
        lda #0
        rts

SwordBodyX:
        dc.b 0,9,13,19
SwordBodyY:
        dc.b 0,7,10,13
SwordAdvance:
        cpx #7
        beq SwordLongStep
        lda Stage
        cmp #8
        bcc SwordAdvanceDone  ; the last arena adds the lead knight.s step
        lda #1
        bne SwordSetStep
SwordLongStep:
        lda #2
SwordSetStep:
        sta ScratchY
        lda K1X,x
        sta ScratchMin
        ldy K1Facing,x
        bne SwordAdvanceLeft
        clc
        adc ScratchY
        cmp #151
        bcs SwordAdvanceDone
        bcc SwordTryAdvance
SwordAdvanceLeft:
        sec
        sbc ScratchY
        cmp #10
        bcc SwordAdvanceDone
SwordTryAdvance:
        sta K1X,x
        jsr KnightBlocked
        beq SwordAdvanceDone
        lda ScratchMin
        sta K1X,x
SwordAdvanceDone:
        rts
SwordWarnX:
        dc.b 0,12,15,22
SwordWarnY:
        dc.b 0,9,13,18

        ORG $F577
IXGaitStep:
        inc K1Facing,x
        lda K1Facing,x
        and #7
        sta K1Facing,x
        rts
        ORG $F580
; Mode high nibble 1..4 = edge, bit1 = returning, RRelease clip offset.
; X axis uses pre-shifted neutral masks at hardware-safe X8/X152.
; Y top traverses signed Y; bottom uses a padded mask to prevent HUD wrap.
EdgeTraversal:
        lda RAlive
        lsr
        lsr
        lsr
        lsr
        tay
        dey
        lda RAlive
        and #2
        beq EdgeLeaving
        jmp EdgeReturning
EdgeLeaving:
        lda RRelease
        bne EdgeOutStep
        lda RY
        cmp #12
        bcc EdgeOutStep
        cmp #159
        bcs EdgeOutStep
        lda EdgeX,y
        cmp RX
        bne EdgeTarget
        lda EdgeY,y
        cmp RY
        bne EdgeTarget
        ; Do not empty the arena: two other remaining enemies required.
        lda StageKills
        clc
        adc #2
        cmp KillsNeed
        bcc EdgeOutStep
        lda #1
        sta RAlive
        rts
EdgeTarget:
        lda EdgeX,y
        sta ScratchIX
        lda EdgeY,y
        sta ScratchY
        ldx #1
        jmp RangerMoveTarget
EdgeOutStep:
        cpy #2
        bcc EdgeHorizontalOut
        beq EdgeTopOut
        lda RY
        cmp #168
        beq EdgeBottomOut
        inc RY
        rts
EdgeBottomOut:
        lda FrameCount
        and #1
        bne EdgeDone
        inc RRelease
        inc RRelease
        lda RRelease
        cmp #16
        bcc EdgeDone
        bcs EdgeDepart
EdgeTopOut:
        dec RY
        lda RY
        cmp #242
        bne EdgeDone
        beq EdgeDepart
EdgeHorizontalOut:
        ; 2-color-clock mask shifts, one per two frames.
        lda FrameCount
        and #1
        bne EdgeDone
        inc RRelease
        inc RRelease
        lda RRelease
        cmp #8
        bcc EdgeDone
EdgeDepart:
        sty RRelease
        lda #150
        sta RCool
        lda #2
        sta RAlive
EdgeDone:
        rts
EdgeEnter:
        ; RX/RY already selected and proven distant from player.
        tya
        clc
        adc #1
        asl
        asl
        asl
        asl
        ora #7
        sta RAlive
        lda #0
        sta RDraw
        sta RRelease
        cpy #2
        bcc EdgeEnterHorizontal
        beq EdgeEnterTop
        lda #168
        sta RY
        lda #14
        bne EdgeEnterClip
EdgeEnterTop:
        lda #244
        sta RY
        rts
EdgeEnterHorizontal:
        lda #6
EdgeEnterClip:
        sta RRelease
        rts
EdgeReturning:
        cpy #2
        bcc EdgeReturnHorizontal
        beq EdgeReturnTop
        lda RRelease
        beq EdgeReturnBottomY
        lda FrameCount
        and #1
        bne EdgeDone
        dec RRelease
        dec RRelease
        rts
EdgeReturnBottomY:
        dec RY
        lda RY
        cmp #158
        bne EdgeDone
        beq EdgeFinish
EdgeReturnTop:
        inc RY
        lda RY
        cmp #12
        bne EdgeDone
        beq EdgeFinish
EdgeReturnHorizontal:
        lda FrameCount
        and #1
        bne EdgeDone
        lda RRelease
        beq EdgeFinish
        dec RRelease
        dec RRelease
        bne EdgeDone
EdgeFinish:
        lda #3
        sta RAlive
        lda #0
        sta RRelease
        lda #30
        sta RCool
        rts

        ORG $F680
; Equal P1 row origins iff ceil(K1Y/2) == ceil(K2Y/2).
PairSampleY:
        lda K1Y
        lsr
        adc #0
        sta ScratchMin
        lda K2Y
        lsr
        adc #0
        cmp ScratchMin
        rts
        ORG $F690
KnightRestDispatch:
        lda K1Rest,x
        bpl ROMVIIOrdinaryRest
        jmp KnockBankEnter
ROMVIIOrdinaryRest:
        bne ROMVIIWaitRest
        jmp KnightReady
ROMVIIWaitRest:
        dec K1Rest,x
        rts

SelectVisibleActor:
        lda Level
        cmp #3
        bne ROMVIINormalSelect
        lda HaloFrames
        beq ROMVIINormalSelect
        ; L3 uses P1 on odd frames. The next visible actor frame is even.
        ; Advance the cursor only for a frame where it will show an actor.
        lda FrameCount
        and #1
        bne ROMVIILiveAuraFrame
        lda DrawSlot
        cmp #3
        bcc ROMVIIKeepSlot
        lda #0
ROMVIIKeepSlot:
        rts
ROMVIILiveAuraFrame:
        jmp ASRoundRobin
ROMVIINormalSelect:
        jmp AdaptiveSelect
        ORG $F6C3
; Entered immediately after LDA $FFF6 in bank2 at the same physical PC.
AuxiliaryEntryTrampoline:
        jmp ActorEntry
        ORG $F6C6
PairTargetNormal:
        lda PlayerY
        clc
        adc #5
        rts
PairTargetUpper:
        sbc #23                ; C=0 => minus 24
        rts
        ORG $F6D0
AuxiliaryReturn:
        lda $FFF8
; The RTS after this address MUST be fetched from F6 bank2 at $F6D3.
        ORG $F6D3
; Only bias K2's normal Y step when K1 is neutral, in the player's
; local shoulder band and a plausible hardware-copy X gap exists.
; All original collision fallbacks and X pursuit remain in force.
PairTargetY:
        ; Only an actual close leader enables a short trailing flank.
        ; Once within 27 X clocks use the original shoulder pursuit.
        beq PairTargetNormal
        jsr PairLeadRange
        bcc PairTargetNormal
        lda K2X
        sec
        sbc PlayerX
        adc #27
        cmp #56
        bcc PairTargetNormal
        ; Continue on the existing side of the lead knight, not a global Y threshold.
        lda K2Y
        cmp K1Y
        lda K1Y
        bcc PairTargetUpper
        adc #23                ; C=1 => plus 24
        rts
IXGaitIfMoved:
        lda K1X,x
        cmp ScratchMin
        bne IXGaitJump
        lda K1Y,x
        cmp ScratchMax
        beq IXGaitDone
IXGaitJump:
        jmp IXGaitStep
IXGaitDone:
        rts
        ORG $F700

RangerTick:
        lda RAlive
        beq RangerDoneEarly
        and #1
        bne RangerExists
        jmp RangerAway
RangerDoneEarly:
        rts
RangerExists:
        lda HaloFrames
        beq RangerTimers
        ; Non-combat during partial traversal and entry. Full visible approach is hittable.
        lda RAlive
        cmp #$10
        bcc RangerHaloCheck
        and #2
        bne RangerTimers
        lda RRelease
        bne RangerTimers
        lda RY
        cmp #12
        bcc RangerTimers
        cmp #159
        bcs RangerTimers
RangerHaloCheck:
        ; Ranger's body is centred between native P1 columns 3 and 4
        ; in its neutral, draw and release poses. Use their shared core.
        lda RX
        ldy RY
        jsr BodyWithinAura
        bcs RangerTimers
        lda #0
        sta RAlive
        jmp AwardRanger
        ; Keep existing Ranger timing probes and movement entry addresses.
        ORG $F738
PairCompatiblePose:
        lda K1Strike
        ora K2Strike
        bne PairPoseDone
        lda K1Warn
        beq PairNeitherWarn
        lda K2Warn
        beq PairPoseFail
        lda K1Facing
        cmp K2Facing
        rts
PairNeitherWarn:
        jmp PairNeutralFacing
PairPoseFail:
        lda #1
PairPoseDone:
        rts
        ds $F751-*,0
RangerTimers:
        jmp RangerTactics
RangerDone:
        rts
RangerMovementCheck:
        ; On a blocked diagonal try ONE alternate axis per tick, alternating
        ; on bit2. This bounds the collision cost and still slides along walls.
        ldx #14
        jsr RangerBlocked
        beq RangerMovementDone
        ; When the physical overscan budget is low, defer optional alternate axis.
RangerBudgetCheck:
        jmp RangerCheckTimer
        ds 4,0
RangerFallbackAllowed:
        lda FrameCount
        and #4
        bne RangerFallbackY
        lda RY
        sta ScratchY
        lda ScratchMax
        sta RY
        lda RX
        cmp ScratchMin
        bne RangerFallbackCheck
        ; X did not change; try Y only instead.
        lda ScratchY
        sta RY
        jmp RangerFallbackCheck
RangerFallbackY:
        lda RX
        sta ScratchY
        lda ScratchMin
        sta RX
        lda RY
        cmp ScratchMax
        bne RangerFallbackCheck
        lda ScratchY
        sta RX
RangerFallbackCheck:
        jsr RangerBlocked
        beq RangerMovementDone
RangerRestorePosition:
        lda ScratchMin
        sta RX
        lda ScratchMax
        sta RY
RangerMovementDone:
        rts

SpawnArrow:
        lda ArrowDX
        bne SpawnDone
        lda RX
        sta ArrowX
        lda RY
        sta ArrowY
        jsr InitializeAim
ArrowCooldownSet:
        lda #2
        sta $9D
        ldx Stage
        lda RangerCooldowns,x
        sta RCool
        lda #$80
        jsr QueueSound
SpawnDone:
        rts

ReserveTick:
        lda Reserves
        bne ReserveCapacity
        rts
ReserveCapacity:
        lda K1Alive
        beq ReserveCheckR
        lda K2Alive
        bne ReserveFull
        beq ReserveCheckAway
ReserveCheckR:
        lda K2Alive
        beq ReserveSlotOpen
ReserveCheckAway:
        lda RAlive           ; away Ranger still owns its seat
        beq ReserveSlotOpen
ReserveFull:
        lda #0
        sta ResWait
        rts
ReserveSlotOpen:
        lda ResWait
        bne ReserveCountdown
        lda #12
        sta ResWait
        rts
ReserveCountdown:
        dec ResWait
        bne ReserveDone
        lda RAlive
        bne ReserveKnight
        lda Reserves
        and #$F0
        beq ReserveKnight
        lda Reserves
        and #$0F
        beq ReserveRangerJump
        lda StageKills
        and #1
        bne ReserveRangerJump
        beq ReserveKnight
ReserveRangerJump:
        jmp ReserveRanger
ReserveKnight:
        lda Reserves
        and #$0F
        beq ReserveDone
        ldx #0
        lda K1Alive
        beq ReservePoint
        ldx #7
ReservePoint:
        stx ScratchMax       ; keep the chosen actor slot while X indexes the HP table
        jsr SpawnKnight
        lda #0
        sta K1Warn,x
        sta K1Strike,x
        lda KnightAttackBit,x
        eor #$FF
        and AttackState
        sta AttackState
        ldy Stage
        dey
        tya
        lsr
        sta ScratchMin
        asl
        clc
        adc ScratchMin
        tax
        lda StageDir
        and #$60
        lsr
        lsr
        lsr
        lsr
        lsr
        tay
        txa
        clc
        adc TierOffset,y
        tax
        lda KnightHealth,x
        tay
        ldx ScratchMax
        tya
        sta K1Alive,x
        lda Reserves
        sec
        sbc #1
        sta Reserves
        lda #0
        sta ResWait
        rts
ReserveOccupied:
        ; Clear a countdown if the free slot was somehow filled.
        lda #0
        sta ResWait
ReserveDone:
        rts
ChooseP1:
        lda RAlive
        and #1
        ora K1Alive
        ora K2Alive
        bne ChooseLiveP1
        ; No phantom knight during stage-clear pause.
        lda #200          ; x=1..186 minus 200 never selects 0..15
        sta EnemyBottom
        lda #$10
        sta NUSIZ1
        rts
ChooseLiveP1:
        jsr SelectVisibleActor
        jsr ExactNeutralPair
        sta DrawSlot
        cmp #1
        beq ChooseK2
        cmp #2
        beq ChooseRanger
ChooseK1:
        lda K1X
        sta KnightX
        lda K1Alive
        lda K1Warn
        sta SwordWarn
        lda K1Strike
        sta SwordStrike
        lda K1Facing
        sta KnightDir
        lda K1Strike
        beq K1WarnTint
        lda #$46       ; warm bright strike cue while dangerous
        bne K1ColorDone
K1WarnTint:
        lda K1Warn
        beq K1NeutralTint
        lda #$2E       ; stable golden 24f sword telegraph
        bne K1ColorDone
K1NeutralTint:
        lda #$0A       ; original light-blue armour
K1ColorDone:
        sta COLUP1
        lda #170          ; preload P1 for next physical row via VDELP1
        sec
        sbc K1Y
        and #$FE  ; repeat the original B2 visor sampling parity
        sta EnemyBottom
        rts
ChooseK2:
        lda K2X
        sta KnightX
        lda K2Alive
        lda K2Warn
        sta SwordWarn
        lda K2Strike
        sta SwordStrike
        lda K2Facing
        sta KnightDir
        lda K2Strike
        beq K2WarnTint
        lda #$46       ; warm bright strike cue while dangerous
        bne K2ColorDone
K2WarnTint:
        lda K2Warn
        beq K2NeutralTint
        lda #$2E       ; stable golden 24f sword telegraph
        bne K2ColorDone
K2NeutralTint:
        lda #$0A       ; original light-blue armour
K2ColorDone:
        sta COLUP1
        lda #170          ; preload P1 for next physical row via VDELP1
        sec
        sbc K2Y
        and #$FE  ; repeat the original B2 visor sampling parity
        sta EnemyBottom
        rts
ChooseRanger:
        lda RX
        sta KnightX
        lda RAlive
        cmp #$10
        bcc RangerNormalPose
        lda #0
        sta SwordWarn
        sta SwordStrike
        beq RangerPoseReady
RangerNormalPose:
        lda RDraw
        sta SwordWarn
        lda RRelease
        sta SwordStrike
RangerPoseReady:
        lda RAlive
        and #8
        sta KnightDir
        ldx Stage
        lda RangerColors,x
        sta COLUP1
        lda #170          ; preload P1 for next physical row via VDELP1
        sec
        sbc RY
        sta EnemyBottom
        rts

AwardKnight:
        ldx #100
        lda #$40
        jsr QueueSound
        jmp AwardAny
AwardRanger:
        lda #0
        sta ArrowDX
        sta ArrowDY
        sta RDraw
        sta RRelease
        sta ResWait
        jmp AwardRangerNoReserve
ReserveRanger:
        lda Reserves
        sec
        sbc #$10
        sta Reserves
        lda #2
        sta RAlive
        lda #1
        sta RCool
        lda #4
        sta RRelease
        lda #0
        sta RDraw
        rts
AwardRangerNoReserve:
        ldx #250
        lda #$50
        jsr QueueSound
AwardAny:
        stx ScratchIX
        ; Two packed BCD bytes plus the high digit; +100 or +250.
        cpx #100
        bne ScoreAdd250
        sed
        clc
        lda ScoreHi
        adc #$01
        sta ScoreHi
        jmp ScoreCarry
ScoreAdd250:
        sed
        clc
        lda ScoreLo
        adc #$50
        sta ScoreLo
        lda ScoreHi
        adc #$02
        sta ScoreHi
ScoreCarry:
        cld
        bcc ScoreIncreaseDone
        lda ScoreTop
        cmp #45
        bcs ScoreSaturated
        adc #5             ; CMP cleared carry for a nonterminal glyph
        sta ScoreTop
        bcc ScoreIncreaseDone
ScoreSaturated:
        lda #$99          ; terminal five-digit display is 99999
        sta ScoreHi
        sta ScoreLo
ScoreIncreaseDone:
        lda ScratchIX
        clc
        adc BonusLo
        sta BonusLo
        lda BonusHi
        adc #0
        sta BonusHi
        lda BonusHi
        cmp #$4E             ; 20,000-point threshold ($4E20)
        bcc NoExtraLife
        bne ExtraLife
        lda BonusLo
        cmp #$20
        bcc NoExtraLife
ExtraLife:
        sec
        lda BonusLo
        sbc #$20
        sta BonusLo
        lda BonusHi
        sbc #$4E
        sta BonusHi
        lda Lives
        cmp #9
        bcs NoExtraLife
        inc Lives
        lda #$D0
        jsr QueueSound
NoExtraLife:
        inc StageKills
        lda StageKills
        cmp KillsNeed
        bcc AwardDone
        lda #90
        sta StagePause
        lda #$60
        jsr QueueSound
AwardDone:
        rts

; Highest-priority event mailbox, preserve X/Y for actor logic.
QueueSound:
        ; Halo/orb/arrow on channel0, warning/sword/damage on channel1.
        cmp #$A0
        bcs QueuePriorityVoice1
        cmp SoundFrames
        bcc SoundReqLower
        sta SoundFrames
SoundReqLower:
        rts
QueuePriorityVoice1:
        cmp $85
        bcc SoundReqLower
        sta $85
        rts

; Eight physically different map layouts: 4 vertical shifts x mirror/repeat
; of the established collision/visual source. No claim of final world art.
; World PF pointer is set once per stage and *read without extra hotspots*
; in the F6 bank3 visible raster kernel. Source FA00, guard F9C1..F9FF=0.
InstallWorldMap:
        ldy Stage
        lda WorldPFLo,y
        sta WorldPFPtr
        lda WorldPFHi,y
        sta WorldPFPtr+1
        dey
        tya
        asl
        asl
        asl
        asl
        tax
        ldy #0
CopyStageSolids:
        lda WorldRects,x
        sta $C0,y
        inx
        iny
        cpy #16
        bcc CopyStageSolids
        lda #0
        sta WorldShift
        rts
WorldPFLo:
        dc.b $00,$00,$60,$C0,$20,$80,$E0,$40,$A0
WorldPFHi:
        dc.b $FA,$FA,$FA,$FA,$FB,$FB,$FB,$FC,$FC
WorldRects:
        dc.b $10,$30,$06,$30,$70,$90,$06,$30,$10,$30,$78,$A4,$70,$90,$78,$A4 ; Revision 3 stage 1, internal Y = arena Y - 9
        dc.b $14,$2C,$08,$34,$68,$80,$08,$34,$14,$2C,$76,$A0,$68,$80,$76,$A0 ; Stage 2 collision edge aligned to the visible inner tree trunks
        dc.b $10,$30,$0A,$2C,$70,$90,$0A,$2C,$10,$30,$7E,$9E,$70,$90,$7E,$9E ; Revision 3 stage 3, internal Y = arena Y - 9
        dc.b $14,$30,$0E,$2E,$64,$80,$0E,$2E,$14,$30,$7A,$9C,$64,$80,$7A,$9C ; HEALTH-3 swapped stage 4 motif rectangles
        dc.b $10,$2C,$06,$30,$74,$90,$06,$30,$10,$30,$7A,$A2,$70,$90,$7A,$A2 ; Revision 3 stage 5, internal Y = arena Y - 9
        dc.b $14,$30,$0A,$32,$64,$80,$0A,$32,$14,$30,$76,$A0,$64,$80,$76,$A0 ; HEALTH-3 swapped stage 6 motif rectangles
        dc.b $10,$30,$08,$30,$70,$90,$08,$30,$10,$30,$7A,$A0,$70,$90,$7A,$A0 ; Revision 3 stage 7, internal Y = arena Y - 9
        dc.b $14,$30,$0A,$30,$64,$80,$0A,$30,$14,$30,$78,$A0,$64,$80,$78,$A0 ; HEALTH-3 swapped stage 8 motif rectangles

        ; INTIM acknowledges timeout. Preserve it for BudgetedSound and
        ; OverScanWait, even when the timer wraps between BIT and LDA.
RangerCheckTimer:
        bit $0285
        bmi RangerTimerTooLate
        lda $0284
        cmp #7
        bcc RangerTimerTooLate
        cmp #35
        bcc RangerFallbackReserve
        lda #0
        sta $0294
RangerTimerTooLate:
        jmp RangerRestorePosition
RangerFallbackReserve:
        ; Keep enough overscan for P1 arbitration after a second collision test.
        cmp #12
        bcc RangerTimerTooLate
        jmp RangerFallbackAllowed

RangerOnlyEnemy:
        lda StageKills
        clc
        adc #1
        cmp KillsNeed
        rts

        ; compacted two-seat scheduler follows reserve queue
; Display only. Single urgent threat gets two frames in each three.
; Equal threats use the same cyclic live-actor cursor as peaceful frames.
; Damage still checks the previously displayed active strike.
AdaptiveSelect:
        ; With two admitted actors, round robin is a bounded fair fallback.
        jmp ASRoundRobin
ASRoundRobin:
        ldy #3
ASRRLoop:
        lda NextSlot
        clc
        adc #1
        cmp #3
        bcc ASRRValue
        lda #0
ASRRValue:
        sta NextSlot
        cmp #1
        beq ASRRK2
        cmp #2
        beq ASRRRanger
        lda K1Alive
        bne ASRRK1Good
        beq ASRRNext
ASRRK1Good:
        lda #0
        rts
ASRRK2:
        lda K2Alive
        beq ASRRNext
        lda #1
        rts
ASRRRanger:
        lda RAlive
        and #1
        beq ASRRNext
        lda #2
        rts
ASRRNext:
        dey
        bne ASRRLoop
        lda #0
        rts

 ; A,Y = body centre on X and gameplay Y; X preserved.
; Signed rows, 3x11 core from actual Stella masks. No wider aura graphic.
; E9 is scratch; ADC after CMP uses carry=0 (in range).
; Signed coordinate difference cannot alias another accepted value: legal
; actor/player separation is under 160 clocks, accepted |dx| <=31.
BodyWithinAura:
        sta ScratchMin
        tya
        sec
        sbc PlayerY
        ldy Level
        clc
        adc AuraBodyYBias,y
        cmp AuraBodyYCount,y
        bcs AuraBodyMiss
        adc AuraBodyOffset,y
        tay
        lda ScratchMin
        sec
        sbc PlayerX
        eor #$80
        cmp AuraMinX,y
        bcc AuraBodyMiss
        cpy #76
        bcs AuraBodyL3
        cmp AuraMaxXLevel12,y
        rts
AuraBodyL3:
        cmp AuraMaxXLevel3-76,y
        rts
AuraBodyMiss:
        sec
        rts
AuraBodyYBias: dc.b 0,15,22,30
AuraBodyYCount: dc.b 0,31,45,63
AuraBodyOffset: dc.b 0,0,31,76
AuraMinX:
        dc.b 121,121,119,119,119,117,117,117,117,117,117,117
        dc.b 117,117,117,117,117,117,117,117,117,117,117,117
        dc.b 117,117,119,119,119,121,121,123,119,119,115,115
        dc.b 115,115,115,111,111,111,111,111,111,111,111,111
        dc.b 111,111,111,111,111,111,111,111,111,111,111,111
        dc.b 111,111,111,111,111,111,111,111,115,115,115,115
        dc.b 115,119,119,123,117,117,113,113,109,109,105,105
        dc.b 105,105,101,101,101,101,101,101,97,97,97,97
        dc.b 97,97,97,97,97,97,97,97,97,97,97,97
        dc.b 97,97,97,97,97,97,97,97,97,97,97,97
        dc.b 97,97,101,101,101,101,101,101,105,105,105,105
        dc.b 109,109,113,113,117,117,125

IXEntryGate:
        lda K1Rest,x
        and #$FC
        cmp #$70
        beq IXEntryTick
        jmp IXKnightCombat
IXEntryTick:
        lda K1Rest,x
        and #3
        beq IXEnterLeft
        cmp #1
        beq IXEnterRight
        cmp #2
        beq IXEnterTop
        dec K1Y,x
        lda K1Y,x
        cmp #155
        bne IXEntryDone
        beq IXEntryFull
IXEnterTop:
        inc K1Y,x
        lda K1Y,x
        cmp #33
        bne IXEntryDone
        beq IXEntryFull
IXEnterLeft:
        inc K1X,x
        lda K1X,x
        cmp #23
        bne IXEntryDone
        beq IXEntryFull
IXEnterRight:
        dec K1X,x
        lda K1X,x
        cmp #143
        bne IXEntryDone
IXEntryFull:
        lda #0
        sta K1Rest,x
IXEntryDone:
        jmp IXGaitStep
IXAxisCadence: dc.b 1,0,1,1,0,1,0,1
        ORG $FC00
RepositionSurvivors:
        lda #0
        sta K1Warn
        sta K1Strike
        sta K2Warn
        sta K2Strike
        lda RAlive
        cmp #$10
        bcs RespawnActorsDone
        and #1
        beq RespawnActorsDone
        lda #0
        sta RDraw
        sta RRelease
        lda #90
        sta RCool
RespawnActorsDone:
        rts

PairNeutralFacing:
        lda K2Warn
        bne PairNeutralDifferent
        lda K1Facing
        ora K2Facing
        bmi PairNeutralDifferent
        lda K1Facing
        eor K2Facing
        and #4
        bne PairNeutralDifferent
        lda K1X
        cmp PlayerX
        ror
        sta ScratchMin
        lda K2X
        cmp PlayerX
        ror
        eor ScratchMin
        and #$80
PairNeutralDifferent:
        rts

InitializeAim:
        ; Bresenham ratio measured at release, never read the target again.
        ldy #1
        lda PlayerX
        sec
        sbc RX
        bcs ArrowAimX
        eor #$FF
        adc #1
        ldy #$FF
ArrowAimX:
        sty ArrowDX
        sta ArrowMajor
        ldy #1
        lda PlayerY
        sec
        sbc RY
        bcs ArrowAimY
        eor #$FF
        adc #1
        ldy #$FF
ArrowAimY:
        sty ArrowDY
        ; A = |dy|, ArrowMajor currently |dx|. Normalize only long rays
        ; to make the major magnitude fit a byte with a free axis bit.
        ldy #0
        cmp ArrowMajor
        bcc AimXMajor
        ldx ArrowMajor
        stx ArrowMinor
        ldy #$80
        bne NormalizeAim
AimXMajor:
        sta ArrowMinor
        lda ArrowMajor
NormalizeAim:
        cmp #0
        bne NonZeroAim
        lda #1
NonZeroAim:
        bpl SaveAim
        lsr
        lsr ArrowMinor
SaveAim:
        sta ArrowMajor
        lsr
        sta ArrowError
        tya
        ora ArrowMajor
        sta ArrowMajor
        rts

RangerHasClearLane:
        ; Reject any solid intersecting the bounding rectangle of the shot.
        ; This is conservative on diagonals, where the ray can miss a box
        ; that the rectangle meets. The Ranger then keeps moving.
        ldx #0
CheckLaneRectangle:
        lda RX
        cmp $C0,x
        bcs CheckLaneRight
        lda PlayerX
        cmp $C0,x
        bcc NextLaneRectangle
CheckLaneRight:
        lda RX
        cmp $C1,x
        bcc CheckLaneTop
        lda PlayerX
        cmp $C1,x
        bcs NextLaneRectangle
CheckLaneTop:
        lda RY
        cmp $C2,x
        bcs CheckLaneBottom
        lda PlayerY
        cmp $C2,x
        bcc NextLaneRectangle
CheckLaneBottom:
        lda RY
        cmp $C3,x
        bcc LaneBlocked
        lda PlayerY
        cmp $C3,x
        bcc LaneBlocked
NextLaneRectangle:
        inx
        inx
        inx
        inx
        cpx #16
        bcc CheckLaneRectangle
        lda #1
        rts
LaneBlocked:
        lda #0
        rts

; RAlive bit0 present, bit1 escape used; $10/$20/$30/$40 = committed exit (present).
; $02 = away; RCool=150 half-rate ticks; RRelease=exit index while away.
; Scratch E8/E9/EA/EB transient, no new persistent RAM.
RangerTactics:
        lda RAlive
        cmp #$10
        bcc RangerNormal
        jmp RangerExitMove
RangerNormal:
        lda RDraw
        beq RangerReleaseTick
        dec RDraw
        bne RangerDoneNear
        jsr RangerDistance
        tay
        jsr RangerOnlyEnemy
        bcc RangerStandardShot
        ldx Level
        lda ResWait
        bmi RangerLateShot
        tya
        cmp DuelNear,x
        bcc RangerAbort
        bcs RangerMaxShot
RangerLateShot:
        tya
        cmp DuelPressNear,x
        bcc RangerAbort
        bcs RangerMaxShot
RangerStandardShot:
        tya
        cmp #26
        bcc RangerAbort
RangerMaxShot:
        cmp #96
        bcs RangerAbort
        lda ArrowDX
        bne RangerAbort
        jsr RangerLaneRefined
        beq RangerAbort
        jsr SpawnArrow
        lda #8
        sta RRelease
RangerDoneNear:
        rts
RangerAbort:
        lda #36
        sta RCool
        rts
RangerReleaseTick:
        lda RRelease
        beq RangerCoolTick
        dec RRelease
        rts
RangerCoolTick:
        lda RCool
        beq RangerRate
        dec RCool
RangerRate:
RangerRateTick:
        jsr RangerDistance
        tay
        lda RAlive
        and #4
        beq RangerBand
        lda RX
        cmp #64
        bcc RangerInwardJump
        cmp #97
        bcs RangerInwardJump
        lda RY
        cmp #78
        bcc RangerInwardJump
        cmp #99
        bcc RangerInwardClear
RangerInwardJump:
        jmp RangerInward
RangerInwardClear:
        lda RAlive
        and #$FB
        sta RAlive
RangerBand:
        jsr RangerOnlyEnemy
        bcc RangerStandardBand
        jmp RangerDuel

RangerStandardBand:
        tya
        cmp #28
        bcc RangerThreat
        ldx Stage
        lda RCool
        cmp RetreatThreshold,x
        bcs RangerRetreat
        tya
        cmp #96
        bcs RangerApproach
        lda RCool
        bne RangerDoneNear
        tya
        cmp #40
        bcc RangerRetreat
RangerAimWindow:
        lda ArrowDX
        bne RangerDoneNear
        jsr RangerLaneRefined
        bne RangerStartAim
        jmp RangerReposition
RangerStartAim:
        lda #30
        sta RDraw
        lda #$70
        jmp QueueSound
RangerThreat:
        lda RAlive
        and #3
        cmp #1
        bne RangerRetreat
        lda StageKills
        clc
        adc #2
        cmp KillsNeed
        bcs RangerRetreat  ; do not begin a five-second empty-arena escape
        lda RX
        cmp #38
        bcc RangerPickLeft
        cmp #122
        bcs RangerPickRight
        lda RY
        cmp #58
        bcc RangerPickTop
        cmp #118
        bcs RangerPickBottom
        bcc RangerRetreat
RangerPickLeft:
        lda #$11
        bne RangerCommitExit
RangerPickRight:
        lda #$21
        bne RangerCommitExit
RangerPickTop:
        lda #$31
        bne RangerCommitExit
RangerPickBottom:
        lda #$41
RangerCommitExit:
        sta RAlive
        rts
RangerApproach:
        ldx #0
        lda PlayerX
        sta ScratchIX
        lda PlayerY
        sta ScratchY
        jmp RangerMoveTarget
RangerRetreat:
        ; If escape is unavailable or declined, avoid indefinite wall pressure.
        lda RX
        cmp #13
        bcc RangerReposition
        cmp #148
        bcs RangerReposition
        lda RY
        cmp #17
        bcc RangerReposition
        cmp #154
        bcs RangerReposition
        ; Reflect the target toward a distant lane, avoiding permanent wall pressure.
        lda RX
        cmp PlayerX
        bcc RetreatLeft
        lda #152
        bne RetreatX
RetreatLeft:
        lda #8
RetreatX:
        sta ScratchIX
        lda RY
        cmp PlayerY
        bcc RetreatUp
        lda #158
        bne RetreatY
RetreatUp:
        lda #12
RetreatY:
        sta ScratchY
        ; Used escape: at a closed corner, commit to an inward slide until
        ; the distance is >=32. Not a teleport or a second escape.
        cmp RY
        bne RetreatMove
        lda ScratchIX
        cmp RX
        bne RetreatMove
RangerReposition:
        lda RAlive
        ora #4
        sta RAlive
RangerInward:
        lda #88
        sta ScratchY
        lda #80
        sta ScratchIX
        ldx #0
        jmp RangerMoveTarget
RetreatMove:
        ldx #1
        jmp RangerMoveTarget
RangerExitMove:
        jmp EdgeTraversal
RangerAway:
        lda FrameCount
        and #1
        bne AwayDone
        dec RCool
        bne AwayDone
        ; Select a different edge with frame/player/stage variation, try all three.
        lda FrameCount
        lsr
        lsr
        eor FrameCount
        eor ScoreLo
        eor ScoreHi
        eor PlayerX
        eor PlayerY
        eor Stage
        and #3
        tay
        ldx #4
ReturnTry:
        cpy RRelease
        beq ReturnNext
        lda EdgeX,y
        sta RX
        lda EdgeY,y
        sta RY
        ; Preserve the return distance. Partial edge entry keeps its own hit gate.
        lda PlayerX
        sec
        sbc RX
        bcs ReturnAbsX
        eor #$FF
        adc #1
ReturnAbsX:
        cmp #36
        bcs RangerReturn
        lda PlayerY
        sec
        sbc RY
        bcs ReturnAbsY
        eor #$FF
        adc #1
ReturnAbsY:
        cmp #36
        bcs RangerReturn
ReturnNext:
        iny
        tya
        and #3
        tay
        dex
        bne ReturnTry
        ; Geometrically unreachable: at least two edge points are >36 away.
        lda #1
        sta RCool
AwayDone:
        rts
RangerReturn:
        jmp EdgeEnter
EdgeX: dc.b 3,155,80,80
EdgeY: dc.b 88,88,12,158
RetreatThreshold: dc.b 0,128,128,102,102,78,78,54,54
RangerDistance:
        lda RX
        sec
        sbc PlayerX
        bcs DistX
        eor #$FF
        adc #1
DistX:
        sta ScratchMin
        lda RY
        sec
        sbc PlayerY
        bcs DistY
        eor #$FF
        adc #1
DistY:
        cmp ScratchMin
        bcc DistXMax
        sta ScratchMax
        lda ScratchMin
        lsr
        clc
        adc ScratchMax
        rts
DistXMax:
        lsr
        clc
        adc ScratchMin
        rts
RangerMoveTarget:
        ; Approach: 7/8 straight, 6/8 diagonal. Retreat: 8/8 straight, 7/8 diagonal.
        lda FrameCount
        and #7
        bne RangerCheckDiagonal
        cpx #0
        beq ExitDone
RangerCheckDiagonal:
        lda RX
        cmp ScratchIX
        beq RangerRateOK
        lda RY
        cmp ScratchY
        beq RangerRateOK
        lda FrameCount
        and #7
        beq ExitDone
        cmp #4
        bne RangerRateOK
        cpx #0
        bne RangerRateOK
ExitDone:
        rts
RangerRateOK:
        lda RX
        sta ScratchMin
        lda RY
        sta ScratchMax
        lda RX
        cmp ScratchIX
        beq RangerMoveY
        bcc RangerMoveRight
        cmp #4
        bcc RangerMoveY
        dec RX
        lda RAlive
        ora #8
        sta RAlive
        jmp RangerMoveY
RangerMoveRight:
        cmp #155
        bcs RangerMoveY
        inc RX
        lda RAlive
        and #$F7
        sta RAlive
RangerMoveY:
        lda RY
        cmp ScratchY
        beq RangerMoved
        bcc RangerMoveDown
        cmp #13
        bcc RangerMoved
        dec RY
        jmp RangerMoved
RangerMoveDown:
        cmp #158
        bcs RangerMoved
        inc RY
RangerMoved:
        jmp RangerMovementCheck

RangerBlocked:
        ; All eight immutable maps have open side strips and central corridor.
        lda RX
        cmp #12
        bcc RangerFree
        cmp #148
        bcs RangerFree
        cmp #52
        bcc RangerCheckY
        cmp #96
        bcc RangerFree
RangerCheckY:
        lda RY
        clc
        adc #8
        cmp $C2
        bcc RangerFree
        lda RY
        sec
        sbc #8
        cmp $CB
        bcs RangerFree
        jmp KnightBlocked
RangerFree:
        lda #0
        rts

; Four edge approaches plus corner fallbacks, tested with KnightBlocked.
SpawnKnight:
        stx ScratchMax
        lda FrameCount
        lsr
        lsr
        eor FrameCount
        eor JoyState
        eor ScratchMax
        eor PlayerX
        eor PlayerY
        eor ScoreLo
        eor ScoreHi
        eor Stage
        and #15
        tay
        and #2
        bne IXSpawnY
        lda PlayerX
        bne IXSpawnAxis
IXSpawnY:
        lda PlayerY
IXSpawnAxis:
        cmp #40
        bcs IXSpawnFar
        tya
        and #1
        bne IXSpawnSelected
        beq IXSpawnFlip
IXSpawnFar:
        cmp #126
        bcc IXSpawnSelected
        tya
        and #1
        beq IXSpawnSelected
IXSpawnFlip:
        tya
        eor #1
        tay
IXSpawnSelected:
        lda IXEntryX,y
        sta K1X,x
        lda IXEntryY,y
        sta K1Y,x
        tya
        and #3
        ora #$70
        sta K1Rest,x
        lda #0
        sta K1Facing,x
        rts
; Side=0 left,1 right,2 top,3 bottom. All lanes are in the common
; central passage of the eight exact PR90 collision layouts.
IXEntryX: dc.b 0,159,64,64,0,159,72,72,0,159,80,80,0,159,88,88
IXEntryY: dc.b 64,64,244,178,76,76,244,178,88,88,244,178,104,104,244,178
RangerColors: dc.b $00,$C6,$C8,$86,$88,$66,$68,$82,$84
RangerCooldowns: dc.b 0,72,72,60,60,48,48,36,36
KnightRestByLevel: dc.b 0,12,9,6
KnightAttackBit: dc.b 1,0,0,0,0,0,0,2
        ORG $FFE0
; Tail gateway: current KnightTick return address remains on stack.
KnockBankEnter:
        lda $FFF8
        rts                  ; fetched after bank2 returns via $FFE0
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
