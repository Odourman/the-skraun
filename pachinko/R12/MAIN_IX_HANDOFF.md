# PACHINKO R12 — FINAL MAIN IX HANDOFF

Authority: #136. Frozen PR135 c2000c0e1d1627dcc625d67d9e5a8328060ebc2b; 16384-byte F6 NTSC ROM SHA256 6c8603760cda73b69035579a4ce357b9e8d8fcc39355dcbb8d542e8aa7b381d1. No production changes. PACHINKO_FAIL, category 2: bounded overscan deadline repair recommended; do not revert Ranger or approved halo. P0 not demonstrated. This is PACHINKO observation, not formal release verification.

## Completed
Exact DASM rebuild, approved V1 actual SMOKE_PASS, 18000-frame historical RAM/raster/RGB/PCM exact replay, input/pilot qualified. RAIN, TILT, CLOG, BOG, COUNTERFACTUAL, GATE ANALYSIS, IMPOSSIBLE BALLS executed. 33 sessions, 24 distinct policies (2 framebuffer-only, some deliberately open-loop), 1,632,000 callbacks, 1,486,049 active, 1,335 shared-prefix active excluded = 1,484,714 new active. Conservative subtraction of repetitive agent/corner segments leaves 1,113,577. 145,951 nonactive. 33 startup partial 30 lines, 1,631,965 complete 262, 2 complete 263. 8/8 stages, 3/3 levels, 4/4 worlds, 14/14 progression directions, 45 observed stage/level/direction combinations, 706 transitions. 45,986 new casts, 882 upgrades, 1,395 deaths. 4,225 Ranger edge events across all edges. 60min 216000-frame capture + seven 5min captures; all 342000 raw image hashes match. Native PCM preserved and roundtrip verified. No clipping observed.

## P1 W001/W002 — one inherited timing defect class
* W001 long-chaos seed13619 f103044 (zero-based), controller145 RIGHT+UP+FIRE, stage1 L1. 263 instead of262; exact cold prefix103046. Neutral 262.
* W002 extra-vision-evade (pixel-only) seed13643 f5139, controller80 LEFT+UP, stage4 L1. 263 instead of262; exact cold prefix5141. Neutral 262.
* Same serialized naturally reached state, 25 controller variants tested in each R12/A comparator pair. Identical RAM/raster/RGB hash/PCM counts for each corresponding variant. Thus not caused by R12's two changed edge bytes.
* Actual RIOT trace, relative to overscan TIM64T34: W001 bad guard +2195 TIMINT128 vs neutral +2008 TIMINT0; W002 +2188 vs +1965. Actual KnightBlocked three calls vs one with extra diagonal/axis fallback, contemporaneous active halo/arrow. Guard already late. Root cause hypothesis combined overscan workload; not a claim that only arrow or timer-wrap is defective. Preserve mechanics, repair timing and rerun witnesses.
* Critical package: https://drive.google.com/file/d/19nkAYphgtzgVGM1YoEqeA_Zebmzkeiy3/view

## P2 W003 — safe stationary shelter
rain-hide seed13629 exact 600-input prefix, then 18000 neutral active callbacks at (9,11), score100 unchanged, no damage/cast/arrow/warning. All262. A real bounded risk, not proof of infinite survival/score farming. MAIN design decision. Different FIRE-dependent corner died after removing FIRE. Natural BOG growth L2->L3 with DOWN at f7000, not blocked progression; agent stalls separately diagnosed.

## Tested scope and limitations
768 matched edge fixtures per A/R12, horizontal visible samples entry2.5->5.5 exit3.5->7.5; 108 escape gates pass; no demonstrated R12-specific Ranger defect. 4008 swept-arrow, 64 growth, 48 score, 48 result, 108 audio and 3597 physical M1 cases pass respective oracles. 144 eligible FIRE starts without miss. 192 stationary knight hit gates, 48 dodge, 48 invulnerability pass; 8 early out-of-reach halo interruptions not proven unfair; 48 actual overlap interruptions pass. Natural sword hit f118 avoidable by legal action after warning. K comparison 168/168 matching ROI gold masks, 164/168 full image exact; four full-image differences not fully attributed. No new halo development. 4968 stationary geometry cases, no occupied-core miss or hit without full mask overlap. Stack observer floor $01F6 all counted sessions. No universal beam/WCET or original hardware proof, exhaustive visibility/fairness, 20 fully adaptive human-equivalent profiles, precise per-weapon/cast attribution or human listening/fun claim.

## Delivery
Full 18-section report: https://drive.google.com/file/d/1sbfuIPQhnclkAAkq5SI-RW0CQjgT23aI/view
Evidence folder: https://drive.google.com/drive/folders/1UIZfAIhhTODbq6OKh0G8N7w1RjnRiUI3
Reproduction: https://drive.google.com/file/d/150iteEXlFVNy2esfjdomUg9t69jaJvZm/view
SHA256 manifest: https://drive.google.com/file/d/1znTG6zWmMT97Yg3ezfYUyMeRH7t_WGn6/view
Archive and split-file index: https://drive.google.com/file/d/1ZGoBrN5ErsutO1IJJ2-smNjX3Ju6arf1/view
60min gameplay: https://drive.google.com/file/d/14jPZ_0vQHCH8mr-6IVbs9mg8rnuWipzh/view
Native PCM: https://drive.google.com/file/d/13PjIdSZKg37fiBBWyjqgPawZku2scieb/view
All 8 stages: https://drive.google.com/file/d/1ijyWNIoTaJbxhY5QyBOOFQKCia5lzJ99/view
Pixel-only: https://drive.google.com/file/d/1LK0UyujsFf5WBdOtciPODkskJflpph-5/view
Full report SHA ac4e2bfe5d2d062f0db4dc49f5c93e4a455833c5e4c1a9535533ee161518353d. Archive/part SHA and upload metadata match. Restore original directory structure from the 23 zips plus supplement and indexed split files. Read full report for distinctions between measured fact, oracle, assumption and limitation. No production code/ROM change; no merge or release. STOP.
