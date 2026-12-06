# THE SKRAUN – HEALTH IX: RIOT timer repair

2026-12-06. **DEVELOPER_OBSERVED – repaired T-based candidate for MAIN review.**

ROM: `THE_SKRAUN_HEALTH_IX_NTSC_F6.bin`, 16384 bytes, F6, no cartridge RAM.
SHA-256: `1ffa2db37d6c579ba9f88244cf9b5dd5fd39651996858e6f3101c28fdb584712`.
Source implementation commit: `219be6104b7289e9f951c6bdb6c96b2da9f43e51`.
Branch: `experiment/health-ix-riot-timer-repair-20261206`.
Frozen parent PR112 XIX-T: `c5fd839ef34e9428d2e03ce9b723b70ae5a651a7`, SHA `82b2c7ae64c8eff2181fdfb4e852396c6e82660d365584621e0566766b1e552a`.
PR112 and older reserves remain untouched. No merge or release.

## Result

The preserved G/MildMix/S 263-line witness was reproduced using the exact supplied state and observer. T's known control remains262. Applying the same repair to S changes its witness from263 to262. More importantly, synthetic single-byte variants of the preserved state expose the same race on **T itself**: 49 of814 yield263 before repair, zero after repair. These are explicit synthetic fixtures, not a claim that every modified state is naturally reachable.

Three controller-only archived T routes,32400 host frames total, preserve every pixel hash, input, event, audio queue and voice state. All32397 complete frames are262; each route's initial partial30 is separate. Stage8/L3 is reached in the strategic route. A five-minute authentic emulator video and its PCM are supplied. This is developer testing, not independent Verification or original hardware certification.

## Cause and repair

The BIT TIMINT / LDA INTIM pair is not atomic. Underflow between reads produces a wrapped INTIM and acknowledges the timeout. The old TIM1T0 fallback starts a new timing epoch. OverScanWait then compares a value from that new epoch with a threshold defined for the original TIM64T epoch, sometimes adding one extra physical76-cycle WSYNC. T's gameplay phase avoided the archived S witness; it did not repair the mechanism.

The candidate preserves that original epoch across **both** sound and Ranger fallback. Phase-local scratch `$8A`, formerly the high byte of the visible M1 row pointer, stores the modular correction. With INTIM value I read at R and TIM1T0 written at W, the correction is `I-(W-R)` modulo256, added to any previous correction. After TIM1T0 expires, adding this correction reconstructs the original post-underflow counter. Native bus measurements give W-R=30 sound and29 Ranger, including actual register accesses. The existing sound queue/defer decisions remain in place.

Normal overscan clears `$8A` with A=0 in place of two NOPs. That starts TIM64T34 one cycle earlier. The shared wait adds CLC/ADC (five clocks); translating the physical original B9 cutoff therefore gives BD. This threshold change follows the epoch calculation; it is not a standalone timing shift. The result path uses TIM64T33 and initializes correctionFA to compensate its five-cycle later start. Existing result/death/FIRE/RESET tests exercise this path.

VBLANK BlankWait and ResultWait now sample INTIM directly and stop at zero or immediate negative underflow, avoiding a lost TIMINT acknowledgement in the prior two-read loop. They retain their ten-byte footprint and Done addresses. RestoreOrbIfVisible explicitly rejects negative wrapped INTIM before its budget comparison. PlanP1's existing13/44 bounds already reject wrapped values; it receives no gameplay change. All remaining timer access sites are recorded in the source inventory.

## Tests

| Test | Result |
|---|---|
| Exact frozen T native DASM double build | matches original82b2… |
| Candidate local and CI double build | matches1ffa…; 4x4096 |
| Original witness G/MildMix/S/T |263/263/263/262 reproduced |
| S causal control with repair |262 |
|159 narrow RAM fixtures | T157x262+2x263; repair159x262 |
|814 wider RAM fixtures | T765x262+49x263; repair814x262 |
| Calibrated synthetic timer/control-flow grid |2432 cases per ROM; all64 offsets, all76 actual INTIM read beam residues;342 rearm corrections correct; original T has no correction |
| T strategic archived tape |18000 frames;17999 complete262; Stage8/L3 |
| T aggressive-delay archived tape |7200;7199 complete262; Stage6/L3 |
| T novice archived tape |7200;7199 complete262; Stage3/L2 |
| Pose/contact/halo actual-mask fixtures |4968; raster errors0; hits2190; no missed occupied core or hit outside full aura |
| Reaction |144 scenes,3456frames; raster errors0 |
| Lifecycle |808 scenes,19008frames; raster errors0; all88 fatal cases hold position and last16 death frames |
| Separate last-life oracle |16/16 result atf17 and restart atf23; raster errors0 |
| M1 standard isolation |1536/1536 visible, no stray components or state/raster mismatch |
| M1 HMM1/B/edge isolation |3597 scenes,3341 visible; no stray component/pixel/state/raster error |
| Natural P1 isolation |102 selected frames on actual strategic route, both primary actors; strike pixels18/62/56 at1306/7084/13306; visible warning samples7/7/9 |
| Four F6 cold starts + RESET/FIRE | each439 complete262+initial30; stack floor1F6 |
| Stock Stella6.7.1 |633 complete262;632 paired VSYNC falls; session scanEnd262 |
| Gopher2600v0.55.0 |1800-frame F6 NTSC capture and repeat;1success0fail |
| Fresh common toolchain/X11 |actual SMOKE_PASS in CI |

The timing grid deliberately writes a diagnostic timer, advances the CPU and optionally redirects to Ranger's guard, returning before its unrelated gameplay RTS. It qualifies correction arithmetic and race phases, **not gameplay frame length**: its deliberately displaced epoch yields263–279 lines and is excluded from262 statistics. Its synthetic hook is dormant in normal tests;900-frame T A/A against the original observer matches full RAM/pixel/input profiles and PCM exactly. The filtered passive observer was separately A/A qualified900frames. Timer load beam residues number19; the actual guarded reads and corrections cover all76. No claim of all4096 naturally legal timer/beam pairs is made.

## Behaviour and audio

Strategic18000: all frames pixel-identical and all events equal. Both queues `$BF/$85` and voices `$EE/$EF` match at every frame boundary. Only `$8A` (dead pointer/new phase scratch) differs in17999frames, and stale stack return byte `$FE` in37frames. Heavy routes likewise differ only8A and staleFE (36/45frames). The FE difference is a shifted return address retained after RTS, not live stack corruption.

Actual AUDC/AUDF/AUDV values, order and host frames match: strategic49580writes, aggressive19956, novice19766. Nonzero cycle offsets are uniformly-1:49500,19878,19670writes respectively; remaining80/78/96writes are unchanged. No writes or game events are dropped. Thus PCM is intentionally **not byte-identical**:721342 of18862952 strategic interleaved16-bit samples differ;698148/7544552 aggressive and1048486/7544552 novice. These counts reflect waveform phase, not changed queue priorities. Raw PCM before/after is supplied. No music, sound redesign or12-cycle HEALTH VIII optimization was used.

Inherited fixture findings remain visible:448 contact hits outside the narrow core but inside the full aura; injury-tag8 appears136/144; the legacy lifecycle result-PC oracle reports0 because its fixed PC is stale. The separate current-symbol last-life test passes16/16. These are not silently relabelled new passes or changed gameplay.

## RAM, stack, banks and beam

No additional RAM byte or stack push is allocated. Source liveness shows `$8A` is only ArrowRowPtr+1 during visible M1 construction/reads. After visible cleanup the pointer is dead; normal overscan initializes correction before any timer fallback, result initializesFA, and next frame rebuilds the pointer before visible M1 reads. Bank0/1/2 had no conflicting8A gameplay owner. Measured actual push floor1F6 means ten stack bytes touched, unchanged in all three natural routes and four cold starts. Reset/bank gateways remain F6; all four boot-bank tests pass.

39 extra encoded bytes occupy existing space (bank0 handler16, bank2 handler14, bank1 result initialization4, bank3 normalized wait3 plus orb guard2). This is a timing repair, not a ROM recovery claim. The exact ROM byte diff is825 positions:bank0=21,bank1=230,bank2=19,bank3=555. Relocated downstream instructions account for most differing positions; source diffs, full listings, symbols and BANK_USAGE accompany the ROM. Nonzero-byte counts are not reported as usable free space.

The pil guard is asserted unchanged:bank3F8EB–F93F allzero, F940=02, F941–F99F allzero. Matched actual pixels and M1 isolation validate that no new ghost projectile appears. Visible-kernel source is unchanged; code beyond the modified helper can relocate within its existing ORG region. The physical cycle calculations use76 CPU cycles per scanline and native register access cycles. Natural replays cover all64 observed prescaler phases at sound/Ranger probes. This is not a universal WCET or all-scene deadline proof.

## Provenance and reproduction

Approved V1 archive SHA `b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b`; DASM Debian2.20.14.1 package, stock Stella6.7.1, Gopher0.55.0. Project observer uses Stella7.0 commit `d55b1aec0d067a4c901a6dcdf81cb8f579685659`; exact original observer SHA `82a500026eb13e0c8e5df989b7aaf4b3d252a9b0ccb1bb4b587aa597488d9f9c`. Observer variants include source patches and hashes in the package manifest.

Native CI: https://github.com/Odourman/the-skraun/actions/runs/47655495769 (success), source/CI commit `64bf8ba2b46ee31f026acf47b61c0be035013b6c`. Downloaded artifact15989967698 SHA `3b534b86a9c96e01ed0a1779a5e1bb7bfa5c905c926cef9b34a9270c6c80ef3d` was actually retrieved and verified locally. First run failed solely because download-artifact nested the toolchain directory; flattening fixed it. Local X11 socket creation was unavailable; the exact shared helper was then run successfully in Actions. No local X11 pass is claimed.

Start with SOURCE/experiments/.../build.py and approved `dasm` on PATH. TESTS contains state replay, sweeps, phase grid, comparison, encoding, existing regression frontends and observer patch. ORIGINAL_WITNESS includes the original serialized state and before traces. REPLAY contains complete raw pixels, PCM, inputs, frame RAM and timer/audio bus for the selected repaired18000-frame route, plus before PCM/bus/profile. REGRESSION contains all directed outputs. SHA256SUMS covers archive members. Preserved original XIX141810715-byte archive remains separately available through work-order links; it is not duplicated wholesale.

The grid depends on the explicit unit-observer hook; do not use that hook for natural gameplay claims. A diagnostic control ROM disabling M1/P1 is an isolation instrument, not the playable candidate.

## Decision and limits

Recommend MAIN review the repaired candidate as the next T-based playable timing candidate. Both original fallback paths now preserve the shared epoch, the T-positive failures disappear across814 tested variants, and normal T mechanics remain pixel/event identical in32400 matched host frames. The original reservations are preserved. No new independent Verification, merge, PAL, mapper, XX or product promotion has been performed. HEALTH IX stops at this delivery.
