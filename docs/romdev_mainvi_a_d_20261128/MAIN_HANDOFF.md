# MAIN VI handoff – A–D final checkpoint

## Recommendation

Review final D as the preferred playable development checkpoint, with C retained as a lower-variance fallback. Do not mark this as RC or release it yet. This is `DEVELOPER_OBSERVED`; no independent Verification, merge, public release, or hardware qualification is claimed.

## Provenance and bytes

- PR78/B2 base: code `0fce7ccd6ab6d47703bf7233b7a7c928eb338704`, ROM SHA-256 `8d4f0b27ff84fcef5dda046581b60b9cf45f90db5f27889f852b02fd721a564e`.
- A checkpoint: `d7800b52a13404dc377e9bab23d9f30fb1c60df4`, ROM `9ebb8f9ab78484badd72913585186108e93e35af4111b0a0931e01dd9ae429e2`.
- B checkpoint: `7968947c394f2503bfb7837c57291fa49efa5670`, ROM `57137ad38694638991509f272b400cc179639284927f498c638ae9526869e950`.
- C checkpoint: `07812eac5e5dd8b72a66157e5080c50a3c096f9e`, ROM `99e761ae1a380d3e0f44930a824e5f48a6f335798a8120808ea8b4422cbb13a7`.
- Final D ROM: F6/NTSC, 16 KiB, SHA-256 `c8f7c34bfa984cc6ded027b47048b402042c58acb44fd670bbee140e2290642c`.

D changes C by storing a 2-bit loop tier in previously unused `StageDir` bits `$60`, saturating at tier 2, applying the additive HP table to initial and reserve knights, and preserving the chosen reserve actor slot across the HP table lookup. It does not allocate RAM or alter the movement, Ranger, sword, halo, renderer, or mapper code. B changes only stage-2 interior X bounds by four pixels. Full source and diffs are in this package.

## Evidence

The complete evidence set, buildable source and ROMs are in the accompanying ZIP. Native Stella 6.7.1 and Stella/libretro were run on the final ROM. DASM clean build is pinned to the exact final hash. See `evidence/TEST_MATRIX.md` for commands, output files, exact versus injected states, and measured values.

## Limitations

The 120-second route is automated and seed-sensitive. D's tier 1 was reached in two of four seeds; tier 2/saturation was not naturally reached. The 48 reserve and 22 stage-HP tier cases are synthetic RAM setups that enter real emulator code. The collision check is a directed injected-rectangle test, not a full route proof across every orb/spawn combination. Raster scanline and frame count are sampled at run end, not logged per frame. Gopher2600 and physical hardware were not tested.

No product merge, release, or independent Verification has been performed. The next useful step is MAIN review of the PR and package, followed by a short human playtest focused on stage 3 onward and the second pendulum loop; only then decide whether to freeze or adjust the HP curve.

## Direct handoff files

- Complete package on Drive: https://drive.google.com/file/d/1fHMG6cgx23RlT6Ha8yozeU_yfdnQF3Fp/view
- Preferred final D ROM: https://drive.google.com/file/d/1ong62dxHi8UT-qg49-nDZDkUSU4jGPV2/view
- Continuous 120-second gameplay with emulator audio: https://drive.google.com/file/d/1tCdQS65miUwlCP31tP6GNwo_XsGDnVWZ/view

The Drive package is the review artifact. Its ZIP includes the ROMs, complete A/B/C/D source, real DASM outputs, test evidence, scripts, native emulator files and the actual C-to-D source diff. The binary upload and video upload are convenience copies; validate all delivered content against the included SHA-256 manifest.
