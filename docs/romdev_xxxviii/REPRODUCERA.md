# Reproduktion av XXXVIII

Kontrollera `sha256sum -c SHA256SUMS` från arkivets rot; arkivets transporthash finns i separat leveransmanifest. `unzip -t` kontrollerar alla CRC. `source/experiments/fullgame1_arrow_halo_20261125/` är den ordagranna källan på källcommiten.

## Bygg
Använd den godkända Atari2600-toolchainens `bin/dasm`. Lägg dess bin-katalog i PATH och kör:
```sh
python source/experiments/fullgame1_arrow_halo_20261125/build.py
```
Bygget kontrollerar de fyra faktiska DASM-bankernas längd och förväntad SHA. Utgången ligger i `source/build/arrow_halo_romdev4`. Råtape-frameindex börjar på noll. Debugger-/observatorprover är rena läsningar om inte diagnosskriptet uttryckligen skriver en målbildstart.

## Native
- `tools/stage-matrix.py OBSERVER_ROMCORE.so CANDIDATE.bin NY_UTKATALOG`: 480 diagnoser placerar testet, inga minnesskrivningar efter starten; samma motor, officiell ROM, riktiga emulerade bildrutor. Före-/efterbilderna och råresultat ingår.
- `tools/media.py OBSERVER_ROMCORE.so CANDIDATE.bin TAPE NY_UTKATALOG`: naturlig kontrollerinspelning, utan diagnosinjektion. Återspelets ingångar använder de tidigare libretro-knappindexen 2=SELECT, 3=RESET och 0=FIRE. Båda råtaperna finns i `inputs/`, biblioteksfrontenden i `tools/`.
- `tools/beam.py OBSERVER_ROMCORE.so CANDIDATE.bin TAPE NY_UTKATALOG 570 675 0` respektive `1` med busstrace aktiverat kör samma 105 bildrutor i två separata processer. Jämför TRACE_REGRESSION.json. Kör i en källrot med `work/build/arrow_halo_romdev4/bank3.sym` på samma sätt som vid originalkörningen, eller peka symbolsökvägen på den bifogade listingens symboler.
- `tools/trace-gopher.go` kompileras inne i samma Gopher2600-modulmiljö som den kvalificerade observatören (Go 1.26; originalprojektets metadata finns i verktygsunderlaget), med den NTSC/joystick som rapporten anger. Programmet tar ROM, fysisk inputtape och ny TSV-utdata. Gopher-taperna ligger under `evidence/gopher/` med normaliserade bitar 2=RESET, 3=SELECT. Resultaten omfattar RAM-/bussobservation, faktiska F6-portars läsning och stack. Alla råa bitar var från emulatorns faktiska körning.
- I `prior-tools` finns återanvända exakta XXXVII-kontroller/fixtures och respektive README för riktade prov. När tidigare harness använder `repo/build/arrow_halo_romdev4` länkas arbetskopian dit och den bevarade `arrow-audit-opt-original/srcarchive/fixture_frontend.py` sätts i den angivna sökvägen. Den äldre frysta bas-commitens verifierade råresultat för jämförelsen ligger separat i `reference-xxxvii`.

Märk aldrig ett diagnostiskt initierat offsetdrag som en naturlig match. Release kräver separat ägarbeslut.
