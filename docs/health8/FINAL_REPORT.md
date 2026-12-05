# THE SKRAUN · HEALTH VIII till MAIN VII
## Slutleverans inom testad domän
2026-12-05

Disposition **HEALTH_VIII_TECHNICAL_IMPROVEMENT_CANDIDATE**, avgränsad till beteendebevarande ROM-återvinning och redovisade tekniska prov. Ny kandidat frigör **50 användbara byte i bank0**. CPU- och RAM-vinst är **0**. D2 är fortsatt MAIN:s primära mänskliga speltestbas tills MAIN väljer annat.

Kandidatens ROM SHA-256 är `427f419a401e5bc86b9edc94bf344fed5ae3f52526450608b1525a41aecd3b1a`, exakt 16384 byte, standard F6 utan extra RAM, NTSC. Källcommit **99c13cf70bbdc5ae6d12abc5fea435f96e5bec7f**. Native CI-workflow tillkom i **774a85502bbf7db46b04c345893d9d430111e6bd**. Fryst D2 är eaf6fb5aaf1d456494774dfeb1d5012094076fc4, SHA-256 c581d691c2fd5c2f184b5ace6b402943d297295ec7f78d14cba7d57704149cac. MAIN:s uttryckliga fortsättningsorder godkände självständig sprint. Ingen ändring av skyddade referenser eller produktbeslut.

[Analysgren](https://github.com/Odourman/the-skraun/tree/experiment/health-viii-technical-closure-20261205) · [Fryst D2](https://github.com/Odourman/the-skraun/pull/104) · [Godkänd native CI](https://github.com/Odourman/the-skraun/actions/runs/47522384438) · [MAIN:s intagsbeslut](https://github.com/Odourman/the-skraun/issues/103#issuecomment-7434238145)

## 1. Vald ändring och förkastade spår

| Fynd | Åtgärd | Verkligt resultat |
|---|---|---|
| H8-001, PairNeutralFacing, bank0 $FC1F–$FC41 | Avlägsna föråldrad kontroll för likfärgade kopior, behåll InitializeAim på $FC42 | 35 byte återvinns |
| H8-003, PairSampleY, bank0 $F680–$F68E | Avlägsna föråldrad jämförelse av de två P1-radursprungen, behåll KnightRestDispatch på $F690 | Ytterligare 15 byte återvinns |
| H8-004, anrop ExactNeutralPair i ChooseLiveP1 | Experiment med inline LDY/STY sparar nominellt 12 cykler per levande P1-val | **FÖRKASTAT**. Ljudkön behandlas annorlunda i gränsfall |
| H8-002, pilens nollguard | Kontrollera verkliga D2-bytes och bevara dem | $F8EB–$F93F noll, $F940=$02. Ingen ändring |

Binärdiffen för vald ROM är exakt bank0-offset $0680–$068E och $0C1F–$0C41. Banker1/2/3 är byteidentiska mot D2. Alla aktiva kodadresser är bevarade. Inga nya RAM-variabler, stackpushar, bankväxlingar, TIA-skrivningar eller spelregler infördes.

Båda borttagna rutinerna saknar referenser efter D2:s tidigare avstängning av likfärgade NUSIZ-kopior. Fallthrough stoppas av föregående retur, följande kod förankras med ORG. Bank0 innehåller inga indirekta ROM-läsinstruktioner eller indirekta JMP. Samtliga 46 absolut adresserade läsinstruktionsintervall kontrollerades konservativt, med hela 0–255 för X/Y-index. Inget överlappar återvunna områden. En överapproximerad F6-kontrollflödesanalys från fyra resetentries hittade inga instruktioner i områdena. Dynamisk buscoverage läste heller inga bytes där i den detaljerade 180-bildrutorsserien. Statiska och dynamiska bevis kompletterar varandra. Den återvunna kapaciteten ska hållas explicit reserverad vid framtida användning.

12-cykelsvarianten hade identiska 8000 bilder och input, men skiljde i ljudrelaterade RAM-byte $EE i21 och $BF i2 bildrutor, plus väntade gamla returbytes på stacken. PCM blev annorlunda. Det är en verklig koppling mellan minskat CPU-arbete och BudgetedSound, och motiverar valet att behålla nuvarande ljudfas. Det andra försöket att dessutom stryka det då oanropade ExactNeutralPair ligger i det förkastade materialet. Ingen ljudmässig förbättring påstås.

## 2. Verktyg och observatör

Gemensamma ATARI2600 TOOLCHAIN V1 återanvändes från hashkontrollerat arkiv b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b. Lokala DASM2.20.14.1, stock Stella6.7.1, Gopher0.55.0, Python/NumPy, FFmpeg/FFprobe användes. Två rena basbyggen och upprepat kandidatbygge gav rätt identiteter. Ny Actions-körning byggde kandidaten två gånger och kontrollerade hela 50-byte-diffen samt stock Stellas ursprungliga 633-frame-orakel.

Libretro-referens och läsande observatör byggdes båda från Stella7.0 commit **d55b1aec0d067a4c901a6dcdf81cb8f579685659**. Stock SHA aceba14009e9fd84d646871e9fc0a46640ef63e3d9e873bc6c39dce33d759f85. Slutlig observatör SHA 82a500026eb13e0c8e5df989b7aaf4b3d252a9b0ccb1bb4b587aa597488d9f9c. Patch, extra header, byggloggar och frontend ingår. Observatören loggar ordinarie läsningar och skrivningar efter verkliga bussoperationer, instruktionsstart, bank, SP och TIA efter updateEmulation. Den gör inga extra emulerade minnesläsningar. Kallstartfunktionen väljer fysisk bank och resetar CPU uttryckligt. Fixtures skrivs enbart när ett namngivet fixture-JSON anges.

A/A kvalificerades på900 mottagna bildrutor från legitim start, med exakt identiska fulla128 RAM-byte vid varje frontendgräns, all mottagen libretro-input, fulla råa bildrutor och PCM. Instrumenteringens senare kallstart-/scanlineexports kvalificerades på samma900-bildrutsreferens. Ett tidigt observatörsförsök hade exporter dolda av link.T och saknade bus.bin. Frontenden ändrades till fail-closed kontroll av exporter, och de verkligt instrumenterade kvalificeringsserierna kördes om. Frånvarande instrumenteringsutdata används aldrig som produktbevis.

## 3. Faktiska före/efter-prov

| Prov | Omfattning | Utfall |
|---|---|---|
| Stock Stella6.7.1, ursprunglig stage2/L3-scriptserie |633 fulla bildrutor vardera på D2 och35-bytecheckpoint |262 linjer, samma VSYNC-position |
| D2 mot35-bytecheckpoint, samma historiska input |7200 bildrutor vardera |Hela RAM, framebuffer och PCM exakt lika |
| D2 mot vald50-byte-ROM, samma historiska input |8000 bildrutor vardera |RAM, input, framebuffer och PCM exakt lika |
| Vald ROM med slutlig scanlineobservatör |8000 bildrutor |7999 kompletta262 + en30-linjers uppstartsdel |
|14 riktade återställningar av provtillstånd |1000 bildrutor per ROM |999 kompletta262 + en30-linjers uppstartsdel; RAM/bild/input/PCM exakt lika |
| RESET under halo L1/L2/L3 och död |440 bildrutor per ROM, fyra RESET-tryck |439 kompletta262 + uppstartsdel; exakt RAM/bild/input/PCM |
| Fyra fysiska cold-startbankar |240 bildrutor per bank på vald ROM |239 kompletta262 per bank + en30-linjers uppstartsdel |
| Gopher0.55.0 |600 vald ROM,600 bas repeatability |Båda passerade. Gemensam regressdatabas innehöll även tidigare separat toolchainsmoke |
| Actions47522384438 |Double build,50-byte-diff, stock Stella633 |Samtliga steg SUCCESS |

Naturlig återspelning nådde bana7 och alla tre nivåer. Den aktuella8000-serien har7681 bildrutor med Lives>0. Det är cirka128 sekunder, med en initial del före full spelinitiering. Efter sista livsförlusten följer resultatvy. Video demonstrerar20 sekunder från hostframe3600, med verklig L3-uppgradering i den perioden och direkt motsvarande emulator-PCM. Inget nytt mänskligt speltest utfördes.

14 tillståndsprov återställer112 bytes $80–$EF ur samma native basbana. De inkluderar förekommande stage/levelkombinationer, injury, knightcorpse, rangercorpse och en syntetisk bana7→8-övergång med StagePause1. Stack lämnas intakt. Proven är uttryckligen syntetiska i sin körningssekvens. Källbildrutorna och varje ändrat byte finns i fixture-register.json. Bana8 har därför diagnostisk täckning. Ingen ny naturlig bana8-prestation påstås.

## 4. CPU, raster och TIA

Den detaljerade native serien omfattar **3898628 bus-/instruktionshändelser** och **948076 instruktionsstarter** över180 hostframes. Dess bus.bin är byteidentisk för D2 och den valda kandidaten i det matchade provet. Instruktionshistogram finns dessutom för hela8000-bildrutsförloppet. Kostnader inkluderar verkliga WSYNC-stalls och ska inte förväxlas med nyttigt spelarbete.

| Mätning i detaljerad serie | Observerat |
|---|---:|
| Första ankomst till BlankWait efter TIM64T43 |Max2052 CPU-cykler, frame81 |
| Första ankomst till OverScanWait efter TIM64T34 |Max1959 CPU-cykler, frame125 |
| Nominellt återstående till43×64 vid BlankWait |700 cykler i just maxprovet |
| Nominellt återstående till34×64 vid OverScanWait |217 cykler i just maxprovet |
| Kompletta VSYNC-perioder |19912 CPU-cykler =262×76 |
| Första uppstartens avvikande period |Separat i rådata, ingen aktiv rasteravvikelse |
| F6-hotspotläsningar |2035 |
| Fysisk stackskrivning i omfattade prov |Lägst $01F6 |

Fasmaxima kommer från olika verkliga bildrutor och adderas aldrig som en bevisad worst-case-frame. Nominell timermarginal är en referens till timerkanten, inte en komplett garantimarginal till varje beamdeadline. Ingen THE CABIN-budget används.

Profilen pekar ut bank0:s KnightChase, aktörernas rörelse/kollisionsarbete och ChooseLiveP1, bank2:s P1-planering/kontakt och bank1:s HUD som relevanta arbetsområden. Bank3:s största summerade tider domineras av rasterloopar och WSYNC. Symbolblockens delkostnader i CSV är exklusiva adressblock, inte självständiga rutinmaxima. Upprepade bankbyten, tabelluppslag och de två aktörernas anrop måste jämföras inom samma verkliga uppdatering före en senare CPU-optimering. 12-cykelsmotprovet visade att även en liten anropsförkortning kan flytta ljuddeferbeslutet.

BudgetedSound använder TIMINT bit7 separat från INTIM, trösklar6 och35 och vid behov TIM1T0. RangerCheckTimer använder7/12/35. BlankWait och ResultWait använder BIT före INTIM; OverScanWait har sin avsiktliga post-underflow-väntväg. I de redovisade första wait-pollmaxima var TIMINT0. Timeout i avsiktlig väntloop ska inte rapporteras som otillåten speltidsunderflow. Kommentaren om33 i närheten av nuvarande34-laddning gav ingen kausal felreproduktion och ledde till ingen patch.

TIA-rapporten innehåller verkliga färgklockehistogram för PF0/1/2, GRP0/1, ENAM1, RESP0/1, HMOVE, COLUP1 och NUSIZ1. Vald kandidat ändrar varken dessa bussoperationer i den matchade detaljserien eller några bilder i8000-serien. Ingen ny universell tabell över alla maskberoende beamdeadlines producerades. Sena eller otäckta specialvägar är därför en uttrycklig begränsning, även när de färska fulla frameperioderna är262.

## 5. RAM, stack och F6

ram-symbol-map.csv täcker samtliga128 adresser $80–$FF med alla deklarerade alias från fyra aktuella källor. ram-bus-coverage.csv innehåller faktiska läs-/skrivräknare och bankägare i den detaljerade serien. Det är åtkomstcoverage, inte ett formellt livslängdsbevis för alla otestade state.

- $80/$81/$82 är position och nivå. $86 packar gait, FIRE- och RESET-latch. De lagras över fasgräns.
- $85/$BF är ljudrequests och $EE/$EF voice state. De är faktiskt känsliga för tidig eller uppskjuten ljudservice enligt det förkastade CPU-motprovet.
- $9E/$9F/$A0 är aktiv halo, cast-/slotbits och renderad kontaktsnapshot. De får inte ersättas med ett nytt generellt scratchalias.
- $D0–$DD är två knightrecords och $DE–$E3 Ranger. Signbit för corpse och KRest:s entry/recoilfält är levande kontrakt.
- $E4–$E7 styr val/reserv. Kontakt- och geometrimailboxes återanvänds i $E8–$EB. Render-/world-/voicearbete i $EC–$EF kräver fasägarskap.
- Stacken ligger i RIOT:s speglade $0100-sida. Faktiska pushes nådde som lägst $01F6, vilket innebär10 använda byte från $01FF. Exponerad SP vid instruktionsstart nådde $F5. Skillnaden mellan SP och sista skrivna adress är avsiktligt redovisad.
- Återanvänd CFG-enumerator från projektet följde21962 tillstånd och beräknade en konservativ12-byteväg, men stannade vid ett PLA-fall där dess strukturella JSR/PHA-modell är otillräcklig. Detta är **INCONCLUSIVE som global stackmodell**, ingen reproducerad ROM-stackbugg. Inget RAM återvinns ur stackreserven.

Fyra riktiga cold-startbankar provades med CPU-reset efter bankval. F6-hopp och banknummer ingår i busspåret. Ingen ny minneslayout eller bankgateway infördes. De historiska riskerna med nästa opcode efter hotspot motiverar bevarade adresser och riktade startprov. Ingen stack-/alias-/bankreturkorruption reproducerades i de genomförda proven.

## 6. Combat, pil, animation, synlighet och ljud

**Halo/contact.** Aktuella binärtabellers indexgränser kontrollerades. L1 använder0–38, L2 använder39–91 och L3:s båda faser92–233. Unionen är exakt234 index. Speglad L3-fas och Y-bias kommer från fryst källa. Ingen ny tabell eller attackstyrka infördes. Fulla RAM-/pixel-/PCM-diffar täcker den naturliga rörelsebanans faktiska kontakter och återställda prov. Ett nytt oberoende fysiskt pixelhit-orakel över alla rörliga poser och transparenta hål har inte kvalificerats. Fördelningen mellan tillåten envelope och exakt mask är fortsatt ett design-/kvalificeringsämne.

**Pil.** Guardens verkliga bytes är skyddade. M1 är byte- och bildidentisk i matchade serier. D2:s tidigare1536 M1-fixtures räknas som utvecklarens historiska bevis, inte nya HEALTH VIII-fall. Ingen generell ny komponenträknare eller separat nytt PR102-negativt pixelprov genomfördes. En ändrad pilväg skulle kräva det före integration; vald patch når ingen läsare till guard eller aktiv pilkod.

**Lifecycle.** Källan sätter knight till$8C, räknar ned till$80, rensar slot och gör award. Ranger sätter signbit ochRCool12, rensas och gör award vid noll. Syntetiska corpore-/deathprov och faktiska naturliga dödar är före/efter-identiska, liksom score och reservdata. Inga nya dubbelaward eller corpseskador observerades. Det är bevarad funktion i täckt domän, inte en uttömmande bevisning av alla samtidiga döds-/orb-/levelhändelser.

**Synlighet.** Den logiska primärvalsmätningen har5805/2791/4481 levande slotprov för K1/K2/R, med2980/1617/2366 primärval. Längsta lucka i just primärvalet är11/1/1. Sekundära P1-band, entry-state och fassampling gör att detta **inte** är ett fysiskt osynlighetsmått. Den kan inte användas för att anklaga schedulern för11 tomma bildrutor. Ingen policy-/AI-/NUSIZ-förändring gjordes. Före/efter-rawbilder är identiska.

**Ljud och HUD.** Vald kandidat har bitidentisk PCM och fulla bilder i8000-framejämförelsen och i båda riktade serierna. Det bevarar de faktiska HUD-glyfer och ljudhändelser som förekommer där. Samtidig global ljudprioritet och alla scorecarrykombinationer är inte nytt uttömmande testade. CPU-försöket med ändrad köservice ligger kvar som negativt resultat. Den valda ROM:en bevarar snabb rörelse, åtta riktningar, kartor, aura, fiendeantal, attackcadens, artwork, rekordbeteende och ljud i de matchade proven.

## 7. MAIN-beslut och kvarstående gränser

Den spelbara HEALTH-kandidaten motiveras av50 byte faktiskt återvunnen kapacitet med stark, exakt regressionsjämförelse. Ingen ny faktisk spelbugg har reproducerats som kräver ytterligare produktreparation. Det vore missvisande att kalla hela motorn globalt felbevisad. CPU-vinst, nya RAM-byte och större timingmarginal är0 för vald revision.

MAIN kan låta D2 ligga kvar som användarens speltestbas och hålla HEALTH-kandidaten som teknisk reserv för granskning. Om kandidaten väljs senare är en avgränsad oberoende deltakontroll av exakt återvunna intervall och bevarade bytes rimlig. Detta uppdrag öppnar ingen ny Verificationchatt och ändrar ingen mänsklig acceptansgrind.

Återstående större bevisgränser gäller global WCET, komplett maskbaserad TIA-deadlinekatalog, full statisk stack/livslängdsmodell, fysikbaserat allposes-contact-orakel och fysisk hårdvara/mänsklig upplevelse. Dessa redovisas som INCONCLUSIVE eller NOT_TESTED. Den genomförda sprinten prioriterar återvinningspatchens faktiska risker och avslutas med fryst kandidat och reproducerbart material.
