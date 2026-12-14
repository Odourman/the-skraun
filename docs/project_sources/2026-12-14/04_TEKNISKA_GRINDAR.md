# THE SKRAUN | 04 - TEKNISKA GRINDAR

**Snapshot 2026-12-14.** För XXXVI gäller den fullständiga bindande testordern #156. Bevara den oberoende verifierade XXXV-C som referens.

## Hårdvaruresurser

- NTSC: 262 kompletta rasterrader omkring 60 Hz, 76 CPU-cykler per fysisk rasterrad, 128 byte RIOT RAM inklusive stack. Faktiska TIA-skrivdeadlines och RIOT-epoch/underflow; aldrig enbart genomsnittscykler eller Stella autodetektering. Separera startup-fragment från fullständiga bilder.
- F6: 4×4 KiB = 16 384 byte. Bank0 AI, bank1 ljud/HUD, bank2 spelmekanik, bank3 renderer. Bankutrymme är inte cykelreserv eller RAM. Oallokerade luckor kräver kontroll av alla indexerade läsningar och bankgateway innan användning; #156 behöver inte ny allokering.
- P0 Skraun/halo, P1 återanvänds mellan fiender, M1 pil, BL orb och PF delar COLUPF. Bevara ägarskap, fysisk färg, faktisk bildsekvens och logisk kollisionssanning. Ingen ny tredje aktiv fiende eller kerneländring.
- Gemensam godkänd ATARI2600 TOOLCHAIN: https://drive.google.com/drive/folders/1Kk5e-WePyS9Abz8On0nRBGpcWVuBvh4F . Vid ImageMagick/X11-problem använd https://drive.google.com/file/d/1gRmPef2MdPmMY-9YrJYJRSOFPG-vaeNC/view . Återställ självständigt, undvik ominstallationer, kräv faktisk SMOKE_PASS. Lokal anpassad smoke måste redovisas som sådan. Native DASM, Stella, Gopher; kvalificera separat varje specialobserver.

## XXXVI:s riktade acceptansgrind

- Exakt dubbel rebuild av start-ROM och kandidat, SHA-256, bankvis binärdelta och källa. Förväntad 12-byte bank0-ändring är hypotes, inte mätresultat. Ingen övrig ROM-/RAM-/rendererändring.
- Mät faktiska attacktider i uppdateringstick och renderade bildrutor. Bevara svärdets synlighets-/skadegrind och ljud, faktisk Ranger releasevalidering, attackförskjutning och enpilssystem. Kontrollera alla åtta banor och tre nivåer, samtidig readiness, avbrott/återhämtning och multiplexer. Kort varning får inte göra svärdsträffar oläsbara eller osynliga.
- Kadens 7/8 betyder mer potentiell rörelse/kollisionsarbete. Riktade worst cases: två legitima fiender, närstrid, halo, pilar, orbupptagning, övergångar, stack, timergränser. Reproducera tidigare 18 reparerade vittnen och 25 HEALTH X-inputtyper där tillämpligt; bevara korrekt fysisk timing och identifiera ändrade exekveringsvägar. Inga nya onormala kompletta bilder i lagliga testfall; skilj exakta matchningar från ändrade speltillstånd.
- Skyddad XXXV-C: oberoende 227 995 kompletta262 utan avvikelse; 18 reparerade fall min21/22 cykler; 80 uppmätta $F0-livsfönster utan korruption. Två otillåtna injicerade treplatsfall263 kvarstår; tvåplatskontroller48/48. Ingen universal stack/WCET/hårdvarugaranti. Det är referensbevis, inte automatiskt XXXVI-PASS. Bevaka $F0/$01F0 alias och faktiskt live-fönster, inte bara observerad SP-min.
- Bevara orb X30/126 Y83 och tillväxt L1→2/L2→3; ingen ny låsning. Bevara grafikkompromisser, magi, rörelse/slide, poäng, progression, ljud, death/reset och tvåplatsregler. Jämför faktisk intensitet, skador, attacker, överlevnad, progression, stalls och lyckade Ranger-skott med matchade strategier/seeds; olika AI betyder olika trajectories, inte påtvingad identisk replay.
- Leverera ny femminuters 60fps gameplay med autentiskt emulatorljud, riktad före/efter-jämförelse, exakta ROM-/source-/commit-/SHA-bevis, raw testspår, reproduktionsinstruktioner, checksummor och Drive readback, native CI och GitHub-handoff. Negativa utfall redovisas, inget vidare mandat. En misslyckad kombination får isoleras inom #156 men inte promoveras automatiskt.

## Bevisklasser och gränser

USER_APPROVED_DESIGN = beslut, inte ROM-bevis. SOURCE_ONLY = rådgivande analys. DEVELOPER_OBSERVED = egen faktisk bygg-/emulatorkörning. MAIN_REVIEWED = avgränsad granskning av frysta leveranser; ange vad som faktiskt omräknats. INDEPENDENT_VERIFICATION = separat order, roll och egna tester på exakt ROM. NOT_TESTED/NOT_FULLY_TESTED för ej genomförda kontroller. Ingen ny oberoende verifiering eller originalhårdvaru-PASS utan verkligt test. Riskbaserat, undvik upprepade fulla testkampanjer och kosmetisk scope creep. Ingen merge av produktkod, release, PAL, ny mapper eller senare fas utan separat uttryckligt användarbeslut.
