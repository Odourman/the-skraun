# Test matrix – final D

Every ROM-specific result below uses SHA-256 `c8f7c34bfa984cc6ded027b47048b402042c58acb44fd670bbee140e2290642c`, unless named as the explicit B2/C/pre-fix control.

| Check | Method / input | Result | Evidence |
|---|---|---|---|
| Clean build | DASM four source banks, `-f3`; 4×4096 bytes | 16 KiB F6; expected hash match | `build-D/` |
| Natural gameplay | Stella/libretro, naive seed 0, 7,200 frames | 7,192 active, no death; reached stage 3 | `gameplay/D-natural-120s.mp4`, `balance/seed-0.json` |
| Same-input balance | B2/C/D, 4 seeds, 7,200 frames each | transitions B2: 22/21/4/23; D: 2/21/2/20 | `balance/` |
| Ranger / combat hit alignment | Native libretro, 396 actual actor-frame cases | 396/396 overlap-hit agreement | `regression/combat_orb.json` |
| Orb | Native libretro, directed cases | 219/219 applicable; 37 skipped | `regression/combat_orb.json` |
| Life/reset/diagonal | Native libretro directed RAM/controller setup | life loss, invulnerability, reset and 12 diagonal direction/level cases pass | `regression/lifecycle.json` |
| Stage HP | Native stage transition calls with synthetic Stage/StageDir; one natural initial spawn | 22/22 HP values correct | `regression/stage_hp.json` |
| Reserve HP | Native reserve update with synthetic Stage/StageDir/slot | final 48/48; old D negative control 4/48 | `regression/reserve_hp.json`, `reserve_hp_before_fix.json` |
| World collision | Native Stella movement routine with injected geometry, 48 cases | stage 2 Y48 gains 4px at L1/L2/L3; diagonal glide remains | `collision/` |
| Prior 264 fixture | Native Stella, `previous-264.script`, 19-frame sequence | final sampled scanEnd 262 | `native-D/previous-264/` |
| Natural native run | Native Stella, same 7,200-frame route | fCount 7,200; final sampled scanEnd 262 | `native-D/natural/` |
| Stack | Native Stella `trapWrite $1f0 $1ff` on same route; static branch walk | 269,938 samples, min SP `$F4`; static min `$F3` conservative | `native-D/stack/`, `regression/stack_static.json` |

## Reproduction commands

Run at the project root with Python 3, Pillow, NumPy, FFmpeg, the included `toolchain/dasm`, `toolchain/stella`, and `toolchain/stella_libretro.so`. The capture scripts use the packaged `orig/` and `refs/input_slow.so` paths.

```sh
PATH="$PWD/toolchain:$PATH" python3 source/D/build.py
python3 tools/play.py toolchain/stella_libretro.so rom/THE_SKRAUN_MAINVI_D_F6_NTSC.bin naive 0 7200 evidence/replay aura
python3 tools/retro_capture.py toolchain/stella_libretro.so rom/THE_SKRAUN_MAINVI_D_F6_NTSC.bin evidence/replay/route.script 7200 evidence/replay/video
```

The reserve/stage/contact scripts intentionally mutate RAM to place test states; they do not alter the ROM. Natural gameplay and synthetic fixtures are kept separate in both scripts and reports.
