# THE SKRAUN | 04 - TEKNISKA GRINDAR

**Snapshot 2026-12-14.** XXXVI är avbruten; #156 är historisk och får inte startas. Bevara den oberoende verifierade XXXV-C som referens.

## Hårdvaruresurser

- NTSC: 262 kompletta rasterrader omkring 60 Hz, 76 CPU-cykler per fysisk rasterrad, 128 byte RIOT RAM inklusive stack. Faktiska TIA-skrivdeadlines och RIOT-epoch/underflow; aldrig enbart genomsnittscykler eller Stella autodetektering. Separera startup-fragment från fullständiga bilder.
- F6: 4×4 KiB = 16 384 byte. Bank0 AI, bank1 ljud/HUD, bank2 spelmekanik, bank3 renderer. Bankutrymme är inte cykelreserv eller RAM. Oallokerade luckor kräver kontroll av alla indexerade läsningar och bankgateway innan användning.
- P0 Skraun/halo, P1 återanvänds mellan fiender, M1 pil, BL orb och PF delar COLUPF. Bevara ägarskap, fysisk färg, faktisk bildsekvens och logisk kollisionssanning. Ingen ny tredje aktiv fiende eller kerneländring.
- Gemensam godkänd ATARI2600 TOOLCHAIN: https://drive.google.com/drive/folders/1Kk5e-WePyS9Abz8On0nRBGpcWVuBvh4F . Vid ImageMagick/X11-problem använd https://drive.google.com/file/d/1gRmPef2MdPmMY-9YrJYJRSOFPG-vaeNC/view . Återställ självständigt, undvik ominstallationer, kräv faktisk SMOKE_PASS. Lokal anpassad smoke måste redovisas som sådan. Native DASM, Stella, Gopher; kvalificera separat varje specialobserver.

## Fryst slutkandidat — kvarstående grindar

- XXXV-C har oberoende FINAL_VERIFICATION_PASS_WITH_LIMITATIONS: 227 995 kompletta262 utan avvikelse; 18 reparerade fall min21/22 cykler; 80 uppmätta $F0-livsfönster utan korruption. Två otillåtna injicerade treplatsfall263 kvarstår; tvåplatskontroller48/48. Ingen universal stack/WCET/hårdvarugaranti.
- Ingen ny verifieringskampanj eller implementation utan konkret ny risk och separat beslut. Accepterade grafikkompromisser återöppnas inte.
- Nästa rekommenderade praktiska test: exakt fryst ROM på fysisk NTSC-hårdvara, bildstabilitet, joystick/FIRE, halo, fiender, tillväxt, ljud, progression och omstart. Redovisa faktisk hårdvara och observationer. Separat releasebeslut; ingen automatisk merge.

## Bevisklasser och gränser

USER_APPROVED_DESIGN = beslut, inte ROM-bevis. SOURCE_ONLY = rådgivande analys. DEVELOPER_OBSERVED = egen faktisk bygg-/emulatorkörning. MAIN_REVIEWED = avgränsad granskning av frysta leveranser; ange vad som faktiskt omräknats. INDEPENDENT_VERIFICATION = separat order, roll och egna tester på exakt ROM. NOT_TESTED/NOT_FULLY_TESTED för ej genomförda kontroller. Ingen ny oberoende verifiering eller originalhårdvaru-PASS utan verkligt test. Riskbaserat, undvik upprepade fulla testkampanjer och kosmetisk scope creep. Ingen merge av produktkod, release, PAL, ny mapper eller senare fas utan separat uttryckligt användarbeslut.
