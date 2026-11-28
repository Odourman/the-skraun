# Playtest and measured results

## Natural 120-second input run

A fixed, periodic joystick/FIRE sequence ran in Stella/libretro for 7,200 frames at 60 Hz. The same input policy and seed were used for B2, C and final D; this is a reproducible automated input, not human play. The D run remained active for 7,192 frames, had no life loss, 11 halo activations, five warning events and three strikes. It reached stages 2 and 3 but did not reach level 2/3 with seed 0. The associated video is one uninterrupted 120-second capture with AAC stereo game audio.

Four 120-second seeds gave stage-transition counts:

| Seed | B2 | C | Final D | D observations |
|---:|---:|---:|---:|---|
| 0 | 22 | 2 | 2 | Remained level 1; no life loss |
| 1 | 21 | 21 | 21 | Reached level 3 and entered tier 1 at frame 5,545 |
| 2 | 4 | 2 | 2 | One level-1 life remained; no death |
| 3 | 23 | 21 | 20 | Reached level 3 and entered tier 1 at frame 5,540 |

These counts include the pendulum endpoint transitions and are not a skill rating. The strong seed dependence shows that this automation is useful for regression comparison but cannot establish human balance. Tier 2/saturation was not reached naturally in these four runs.

## D collision test

Stella/libretro movement was measured against an isolated, RAM-injected collision-table fixture (48 cases: 8 worlds × 3 sizes × 2 Y positions). On world 2 at Y48, the stop moved from X95 to X99 at L1 and X83 to X87 at L3. All 36 measured front pixels in the sampled four-pixel strip were visually blank; diagonal input still glided along the blocked horizontal axis (+8 Y). The fixture injects the same audited rectangles into RAM to isolate collision response. It does not claim a pixel-perfect collision rewrite or a complete manual route audit.

## HP and reserve tests

- Real Stella frame transitions: 22/22 initial/new-stage HP cases matched the 2/3/3/4 world base table across tier 0/1/2 for stages 2–8, plus natural new-game stage 1/tier 0.
- Reserve spawn: 48/48 cases matched for both actor slots, eight stages and three HP tiers. The pre-fix D ROM reproduced the wrong-slot HP write (4/48); final D passes 48/48.
- The synthetic tests set stage/tier RAM before invoking actual game transition or reserve-update code. They do not claim the game naturally completed all eight stages at all tiers.

## Other directed regression

- 396/396 aura/actor core-overlap outcomes agreed with the native Stella hit result.
- 219/219 applicable orb cases passed; 37 of 256 generated positions were skipped because the test oracle found no valid state for that case.
- L1 life loss and invulnerability, game-over FIRE/RESET, L3 guard phases, and eight diagonal directions at all three levels passed directed Stella tests.
- Native Stella natural route: 7,200 frames; `_fCount=7200`, `_scanEnd=262` at final sample. The frozen previous-264 input fixture advanced 19 frames and ended at `_scanEnd=262`. These are final-sample checks, not a claim that a scanline counter was logged and independently asserted for every frame.
- Dynamic native stack trap sampled 269,938 entries; minimum observed SP `$F4`. Static all-branch CFG reached 15,985 states, max 6 nested return entries (conservative minimum `$F3`). `$F0–$FF` remains stack-reserved; no new persistent RAM was allocated.

Gopher2600 was not available in the environment. No physical-console test, human balance study, or independent Verification was performed.
