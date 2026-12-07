# THE SKRAUN – VERIFICATION II → MAIN VII
## FINAL RELEASE ACCEPTANCE: MAT Balanced
**2026-12-07 · INDEPENDENT_VERIFICATION: PASS_WITH_LIMITATIONS**

**Frozen target** (only this MAT Balanced source, not PR120): NTSC F6 16,384 bytes; SHA256 `84b8afa98b4eb0b7550830fa1d38da8fee46e646ac7f126a24b1c6380e8150c5`.

**Authority:** [Issue #122](https://github.com/Odourman/the-skraun/issues/122). **No new reproducible release-blocking defect found.** This is a bounded independent emulator qualification, not an original-hardware or human play/audio PASS. MAIN VII alone decides release. No production modification, no PR merge, no release.

### Exact original provenance and genuinely new build
- Original [MAT ZIP](https://drive.google.com/file/d/1ysa9QdpS6wV4ZO7i-sYsE-XgtuiQE5ew/view), 11,833,351B SHA256 `6f5019c3f032a32346ac4087ae0bf8210999fa90d89d22534d3b7dc172cea34b`; 137/137 SHA manifest and ZIP CRC PASS.
- Four frozen source Git blobs: `5e0041debb17e16467eee13a6db83c7f248a13b2`, `a0c320521ff8113d1590fc53869583553d7bae59`, `607b9f4a799f355bafb07c6a5d8ada14365da4f2`, `b46b0692e28f0bb814c8d21ae1fcc07a7a1580cc`. All 4 hash-identical.
- Two independent real DASM 2.20.14.1 rebuilds, 4x4096B bank concatenation: **16,384B and exact MAT ROM SHA256 in both**, byte-identical with archived MAT.
- XXII-D protected PR120 SHA256 `01c1e05c782d221939438664eb533841e2fac2c7f80caf873c849d66ea821198`; difference MAT vs D only bank2 93 byte positions + bank3 23 (bank0/1 unchanged).
- **Actual fresh shared-toolchain V1 `LOCAL_TOOLCHAIN_SMOKE_PASS`**, including exact archive and bootstrap script SHA, 50/50 internal manifests, two DASM smoke builds, Gopher 1800+1800 replay 1/0, stock Stella 6.7.1 native X11 FIRE/RGB test. Independent candidate Gopher3000+replay 1/0 and actual stock Stella screenshot/FIRE/movement. Source-qualified separate Stella-libretro observer SHA256 `82a500026eb13e0c8e5df989b7aaf4b3d252a9b0ccb1bb4b587aa597488d9f9c` was used for deep bus/RAM/pixel/PCM measurements, not confused with stock emulator.

### Independent matched full runs
From coldstart, 3 archived joystick-input tapes replayed **fresh on both MAT and D** without RAM injection: strategic18,000 + aggressive3,600 + novice3,600 = **25,200 MAT** and **25,200 D** frames. One separate new, independently generated joystick policy 3,600 MAT frames. Startup interval is 30 rasterlines per run; each subsequent *complete* interval 262 rasterlines (25,197 per candidate for the three matched tapes; 3,599 for new joystick). No observed 263+ scanline failures.
- Strategic: all eight worlds, 22 stage transitions including both pendulum endpoints and revisits, 22 level-ups, 20 level-downs, 5 life losses, 3,348 L3 frames (551 L3 frames in narrow world6), 0 player solid-obstacle overlap and 0 out-of-bounds found.
- **All 25,200 matched frames** have matching semantic events and identical PCM audio MAT versus D. Entire RIOT state differs only on render scratch byte `$A6` (128 strategic +14 aggressive, 0 novice). WAV samples across whole 300s strategic sequence have **zero clipped samples**. Measured natural stack floor `SP=$F6`, not a global worst-case guarantee.
- All new framebuffer, RIOT and physical scanline results independently matched the supplied reference profile at each frame. Historical reference equality is **additional cross-check**, not a substitute for actually running the emulator.

### Fair combat / life / graphics
- **808 synthetic scenario replays**, 19,008 real emulator frames, all 262 lines: hit200/200, miss192/192, shield192/192, invulnerable192/192, sword32/32, 88/88 death hold/position cases; an old damage flicker tag gives 136/144 but the same four misses per half repeat in D; not proven MAT regression.
- **16/16 independent PC-based last-life/game-over/restart** cases across 8 worlds x arrow/sword, actual PC `$F701` and 3-life FIRE reset at frame23; an older 0/16 results-only assertion had omitted the necessary FIRE input, not a game fault.
- **5,133 actual synthetic arrow state/render cases** showed 5,133/5,133 262-line stable intervals and valid stage/level. The attempted on/off RAM-activity *pixel difference oracle was invalid* because unrelated graphics changed; **therefore no claim of 5,133 exact M1 pixel PASS** and no erroneous 5,133 product FAIL. Full M1/ghost pixel matrix NOT FULLY TESTED.
- **Natural f16533→f16534 arrow injury witness**: approaching arrow visible immediately preceding contact; L3→L2 loss at collision; M1 separate pixel component occluded in actual hit frame under visual priority/flicker. No unseen unexplained damage demonstrated.
- Bank3 exact arrow guard invariant physically checked: `F8EB..F93F` all zero, `F940=02`, `F941..F99F` all zero. P1/halo bitmap changes are source-only graphics deltas; no collision/score/audio/timing source logic changed from D.

### Timing, bus and actual sound
- **20 new natural RAM-free-injection TIA observer bus captures** across worlds, L1–L3, world6, arrow injury, gameover and competing sound: 3,812 WSYNC, 3,351 GRP0, 1,674 GRP1, 1,676 ENAM1; real PC/bank/scanline/color-clock data in ZIP. ENAM1 normal row clock45, delayed VDELP1 explains late GRP1 values including up to clock225 in last-row cleanup. Source hot-path `PairSecond` 73 cycles typical, conservatively up to 76; **this is not universal WCET or original-TIA beamdeadline certification**.
- Real natural TIA register writes showed `AUDC=$0C`, `AUDF=$1A` and level hum volume `AUDV=$04/$07/$0A` in representative level1/2/3 episodes, both channel priorities; 0 writes in some single overscan frames can be deliberate sound postponement. Matched-D PCM streams byte-identical and no clipping in long sample. ~194.29Hz is TIA config expected from code, not independently measured FFT.
- HEALTH IX previous 814 timer cases are **developer reference, not 814 newly repeated independent tests**. MAT timing/audio source bytes unchanged versus D, and test focus was on new worst scenes + real 262 intervals.

### Classification
**PASS:** Exact source and ROM build, official smoke, matched 25,200-frame MAT/D gameplay/RAM/PCM equivalence, all-eight-world progression, directed damage/loss/reset, sampled natural TIA and voice register traces, F6 M1 ROM guards, independent Gopher and stock Stella MAT runs.

**PASS WITH LIMITATIONS:** Stage6 L3 open movement over recorded trajectory, ROM timing/RIOT high-water over covered states, arrow cue/contact with priority hiding M1 on actual hit frame, accepted two enemy seats, original orb, flicker and voice priority. Full pixel-mask matrix, all dynamically injected states naturally reachable, and worst-case physical TIA deadlines not globally proven.

**NOT TESTED:** physical original Atari2600/CRT/RetroN77, human play and listening, PAL, mathematical exhaustive 6507/TIA state space. None is falsely reported as PASS.

### Archived evidence and independent reproduction
**[Complete evidence ZIP in project Google Drive](https://drive.google.com/file/d/18TXQt1_YKnolxlp-J9N1QnzIdJQRNSIF/view?usp=drivesdk)** — 10,042,011B, SHA256 `5af0430c92936f4538f7a1b57f8827584b393744b7fafd23a3dad0fbba71cc3b`; **416 members / 415 verified SHA256 manifest lines / CRC PASS**. Includes Swedish full report, exact ASM+ROM, two independent DASM listings, official toolchain logs, input profiles, independent test scripts, native video screenshots/PCM, real bus binary records and counterexamples/test limitations.

**MAIN VII disposition recommended:** Accept **PASS_WITH_LIMITATIONS** as this one independent technical RC check; proceed to user's separate human review and MAIN publication decision. No arbitrary gameplay/graphics/sound redevelopment without a concrete reproduced blocker. Protected D remains unchanged as fallback. **VERIFICATION II STOP.**