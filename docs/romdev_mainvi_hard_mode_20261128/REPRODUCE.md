# Reproduction notes

The package carries the exact source, baseline D source and ROM, F1 ROM, a native DASM build output set, relevant tools, scripts, JSON results, and raw captured frame sequences.

To rebuild within the original workspace layout:

```sh
PATH="$PWD/hardmode/toolchain:$PATH" python hardmode/source/build.py
sha256sum hardmode/F1-mask-next-row.bin build/arrow_halo_romdev4/THE_SKRAUN_FULLGAME1_ARROW_HALO_F6_NTSC.bin
```

Expected F1 hash for both files: `69a32da84b4dad63d65969a7b536060bfdf77446a074dad39c42666c2e58a4b6`.

Fixture scripts use actual Stella/libretro frame execution, with synthetic RAM setup clearly noted in each JSON file:

```sh
python hardmode/tools/attack_gate.py hardmode/toolchain/stella_libretro.so hardmode/F1-mask-next-row.bin hardmode/evidence/reproduction/gate-L1
python shield/tools/combat_orb_fixtures.py hardmode/toolchain/stella_libretro.so hardmode/F1-mask-next-row.bin hardmode/evidence/reproduction/combat-orb
python shield/tools/lifecycle.py hardmode/toolchain/stella_libretro.so hardmode/F1-mask-next-row.bin hardmode/evidence/reproduction/lifecycle
```

The recorded outcomes used in this handoff are in `evidence/`; scripts can emit fresh output to a separate directory.
