# THE SKRAUN – VERIFICATION II → MAIN IX
## FINAL INDEPENDENT TECHNICAL VERIFICATION – XXXV-C (2026-12-13)

**FINAL_VERIFICATION_PASS_WITH_LIMITATIONS**. Enligt [Issue #155](https://github.com/Odourman/the-skraun/issues/155) är detta en **oberoende, read-only** slutrevision av en fryst 6507/TIA-ROM. Ingen ny reproducerbar releaseblockerare har påvisats **i spelbara och tillåtna emulatortillstånd**. Ingen produktändring, PR-merge eller release har utförts. Fullständiga egentestade råspår, ASM/list/sym, körskript, representativ ny gameplayvideo och autentiskt ljud finns i bevispaketet nedan.

### Exakt fryst objekt och självständig build
- XXXV-C, NTSC, F6 4×4096 byte, commit `ac110a92a4784fd055cb3eda517a6ce559695e5b`, ROM **16 384 byte** SHA-256 `533204f6090ecdf2d55092564e9fd737e6a9d7dbb3809ce9dd74e722704f3509`.
- ROM hämtad separat från [Drive](https://drive.google.com/file/d/18UxWCXdFTLq0k8XUxbvlVve-2HRaT5AG/view); exakt fyra ASM-blobbar kontrollerade mot GitHub-committet: bank0 `d2e33ebf65842916028651d814bd4f07aec32f9f`, bank1 `0780c430d1338179081de33d2132ea09c61f499a`, bank2 `4cabebc6c0cbe3dbf7dd49c21d538270f2c15e03`, bank3 `189518d519481378a46c976286045c46d650a6e8`. **Två nya verkliga DASM 2.20.14.1-byggen** byteidentiska mot mål och varandra.
- Skyddad XXXIII-A och diagnos XXXIV-A återbyggda separat. C−A exakt **18 byte i bank2**; övriga tre banker byteidentiska. F6/RESET-vectors och banksegment kontrollerade.
- Sex originalleveransarkiv nedladdade och kontrollerade med ZIP-CRC och **1 839/1 839 interna SHA-256-manifestposter**. Arkivkontrollen är en *källintegritetskontroll*, inte ett oberoende ROM-test.

### Kvalificering
- Godkänd gemensam [ATARI2600 TOOLCHAIN V1](https://drive.google.com/drive/folders/1Kk5e-WePyS9Abz8On0nRBGpcWVuBvh4F), original ZIP SHA-256 `b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b`; alla 50 interna filer verifierade.
- Ny **faktisk `LOCAL_TOOLCHAIN_SMOKE_PASS`**: DASM två identiska test-ROM-byggen; Gopher2600 v0.55.0 1800+1800 replay 1/0; stock Stella6.7.1 verklig X11 FIRE-bildväxling och RGB-orakel. FFmpeg x11grab fungerade utan systeminstallation. Det lokala hostskriptet återger godkända smoke-steg men har inte presenterats som byteidentiskt med originalets GitHub-skript.
- För avancerade tester används separat kvalificerad Stella/libretro observer `82a500026eb13e0c8e5df989b7aaf4b3d252a9b0ccb1bb4b587aa597488d9f9c`. Den är **inte stock Stella**; original ROM-byte ändrades inte.

### Nya timer- och TIA-resultat
- **18 tidigare XXXIV-A-negativa fall**, återkörda av VERIFICATION som **72 färska syntetiska 1-frame-fall** på A/C och vänster/höger: A-vänster **18×263**, C-vänster **18×262**, höger **36×262**; RAM-/rastarkontroll 72/72. XXXV-C hjälpare `F367` översätter timer-epoch och lämnar via `HXLateReturn F762`. De 18 reparerade fallen får **21–22 CPU-cykler marginal**, 30 cykler snabbare än A i testade vägar. Ingen extrapolering till allmän WCET.
- **25 HEALTH X-inputtyper** (W001 12 och W002 13) återkörda i nya systematiska varianter: **576+624=1200 syntetiska testbilder, samtliga262**; min marginal26 (W001) och14 (W002). Äldre old-X/old-player/fullmatriser har inte upprepats fullständigt, utan hålls som developerreferens.
- **Två kvarstående negativa stage7/L3-vittnen**: exakt injicerad tre-aktörsfixture (K1+K2+Ranger simultant) ger första bildrutan **263** på vardera sida i C och A; efterföljande testade rutor262. Detta är ett verkligt **syntetiskt FAIL** som **inte döljs**, men det bryter mot den senare godkända maximigränsen *två upptagna fiendeplatser*. Oberoende åtgärdsfri jämförelse med K2 *eller* Ranger borttagen ger **48/48 lagliga 262-radersbilder**. I **12 000 nya naturliga joystickbilder** observerades högst **2** upptagna platser, **0** med 3. Detta bevisar inte universell onåbarhet om annan RAM-korruption skulle uppstå.
- Nio nya naturliga originalobserverbussfångster: **196 290 råposter**. Normal GRP0 bank3 `F12E/F16B` färgklocka9, normal GRP1 `F18A` färgklocka114–129 med VDELP1, ENAM1 `F172` färgklocka45, PF1 `F137` färgklocka51–54. Sena uppstädnings-/positioneringsskrivningar bedömda mot PC och radfas; inga nya synliga katastrofmisstag men ej uttömmande beamdeadline-matris.

### RAM/stack och levande orb-färg `$F0`
- 6507/RIOT har totalt **128B RAM inkl stack**. Transient färg i `$F0` kan aliaseras av stackadress `$01F0`; ett normalt SP-minimum `$F6` är **inte ett universellt säkerhetsbevis**.
- Oberoende granskning av **85 råbusspår** gav **80 faktiska färg-livsfönster** mellan `STA $F0` vid `F2BB` och sista `LDA $F0` vid `F14A`; **0 skrivningar till `$01F0` under levande fönster, 0 färgmismatch**, lägsta observerade stackskrift `$01F9`. Fönstren täckte 7919–8451 CPU-cykler i testade scener. Alla fyra långa nya naturliga körningar och 12k råtelemetri hade observerad lägsta SP `$F6`. **Full stackmax över alla logiska anropsvägar är INTE formellt bevisad.**

### Minst 60 min ny riktig emulatorgameplay
Fyra självständiga kalla joystickstyrda 60Hz-emuleringar med olika seeds/strategier, *ingen RAM-injektion*: taktisk seed45161 54k frames, aggressiv93281 54k, överlevnad71231 54k, utforskande28457 54k = **216 000 frames = 60 min emulerad speltid**, varav **215 996 fullständiga NTSC262 och fyra separata startup30**, **0 onormala kompletta**. Alla tre målstyrda nådde åtta banor, L1–L3 och många livs-/nivå-/poäng-/banövergångar; randomstyret nådde bara bana1–2. Ingen levande spelarposition i solid geometri eller utanför gräns observerad i tillämpliga frames.
- Ytterligare 12 000 helt nya joystickframes/seed99163 (3m20s) spelade alla8/L1–3, **11 999 fullständiga262 + en startup30**, rå **1 byte input/frame, 128 byte RIOT poststate/frame, 16-bit scanline/frame**, nio äkta busspår, max två occupied enemy seats. Totalt **228 000 nya frames, 227 995 kompletta262**, 5 korta startup30.
- 6 separata äkta 30sek PCM WAV-fångster från real emulator, 31 440Hz stereo, **0 klippta 16bit-samples**, topp högst 26 213; 1 800 nyfångade bildrutor klippta i en **egen ny 60fps H.264 + ljud**-video. Audio/visual enhet från samma native run.

### Orb, halo, mekanik och accepterade begränsningar
- **X30 och X126, Y83**, alla åtta banor, L1→L2 och L2→L3: **7 200 nya riktade syntetiska ROM-fixturer**, **2336 lyckade pickups**, 32/32 exakta centerkontakter, 0 felaktig tillväxt, 0 felaktiga fasta positioner efter växt, **7200/7200 raster262**. Naturliga långtester fångar även verkliga tillväxtperioder/banbesök.
- **Naturlig L3-halo** i bana6, bildrutor2760–2766 60Hz: **höger/vänster/höger/vänster/höger/vänster/höger**, direkta ROM-renderade RGB/bevis. Halvhalo, klippta kanter, HMOVE-remsor, liten K2-synlighetsförsämring och mindre pixelfel är användargodkända presentationsegenskaper, **inte** nya fel.
- Svärd, projektilträffar, score, GameOver/RESET och ljudprioriteringar följs genom naturliga speltillstånd/ljud/inspelning. Utvecklarens historiska enorma kontaktmatriser är *inte* mina egna nya körningar. Fullständiga pixelorakel för alla animerade fiender, samtliga vapen och alla GameOver/RESET-edge cases är **NOT FULLY TESTED**.

### Riskprioritet, releasegräns
1. **R1, villkorad medel:** kvarstående 2×263 på *otillåten injicerad tredubbel fiendeplats*, kontroll 48/48 normal vid två fiender; inte en reproducerad nåbar normal-spel-blockerare.
2. **R2, villkorad medel:** stackalias till `$F0` ej fullständigt formellt bevisad, men 80/80 live-fönster intakta och naturligt SP lägst F6.
3. **R3, låg–medel:** ingen universell 6507-/TIA-beam-WCET-garanti. 227995 nya full262 och riktade negativkörningar är stark verklig emulatorstabilitet, inte fysikmaskinbevis.
4. **R4, accepterad:** halo-halvor/kanter, HMOVE, K2 och små pixelavvikelser. Inte anledning till utvecklingsloop.
5. **R5, NOT TESTED:** fysisk original NTSC Atari2600 eller RetroN77 och *mänsklig* spel-/ljudbedömning; PAL utanför scope. En kort fysisk checklista ligger i fullrapporten.
6. **R6, NOT FULLY TESTED:** global stack-/registerlivstidsbevisning, alla tänkbara exakta vapen-/spritehitboxes och alla kalla/warm-reset-paths. Inget sådant får markeras som PASS utan test.

**Slutligt tekniskt råd:** XXXV-C är en oberoende tekniskt kvalificerad emulator-releasekandidat: **`FINAL_VERIFICATION_PASS_WITH_LIMITATIONS`**. Inga nya verifierade releaseblockerande defekter i **tillåtna naturliga spelförlopp**. MAIN IX beslutar separat om mänsklig acceptans och publicering; ingenting mergeas eller släpps automatiskt.

### Komplett verifieringsleverans
- [Google Drive: fullständigt ZIP](https://drive.google.com/file/d/1nKtb0I-eQvaOZGmEp2DDk-zyIqynzCE8/view?usp=drivesdk), **21 811 197 byte**, SHA-256 `2290f05973c4462b15d9ddcbae79fd5ed3cdb2913b65d06ab9daf7fa7c5ef384`, **396 filer, 395/395 SHA-256-manifestposter, ZIP CRC PASS**. Innehåller separat 17k-teckens svensk rapport, reproduktionsinstruktioner, riskregister, täckning, ROM/ASM, byggloggar, bussspår, replayfixturer, ny naturlig gameplay och faktisk video/PCM.
- Egen GitHub verifieringsgren med denna dokumentation utgår från **exakt fryst commit**, inte moving HEAD. Ingen kodmodifiering.
- **VERIFICATION II STOP** enligt MAIN IX:s order.
