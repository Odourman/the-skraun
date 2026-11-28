# Reproduction notes

This directory is a self-contained package of the exact source, baseline D source/ROM, F1 ROM, real DASM outputs, selected Stella tools, scripts, result JSON, and captured frames.

From this directory, rebuild the ROM with the bundled DASM:

```sh
PATH="$PWD/hardmode/toolchain:$PATH" python3 hardmode/source/build.py
sha256sum THE_SKRAUN_MAINVI_HARD_MODE_F1_F6_NTSC.bin build/arrow_halo_romdev4/THE_SKRAUN_FULLGAME1_ARROW_HALO_F6_NTSC.bin
```

Expected SHA-256 for both ROM files: `69a32da84b4dad63d65969a7b536060bfdf77446a074dad39c42666c2e58a4b6`.

For a fresh native libretro fixture run, install Python 3, Pillow and NumPy, then run from this directory:

```sh
python3 hardmode/tools/attack_gate.py hardmode/toolchain/stella_libretro.so THE_SKRAUN_MAINVI_HARD_MODE_F1_F6_NTSC.bin evidence/reproduction/gate-L1
python3 hardmode/tools/combat_orb_fixtures.py hardmode/toolchain/stella_libretro.so THE_SKRAUN_MAINVI_HARD_MODE_F1_F6_NTSC.bin candidate evidence/reproduction/combat-orb
python3 hardmode/tools/lifecycle.py hardmode/toolchain/stella_libretro.so THE_SKRAUN_MAINVI_HARD_MODE_F1_F6_NTSC.bin candidate evidence/reproduction/lifecycle
```

The directed combat/orb/lifecycle fixtures inject RAM state to enter real game code; this is stated in their output. They are not natural play sessions. Existing captured outcomes used in the handoff are preserved in `evidence/` and can be compared byte-for-byte.
