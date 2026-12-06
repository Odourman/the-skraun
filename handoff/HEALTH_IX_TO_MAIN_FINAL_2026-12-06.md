# HEALTH IX → MAIN VII: slutleverans

2026-12-06. DEVELOPER_OBSERVED. HEALTH IX är slutfört inom den riktade timerarbetsordern.

Spelbar kandidat: F6 NTSC, 16384 byte, SHA256 `1ffa2db37d6c579ba9f88244cf9b5dd5fd39651996858e6f3101c28fdb584712`.

- Draft PR114: https://github.com/Odourman/the-skraun/pull/114
- Teknisk rapport: https://github.com/Odourman/the-skraun/blob/experiment/health-ix-riot-timer-repair-20261206/docs/HEALTH_IX_RIOT_TIMER_REPAIR_2026-12-06.md
- Native CI: https://github.com/Odourman/the-skraun/actions/runs/47655495769
- Leveransmapp: https://drive.google.com/drive/folders/1a65sy9GgKyaUN-52Stw9o6LiRUWzVQlV
- ROM: https://drive.google.com/file/d/13EBW4aUIzg-THUBpe1y5sB-7sYy_xq_K/view
- Fem minuters verklig emulatorvideo med ljud: https://drive.google.com/file/d/1aM9VXXmzG2qxf4bB2tadUptZh7Xpv7m5/view

Grundorsaken är den förlorade ursprungliga timerfasen vid INTIM-kvittering och TIM1T0-återstart. Både sound- och Ranger-vägen bevarar nu samma ursprungliga epoch i faslokalt dött M1-pointer-RAM. Inga spelparametrar har ändrats. Normal/resultat/VBLANK-väntan och orb-budgetens underflow behandlas konsekvent.

814 syntetiska RAM-varianter: ofixad T gav49 bildrutor med263 rader, reparationen0. Naturliga matchade replayrutter32400 host-bildrutor:32397 kompletta262 samt tre initiala partiella30. Alla pixlar, händelser och kö-/voice-tillstånd matchar T. TIA-ljudvärden/ordning matchar, huvudsakligen en CPU-cykel tidigare; PCM-skillnaden redovisas exakt. Två kvalificerade observer-A/A och separat syntetiskt fasprov med342 korrekta återstartskompensationer finns. Diagnostikens avsiktligt förlängda bildrutor räknas inte som speltest eller262-bevis.

Pose4968, reaction3456, lifecycle19008frames, M1-standard1536 och HMM1/B3597fall, naturliga verkliga P1-masker, fyra cold starts och RESET/FIRE samt stock Stella633 kompletta262 och Gopher1800 repeat har körts. Kvarstående ärvda visuella begränsningar och testoraklets gamla resultat-PC redovisas i rapporten; inget falskt globalt WCET-/hårdvaru-/produktgodkännande.

## Arkiv och faktisk återläsning

Komplett ZIP:172402545 byte,914 SHA-manifestposter.
SHA256 `7d5d8f3bef3bb9edc4286bed73793daacf183f137bf923480adbf7ff477f8237`.

Drive levererar samma ZIP i två delar:
1. https://drive.google.com/file/d/1GPAedS6D5eDYgCdVoiHPdiNinrp06lTf/view
2. https://drive.google.com/file/d/1G21-X1QsiY3O_Oum7QYDynQqPWQK8kpX/view

Båda delarna är faktiskt hämtade tillbaka. Delhashar, antal byte och sammanfogad ZIP-hash matchar; alla914 interna manifestposter kontrollerades också lokalt. DELIVERY_IDENTITY.json och DRIVE_READBACK.json finns i leveransmappen. REASSEMBLE.md innehåller Linux/macOS/Windows-kommandon. Om ett nedladdningsverktyg lägger till `.bin` efter `.part02`, återställ originalnamnet innan kommandot körs.

Den oförändrade ZIP-filen innehåller hela råfilmen, PCM före/efter, input/RAM/busspår, originalwitness och reparerade kontroller, source/listings/symboler, testresultat och nedladdad verifierad native CI-artefakt. Den ursprungliga stora XIX-leveransen dupliceras inte.

`PREPARE_REPLAY.py` i Drive-mappen, även `scripts/health9/prepare_delivery.py` i PR114, återställer testernas ursprungliga sökvägar från uppackat arkiv till en ny skrivbar testmapp. Det är ett kompletterande bekvämlighetsskript publicerat efter arkivfrysningen. Det har körts mot faktiskt återextraherade arkivfiler och reproducerat både T- och repair-witness262.

Använd aktuell `.github/workflows/health9-native.yml` i PR114 för CI. Kopian `TESTS/health9-native.yml` i det frysta evidensarkivet bevarar första experimentversionen med den dokumenterade felaktiga artifact-sökvägen; den är inte den godkända efterföljande CI-definitionen. CI-artefakten i arkivet är den lyckade körningen.

PR112, G och äldre reserver är oförändrade. Ingen merge, release, mapperändring, PAL, XX eller oberoende Verification har utförts. MAIN kan nu granska den konkreta reparerade spelkandidaten. HEALTH IX STOP.
