# THE SKRAUN – MAIN VI Hard Mode & Visor Fix (F1)

Status: `DEVELOPER_OBSERVED`, playable experiment checkpoint. This is not a release candidate and has not been independently verified.

## ROM

`THE_SKRAUN_MAINVI_HARD_MODE_F1_F6_NTSC.bin` is 16,384 bytes, F6/NTSC. SHA-256:

`69a32da84b4dad63d65969a7b536060bfdf77446a074dad39c42666c2e58a4b6`

The frozen PR79/D control is included as `THE_SKRAUN_MAINVI_D_F6_NTSC.bin` (SHA-256 `c8f7c34bfa984cc6ded027b47048b402042c58acb44fd670bbee140e2290642c`). Neither prior PR nor baseline branch was changed.

## Controls

Use the joystick for eight-direction movement. FIRE activates the halo on a fresh press; release FIRE before pressing again. The halo remains active for 12 frames. Accepted activations are separated by 18, 24, and 30 frames on levels 1, 2, and 3. Holding FIRE does not repeat. RESET starts a new game; F6 selects NTSC.

## What changed from D

- Knight recovery after a sword strike follows player level: 18/15/12 frames for L1/L2/L3 (warning and strike phases remain 16/9).
- Ranger cooldowns shorten from 176/150/126/102 to 144/120/96/72 in the existing stage bands.
- Bonus life threshold moved from 5,000 to 10,000 points; maximum lives remains 9.
- Halo activation now has a level-scaled 18/24/30-frame press interval, with 12 active frames and 6/12/18 recovery. Rejected presses during recovery are discarded, movement continues, and held FIRE does not auto-repeat.
- Knight helmet/visor mask has two consecutive open rows at the visor, fixing the mirrored walking-phase slit while retaining the 8x16 sprite and two-step walk.

Full exact source diff is `source_diff_D_to_F1.patch`.

## Reproduction

From this folder, with Python 3, Pillow, NumPy, FFmpeg, and the included DASM/Stella binaries installed/usable:

```sh
PATH="$PWD/hardmode/toolchain:$PATH" python3 hardmode/source/build.py
```

The package is self-contained for a DASM rebuild: `hardmode/source/`, `hardmode/toolchain/`, and `build/arrow_halo_romdev4/` are in the package root. See `REPRODUCE.md` for fixture examples. The packaged `.lst`, `.sym`, `.log`, bank binaries, and SHA sums are from the clean DASM build.

## Evidence guide

- `gameplay/F1_gameplay_90s.mp4`: uninterrupted 90-second Stella/libretro capture, 5,400 frames, 640x480 at 60 fps, H.264 video with AAC stereo emulator audio. Automated joystick, not human play.
- `gameplay/F1_emulator_pcm.wav`: captured emulator PCM before AAC encoding.
- `visor/visor_D_to_F1.mp4` and PNG: raw Stella callback-frame comparison; all 24-frame pose/direction/slot captures are included without redundant PCM WAV files.
- `evidence/`: gate, bonus threshold, lifecycle, movement, combat/orb and natural-route JSON plus native Stella scanline/previous-264 logs.
- `build/`: real DASM logs, listings, symbols, bank binaries, bank usage, and the 16 KiB output.

## Limits / remaining review

The matched 5,400-frame automated route reached all eight stage bands and L3 but is not evidence of human balance. A separate tactical policy behaved differently in the two builds: D produced 17 arrow launches, 70 warnings, 69 strikes, no life loss and stayed L1; F1 produced 14 launches, 50 warnings, 49 strikes, one life loss and reached L2. This supports that the changes alter tempo, but it does not isolate each balance parameter or prove a universal difficulty improvement.

The native 264-row regression fixture ended at 262 scanlines. A separate 110-sample native scanline run observed 262 each time. It is sampled evidence, not a full per-frame raster proof. Static call-graph analysis finds a maximum of six nested return entries and conservative minimum SP $F3; short dynamic native capture observed minimum SP $F4. No new persistent RAM was allocated.

The exact paired-sprite/DRAW-copy visual case was attempted but not successfully established by the fixture: do not treat it as passed. Core one-slot visor tests cover both actor slots, both facings, four poses, all three levels, and halo on/off; natural frames include the terrain background. Double-copy overlap and broader human playtesting remain for MAIN review. Transparent visor pixels reveal the underlying terrain, as intended; the change fixes the adjacent-row mask discontinuity and does not make every terrain color identical.

Prior PR79/D evidence remains applicable only to unchanged source/bytes and prior tests; this package re-runs the relevant attack, combat/orb, lifecycle, visor, stack, and raster checks against F1. This work does not claim Gopher2600 or physical hardware qualification. No merge, public release, or independent Verification was performed.
