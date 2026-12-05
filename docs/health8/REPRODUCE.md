# Reproduktion

Paketet innehåller skyddad D2 under BASELINE och vald källrevision under CANDIDATE. Kör med gemensamma V1:s riktiga DASM på PATH.

1. Kör python CANDIDATE/experiments/fullgame1_arrow_halo_20261125/build.py två gånger i separata uppackningar. Förväntad SHA är427f419a401e5bc86b9edc94bf344fed5ae3f52526450608b1525a41aecd3b1a. Jämför varje bank.
2. För observatören, klona Stella7.0 commit d55b1aec0d067a4c901a6dcdf81cb8f579685659, applicera TESTS/observer-final.patch, kopiera TESTS/health_observer.hxx till src/emucore och bygg src/os/libretro med make platform=unix. Stock byggs före patch. Färdiga båda kärnor finns under TOOLS.
3. Kör python TESTS/observe.py TOOLS/stock.so BASELINE/D2.bin TESTS/route.script 900 out/stock. Kör därefter samma kommando med observer-final.so och HEALTH_ENABLE=1. Jämför hela RAM, pixels och emulator.wav. Använd900 som ett separat CLI-argument.
4. Kör8000 bildrutor med samma tape på respektive ROM. HEALTH_ENABLE=1 ger faktiska bus.bin för de första180 hostframes, profile.csv för hela körningen och native-metadata.json med alla fulla scanlineperioder och faktisk stackskrivningsbotten.
5. Angivet fixture-JSON som sista argument aktiverar syntetisk injektion. target-fixtures.json används med1000 bildrutor och route.script. reset-fixtures.json används med440 och reset.script. Varje injektion är redovisad i fixture-register.json. Kallstart görs med HEALTH_START_BANK=0,1,2,3 och240 bildrutor vardera.
6. Jämför rådata och hashes, inte MP4. bus.bin är little-endian array av fyra uint64 per post. Fält0 är CPU-cykel, fält1 hostframe<<32|event, fält2 bank<<32|PC, fält3 address<<32|value. Event0 instruction har SP som value,1 read,2 write,3 faktisk TIA-write har scanline<<8|register som address och färgklocka<<8|value.
7. Täthets- och statiska rapportverktyg i TESTS använder sina ursprungliga health8-katalogankare. Kör i den medföljande reproduktionsstrukturen eller anpassa endast in-/utdatavägarna. De är analysverktyg med specifik datadomän. current_stack_cfg.py kräver bankbins och output-JSON som argument. Dess PLA-begränsning ska behållas som INCONCLUSIVE.

Exakt frontendkommandorad har formen
`HEALTH_ENABLE=1 python TESTS/observe.py TOOLS/observer-final.so CANDIDATE/ROM.bin TESTS/route.script 8000 out/observed`.

Färska native CI-kommandon finns i TESTS/health8-native.yml. Gopher0.55.0 används med `regress add -frames 600 -tv NTSC -mapping F6 ROM.bin`, där -frames och600 är separata argument, sedan regress run. Repoets äldre Gopher0.57.2-körning i originalarkivet är separat historik.
