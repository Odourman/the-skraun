# THE SKRAUN – Boss Knight Tactical AI I

Developer playtest only. No merge, release or hardware sign-off.
Frozen input: MAIN XI Boxing Sword, commit `0166d5464d1f6296d435ac53ff9288ca2ce782f2`, SHA-256 `58d004ed52a278a4e11688544ae7242fee435b006ed4052017c048f2fdfe8268` (Drive and native DASM match).
Output: 16,384 bytes NTSC F6, SHA-256 `b29615b8a25fb54dee05b964d27556e5f59797f59b808ebd8e206318432f5abd`.

## Changes
The boss alone selects a direct pursuit, a center passage for crossing the solid bands, a lateral flank, or a short lead based on a sampled past player position. A player outside the boss's physical Y range triggers alternating edge coverage and repositioning. Flank and lead use timed windows; the lead updates every 16 allowed frame phases. A ±2 clock deadband prevents horizontal chatter during a tactical step. The classic cadence is unchanged. Expert still uses the original double-tempo path in its press windows; a tactical step is deliberately single. The ordinary AI instruction path and raster kernels are unmodified. The visible-magic, warning, strike, recoil and death paths fall back to the original combat logic; no script-based player input prediction.
 
ROM byte diff: bank 0: 15; bank 1: 423; banks 2/3 identical. Two bytes in the inactive K2 coordinate slot track previous X and signed lead. K2 is never marked alive in a boss arena. The preserved wall resolver reads the same expanded solids. Scratch E8..EB follows the original actor lifetime. No extra RAM hardware or higher observed stack. There is deliberately no moving attack, automatic magic dodge or extra hostile actor. The only possible per-frame speed change is swapping a qualifying expert press for a single tactical step in other windows.

Negative checkpoints: the first gate shared by ordinary knights altered pre-boss audio timing. The intermediate WATCH candidate also slipped to 263 lines during an Expert cast on stage 7. Both were rejected. The isolated final gate leaves the normal CPU path intact. Deadband comparison (three alternating adjacent one-clock steps, excluding attack/impact frames): 40 base, 113 isolated without deadband, 28 final. Strategic turns and occasional brief reversals still occur. A baseline-versus-final same-input native check is not evidence that every human strategy has equal success.

## Measured candidate
- Two byte-identical fresh DASM builds, shared toolchain SMOKE_PASS.
- Stella: 112 seeded scenarios (eight arenas, two modes and seven policies), 44,887 final fight frames, no raster fault. Base: 43,026. Worst continuous no-motion sequence in the flee policy: 486→31 frames. Stationary-player first strike median: 39→58 frames. Attack starts across the suite: 455→443; that is not a guaranteed escalation in every strategy. Combat-oriented scripted wins: 40/48→38/48.
- Gopher2600: 23,726 callbacks across 16 seeded and two cold-start tape runs; after the first five callbacks per run, 23,636/23,636 at 262 lines. All 16 seeded fights hit the tactical bank gateway. Stack maximum 10 bytes. The two nonboss cold-start tapes (12,526 callbacks) matched base input/raster/all RAM and audio/blanking IO trace byte for byte.
- Exact-ROM visual comparisons: 938 Classic and 385 Expert source frames at 60 fps. All captured BGRA/RAM/inputs/scanlines and raw PCM separately replayed per ROM; every frame decoded. Pre-boss Classic/Expert PCM and images match base on these tapes.
- Stella 21-frame native bus witness, Expert cast on stage 7: observed overscan first-poll maximum 1,870 CPU cycles from its timer load, VBLANK first-poll maximum 2,166 cycles. Observed bank1 preflight to stock tick 26–40 cycles; one actual lead proposal took 295 cycles to the stock wall checker. These are measured witnesses, not global worst-case cycle proofs.
- The observed 31-frame stationary bound applies to the specified fleeing-player test only. Physical NTSC / RetroN hardware and independent verification have not been performed.

## Reproduce
Use the approved Shared Toolchain with fresh `SMOKE_PASS` then run `python3 experiments/fullgame1_arrow_halo_20261125/build.py` from a clean checkout. The build asserts the candidate's exact ROM SHA.
Use the previously qualified Stella observer, SHA-256 `82a500026eb13e0c8e5df989b7aaf4b3d252a9b0ccb1bb4b587aa597488d9f9c`. With this directory on PYTHONPATH:
- `python3 matrix.py OBSERVER ROM MODE STRATEGY STAGE OUT`, mode 0/1, stage 1..8, strategies idle/run/circle/corner/cast/knock/magic3. RAM writes only seed the encounter/test state, not the fight. `natural-STRATEGY` bypasses all RAM writes and enters via original controller tapes. Do not equate scripted movement with qualitative human play.
- `go build -o replay replay_native.go` and `go build -o boss-fixture gopher_matrix.go` in the approved Gopher2600 module at `1b07252776ad92011bfcc3cb7a3fae524f5e1133`. `BOSS_STAGE=5 ./boss-fixture ROM BOOT_TAPE OUT.tsv`. A forced cleared-stage flag finds the requested existing boss arena before testing; controls only thereafter. Candidate runs must record actual bank0→bank1 tactical gateway traffic in every targeted scenario.
- `python3 video_compare.py BASE_ROM CANDIDATE_ROM TAPE OUT START_FRAME MODE_NAME`. Place the qualified observer as `stella.so` in cwd. The film is same controller input on both ROMs, physically rendered at 60 source frames/s. The right stream supplies the genuine TIA audio. A fresh replay of each side verifies raw pixels, input, 128-byte state, raster and PCM. Film decode is checked for missing/extra frames and RGB drift.

Indicative native matrix (112 scenarios per ROM): worst eligible no-motion streak in the fleeing-player test fell from 486 to 31 frames across eight stages/two modes. In other scenarios the boss can temporarily wait or reposition, and a player who stays outside the boss's physical reach is still not guaranteed to be hit. Seven scripted strategies are evidence for behavior variation, not a usability verdict or proof of general pathfinding. Solo boss fights still forbid another active actor; companion-actor stress belongs to the non-boss path.

## References
- Warren Robinett on the Adventure implementation: https://www.gamedeveloper.com/design/warren-robinett-reflects-on-his-signature-game-i-adventure-i-
- Adventure actual ROM disassembly and movement tables: https://arcarc.xmission.com/Web%20Archives/6502disassembly.com/2600-adventure.html
- Oh Shoot! developer on timed states, interception and obstacle detection: https://forums.atariage.com/topic/367878-new-atari-2600-homebrew-oh-shoot/page/2/
- Nick Bild's Combat native AI implementation: https://github.com/nickbild/combat

The implementation shares the bounded state/priority principle, not third-party source code. There is no per-frame global pathfinder or learned model.
