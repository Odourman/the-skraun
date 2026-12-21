# THE SKRAUN – Boss Knight Tactical AI I

Developer playtest only. No merge, release or hardware sign-off.
Frozen input: MAIN XI Boxing Sword, commit `0166d5464d1f6296d435ac53ff9288ca2ce782f2`, SHA-256 `58d004ed52a278a4e11688544ae7242fee435b006ed4052017c048f2fdfe8268` (Drive and native DASM match).
Output: 16,384 bytes NTSC F6, SHA-256 `c70d5c9a6221d911558433dead4b81f89a37494214cdfe50acb9a7911670875a`.

## Changes
Classic retains its ordinary movement slots; Expert retains its stock double-step opportunity. A boss-only unit step selects a direct pursuit, a center passage for crossing the solid bands, a lateral flank, or a short lead based on a sampled past player position. A player outside the boss's physical Y range triggers alternating edge coverage and repositioning instead of trying to walk through the wall. Flank and lead decisions use 32-frame windows; the lead updates every 16 allowed frame phases. Visible magic can widen a flank, not cancel a committed strike. Recoil, warning, strike and death remain on the existing paths. No aiming at future inputs. The boss does not gain a frame-by-frame magic dodge.

Bytes changed against the base: bank 0: 21; bank 1: 290; banks 2/3 identical. None of the art or beam kernels changed. Reuses `$D7/$D8` only in solo boss encounters, where K2 is never alive; temporary `$E8..$EB` overlap the stock movement scratch lifetime. No extra hardware, permanent RAM allocation or added stack depth. Ordinary moves route through a 8-cycle non-boss dispatch and then use the exact stock logic. The ceiling stays 1 colour clock or row per axis per unit, at most 2 per frame. Actual timing guard reads existing RIOT, does not rearm it, and can forego a boss step under pressure. No mercy rule, attack tempo, body, HP, knockback, collision or projectile-rule changes.

Exploratory `PILOT` only led briefly and still locked in inaccessible corners. `REFINE` improved lead handling but did not solve corner camping. Unguarded `WATCH` produced a 263-line frame during Expert cast stage 7. A native bus trace showed two movement plans before the late overscan exit. The guard keeps the timer unchanged and avoids doing the extra work near the deadline. The final edge-watch phase picks a stable side instead of using player X parity.

## Reproduce
Use the approved Shared Toolchain with fresh `SMOKE_PASS` then run `python3 experiments/fullgame1_arrow_halo_20261125/build.py` from a clean checkout. The build asserts the candidate's exact ROM SHA.
Use the previously qualified Stella observer, SHA-256 `82a500026eb13e0c8e5df989b7aaf4b3d252a9b0ccb1bb4b587aa597488d9f9c`. With this directory on PYTHONPATH:
- `python3 matrix.py OBSERVER ROM MODE STRATEGY STAGE OUT`, mode 0/1, stage 1..8, strategies idle/run/circle/corner/cast/knock/magic3. RAM writes only seed the encounter/test state, not the fight. `natural-STRATEGY` bypasses all RAM writes and enters via original controller tapes. Do not equate scripted movement with qualitative human play.
- `go build -o replay replay_native.go` and `go build -o boss-fixture gopher_matrix.go` in the approved Gopher2600 module at `1b07252776ad92011bfcc3cb7a3fae524f5e1133`. `BOSS_STAGE=5 ./boss-fixture ROM BOOT_TAPE OUT.tsv`. A forced cleared-stage flag finds the requested existing boss arena before testing; controls only thereafter. Candidate runs must record actual bank0→bank1 tactical gateway traffic in every targeted scenario.
- `python3 video_compare.py BASE_ROM CANDIDATE_ROM TAPE OUT START_FRAME MODE_NAME`. Place the qualified observer as `stella.so` in cwd. The film is same controller input on both ROMs, physically rendered at 60 source frames/s. The right stream supplies the genuine TIA audio. A fresh replay of each side verifies raw pixels, input, 128-byte state, raster and PCM. Film decode is checked for missing/extra frames and RGB drift.

Indicative native matrix (112 scenarios per ROM): worst eligible no-motion streak in the fleeing-player test fell from 486 to 30 frames across eight stages/two modes. In other scenarios the boss can temporarily wait or reposition, and a player who stays outside the boss's physical reach is still not guaranteed to be hit. Seven scripted strategies are evidence for behavior variation, not a usability verdict or proof of general pathfinding. Solo boss fights still forbid another active actor; companion-actor stress belongs to the non-boss path.

## References
- Warren Robinett on the Adventure implementation: https://www.gamedeveloper.com/design/warren-robinett-reflects-on-his-signature-game-i-adventure-i-
- Adventure actual ROM disassembly and movement tables: https://arcarc.xmission.com/Web%20Archives/6502disassembly.com/2600-adventure.html
- Oh Shoot! developer on timed states, interception and obstacle detection: https://forums.atariage.com/topic/367878-new-atari-2600-homebrew-oh-shoot/page/2/
- Nick Bild's Combat native AI implementation: https://github.com/nickbild/combat

The implementation shares the bounded state/priority principle, not third-party source code. There is no per-frame global pathfinder or learned model.
