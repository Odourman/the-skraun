# F1 test matrix (DEVELOPER_OBSERVED)

All final ROM-specific cases below identify F1 SHA-256 `69a32da84b4dad63d65969a7b536060bfdf77446a074dad39c42666c2e58a4b6`.

| Area | Setup / method | Observed result | Evidence |
|---|---|---|---|
| Build | Clean four-bank DASM build | 4 x 4,096 B; 16,384 B F6; pinned SHA matches | `build/` |
| Halo gate | Native Stella/libretro; fresh pulses, held FIRE and early press on L1/L2/L3 | Pulse intervals 18/24/30 frames; 12 active frames; held FIRE activates once; early press is discarded; movement continues in active and recovery periods | `evidence/gate/` |
| Combat/orb | Native Stella directed RAM fixtures | 396/396 actor-overlap hit outcomes; orb 219/219 applicable; 37 invalid generated positions skipped; L3 orb retain/downlevel `[3,0,2,0]` | `evidence/combat_orb.json` |
| Lifecycle/movement | Native Stella directed cases | Life 3→2; respawn invulnerability 58; L3 guard phases; game-over/reset; 24 direction-level combinations | `evidence/lifecycle.json`, `evidence/extra.json` |
| Extra life | Synthetic score/actor state enters real halo→KnightTick→AwardKnight path | 9,999 + 100 awards one life up to cap 9; at cap stays 9; 9,800 +100 does not cross 10,000 | `evidence/bonus_threshold.json` |
| Visor | Raw Stella frames, neutral/warning/strike/walk; both facings, both slots; all levels; halo off/on in walk matrix | 32 pose/facing/slot sequences ×24 frames; walk halo matrix 24 conditions ×24 frames =576 raw frames. D-to-F1 slit discontinuity is visible in comparison | `visor/` |
| Natural gameplay | Same 90-second periodic input route on D and F1 | F1: 5,400 frames, active 5,391; reached all 8 stages at f3,282 and L3 at f1,842; 2 downgrades; 0 lives lost; 13 arrow launches | `gameplay/`, `evidence/natural_naive/` |
| Tactical comparison | Same 3,600-frame tactical policy/seed against D | D: 17 arrow launches, 70 warnings/69 strikes, 0 downgrades/losses, remained L1. F1: 14 arrows, 50/49 warnings/strikes, 1 downgrade/life lost, reached L2 at f727 | `evidence/tactical_D.json`, `evidence/tactical_F1.json` |
| Ranger cooldown | Actual arrow launch timing in natural tactical traces | F1 first 12 launch intervals 182 frames, last 191; D observed intervals 214 frames in same policy run | `evidence/tactical_*.json`, `evidence/ranger_launch_intervals.txt` |
| Raster | Native Stella previous-264 route plus separate sampled run | Previous fixture: final `_scanEnd=262` after 19 frames. Sampled route: 110 reads were all 262. Not a per-frame exhaustive assertion | `evidence/native/` |
| Stack/RAM | Native stack-write trap plus exhaustive static branch analysis | Dynamic min SP `$F4`; static 16,006 states, max 6 nested returns, conservative min `$F3`. No added persistent RAM | `evidence/native/stack_static.json`, `stack-session.txt` |
| Paired draw-copy | Synthetic pair fixture | Attempt did not prove the intended simultaneous paired-copy pixels; explicitly unresolved | `evidence/limitations.md` |

The automated gameplay routes are comparable input policies, not equivalent human play. The tactical comparison is seed- and path-sensitive and does not prove isolated causation for any single difficulty parameter.
