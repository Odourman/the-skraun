# MAIN VI handoff – Hard Mode & Knight Visor Fix F1

Status: `DEVELOPER_OBSERVED`. This is the best playable developer checkpoint from the authorized order; it is not an RC or release candidate. MAIN should review the draft PR and play the included build before deciding whether to freeze it or request further balance work.

## Provenance

- Exact baseline: PR79/D, commit `3d95b2c5dd8bf22eb054a635b139b376a812a56d`, F6/NTSC ROM SHA-256 `c8f7c34bfa984cc6ded027b47048b402042c58acb44fd670bbee140e2290642c`.
- Experiment branch: `experiment/mainvi-arcade-hard-visor-20261128`.
- Draft PR: https://github.com/Odourman/the-skraun/pull/80
- F1 candidate: F6/NTSC, 16,384 bytes, SHA-256 `69a32da84b4dad63d65969a7b536060bfdf77446a074dad39c42666c2e58a4b6`.

## Implemented

- Knight post-strike recovery scales down with Skraun's level: 18/15/12 frames at L1/L2/L3; warning and strike phases remain unchanged.
- Ranger cooldown table is shortened in the existing stage bands from 176/150/126/102 to 144/120/96/72.
- Extra-life threshold is 10,000 (was 5,000); cap remains nine lives.
- Halo starts only on a fresh FIRE press, with 12 active frames then 6/12/18 recovery frames by level; accepted activation cadence is 18/24/30 frames. Movement is not locked. Early inputs are discarded and holding FIRE does not auto-repeat.
- Visor opening uses the adjacent open-row mask in neutral, warning, strike and walking data; 8x16 silhouette and two-step walking remain.

The full source and exact D-to-F1 patch are in the PR and package.

## Measurements and evidence

- Clean real DASM build of four 4 KiB banks matches the F1 SHA exactly.
- Stella/libretro: 396/396 combat-overlap cases, 219/219 applicable orb cases (37 invalid generated states skipped), life/reset and direction/level movement fixtures pass.
- Halo gate tests on all levels show 18/24/30 frame pulse intervals, no held-FIRE repeat, early press discarded, and movement during the inactive halo/recovery period.
- One uninterrupted 90-second automated play capture contains 5,400 frames at 60 fps with AAC stereo emulator audio. It reached L3 at frame 1,842 and stage 8 at frame 3,282. Automated input is not human playtesting.
- Under the same tactical input policy and seed for 3,600 frames, D had 17 arrow launches, 70 warnings/69 strikes, no life loss and stayed L1; F1 had 14 arrows, 50 warnings/49 strikes, one life loss and reached L2 at frame 727. These results are route-sensitive and do not isolate the contribution of each change.
- Actual Ranger arrow-launch intervals from captured RAM were 214 frames throughout the D tactical route and 182 frames for the first twelve F1 intervals, then 191 for the last. This confirms the shortened cooldown path in the tested run.
- The old 264-line fixture ended at 262 scanlines; a separate 110-sample native Stella run observed 262 at every sample. This is not exhaustive per-frame raster proof.
- Static call-graph traversal covered 16,006 states, with maximum six nested return entries and conservative minimum SP `$F3`; a short dynamic native trap observed minimum SP `$F4`. No persistent RAM was added.

## Limits / review items

- The test fixture intended to authenticate paired/double-copy sprite rendering did not establish a pass. One-slot visor frames cover both actor slots and facings, all four poses, and all three levels; walking has halo-on/off captures. The gameplay raw frames include natural terrain. Do not infer paired-copy qualification.
- The visor is transparent, so the terrain color remains visible through its opening; this change fixes the row discontinuity, not all color contrast on every map.
- Balance measurements are automated and seed-sensitive; a brief human playtest remains important, particularly at L2/L3.
- No Gopher2600 or physical console test, independent Verification, merge, mapper change, or public release was performed.

## Handoff files

- Complete ZIP: https://drive.google.com/file/d/1TSDhSnYf4ewOHJcNLmjbhr-97aeui0iO/view
- Direct F1 ROM: https://drive.google.com/file/d/1uhtzTEiC320-_5ZSp9JHIIo1tUsmiq3G/view
- 90-second gameplay with emulator audio: https://drive.google.com/file/d/1QroGRVB43N74VC0Fy1nJXJtHmLL_BEhU/view
- Visor before/after comparison: https://drive.google.com/file/d/1WL4Xc-FJ5ldt3uyX3T9Nm6h6RyS-Qdmh/view
- Drive project folder: https://drive.google.com/drive/folders/1tSipzf7bucrqFOwHBEH61fKvyl0z7D1z

Please verify each downloaded file against `SHA256SUMS.txt` in the package. PR80 is a draft review surface only; no merge or release action is requested.
