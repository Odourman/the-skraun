# THE SKRAUN – HEALTH XI targeted closure

Disposition: HEALTH_FINAL_INCONCLUSIVE / PR158_HOLD / FREEZE_XXXV_C / NO_PROMOTION. Den avgränsade fortsättningen har utfört nya tester och skapat fördjupade kartor, men hela kärnrevisionen i #157 kan inte betecknas som slutförd. Inga produkt-ASM eller ROM-byte är ändrade. Inte ny oberoende verification.

## Identitet och evidenshierarki
XXXV-C, commit ac110a92a4784fd055cb3eda517a6ce559695e5b; exakt ROM SHA256 533204f6090ecdf2d55092564e9fd737e6a9d7dbb3809ce9dd74e722704f3509, 16384 byte, NTSC F6. Original hämtat på nytt och själv hashat. PR154 draft/unmerged; #156 är avbruten; PR158 draft HOLD. Project Sources 2026-12-14 som anger #156 som aktiv är föråldrade i den punkten; senare uttryckligt användarbeslut och #157 styr. Ingen produktändring, release, PAL eller ny mapper.

Nya RESET-test utfördes i Actions 49632555531, exakt diagnostiskt head 7343f0719d04b9ede4c067004fb6a56b37565b1b, där samma jobb körde godkänd X11-helper och faktiskt SMOKE_PASS. Artefakt SHA256 5ac21fa2ffd1eee5fa6342ea86373b4be583db95b5127f8dead34c07604ca88c. Separat Actions 49632936773, head 04302f04faa8fe0cef811b6a2bccded3dbe848fa, körde samma riktade RESET samt isolerad CPU-analys för best score och pendelgrenar. SHA och de faktiska loggarna kontrollerades. Dessa är HEALTH-observationer, inte ny oberoende verifiering eller originalhårdvara.

## ROM-karta och begränsningar
rom_map_16384.csv har exakt 16384 unika offsets och varje radbyte matchar fryst ROM; 10619 direkt visade assemblerlistningsbyte jämfördes och 0 skiljde, inga klassificeringsöverlapp noterades. Resterande bytes i långa dc/ds-grupper och strukturella luckor har klassificerats med listingens deklarationer, inte individuellt avkodats som instruktioner. NMI-/IRQ-vektorfält är reserverade även om 6507 saknar dessa externa interrupt-ingångar.

| Bank | Instruktionsbyte | Deklarerade data | DS-allokering | Strukturell lucka/okänd FF | Hotspots | Vektorfält |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 3440 | 301 | 8 | 337 | 4 | 6 |
| 1 | 1111 | 822 | 0 | 2153 | 4 | 6 |
| 2 | 2666 | 1234 | 16 | 170 | 4 | 6 |
| 3 | 1874 | 1560 | 593 | 59 | 4 | 6 |

Alla strukturella luckor innehåller FF, men FF i sig är inte bevis för disponibel plats. Längsta sammanhängande strukturella luckor: bank0 $FB13–$FBFF, 237 byte; bank1 $FBEA–$FFE7, 1022 byte; bank2 $FA1A–$FA3F, 38 byte; bank3 $FFEA–$FFF2, 9 byte. Samtliga luckor finns i maskinläsbar lucklista. Indirekta/indexerade tabelläsningar, bankövergångar, skydd och adresstiming är inte fullständigt motbevisade. **Ingen lucka certifieras som fritt användbar.** DS kan vara funktionell tabell och är därför inte räknad som ledig.

## RAM, kontrollflöde, stack och ägarövergångar
ram_128_opcode_map.csv redovisar alla 128 fysiska bytes med exakta direkta instruktionssiter och konservativa möjliga index-/indirekt-/stackreferenser; ram_opcode_instructions.csv listar 1811 sådana instruktionssiter från de faktiska maskinkodsbyte som identifierats i listingarna. Index 0..255 och indirekta mål är medvetna överapproximationer: en möjlig träff är inte en bevisat nåbar läsning eller skrivning. Tidigare symbolinventering ingår. Fullständig variabellivslängd, avgränsning av alla X/Y-register, indirekta pekare, faser och alternativ stackbalans är **inte färdig**.

control_flow_ownership.md beskriver kontrollerade F6-vägar för gameplay, fiende-AI, P1-planering, HUD, HXLateReturn och resultatvägen med faktiskt följande bankbyte. Den dokumenterar Reset, initiering, reserver, riddar-/Ranger-död, away och return samt det lokala tvåplatsvillkoret. ownership_possible_writers.csv listar direkta och konservativt möjliga skrivare av $D5/$DC/$E3. Det finns 68 möjliga icke-stackade indexerade/indirekta skrivarplatser per byte vid oinskränkt index; de är inte allihop bevisat nåbara. Med stack inkluderad finns fler potentiella alias. Ingen global induktionsbevisning för tvåplatsinvarianten påstås.

$F0 skrivs i bank3 $F2BB och läses i rendering vid $F14A. Den tidigare FF-ingångsvillkorade granskningen har högst sju samtidigt staplade byte på granskad planner-väg, men globalt ingångs-SP och alla alternativa vägar är inte bevisade. Tidigare 80 arkiverade och 11 nya naturliga stickprovsfönster hade 0 observerade konflikter; fem tidigare natural-busfiler var tomma. Nya riktade RESET-fall nedan ger inte global bevisning.

## Nya riktade maskinfall
Samtliga körningar använder fryst hashkontrollerad ROM, tidigare observer med separat tidigare kvalificering, kontrollinput och verifierad naturlig checkpoint. Checkpoints 80/204/330 jämfördes med arkiverat RAM/raster fram till vald bildruta. START är libretro-konsolens RESET; ingen speltillståndsinjektion användes. Ett fall per kategori är begränsad evidens, inte uttömmande bevis.

| Tillstånd före RESET | Input och verkligt utfall | Raster och gräns |
|---|---|---|
| Aktivt spel, L2, aktiv pil, 200 poäng | Från natural frame204; RESET 6 frames, släpp, ny FIRE. Bana1/L1, pil/halo/score noll; väntar vid FIRE tills nytt tryck. Best-bytes efter reset representerade 200. | Samtliga 20 efterföljande testframes 262. En kontrollstyrd gren. |
| Aktiv L1-halo | Frame80, RESET hålls/släpps, ny FIRE. Halo noll och ny FIRE krävdes. | 20 frames 262. En gren. |
| Banpaus | Frame330 med StagePause=60, RESET hålls/släpps. Ny bana1/L1, paus noll, best-bytes motsvarade tidigare 650 poäng, färsk FIRE krävs. | 20 frames 262. En gren, inte RESET på varje övergångscykel. |
| FIRE hålls genom RESET | Frame80, RESET + FIRE hålls, därefter släpps RESET medan FIRE fortsätter, FIRE släpps, ny FIRE. Automatisk start uteblev medan knappen hölls; färsk FIRE startade. | 20 frames 262. En gren. |
| Dödsanimation | Frame204 följt av passivt styrningsfritt spel; faktisk död nåddes efter 135 frames. RESET och ny FIRE fungerade, score nollades och best-bytes representerade 200. | 20 frames 262. Endast en dödsfas och ett seed. |
| Resultatskärm | Samma checkpoint följd av passivt spel; resultat nåddes efter 151 frames. RESET och ny FIRE fungerade, best-bytes representerade 200. | 20 frames 262. Kontrollen avser ett tillfälle; andra Game Over- och FIRE-kombinationer återstår. |

De råa input-/128-byte-RAM-/rasterposterna och passivt sökband finns i reset-first-ci.zip. Färsk FIRE-kantens förväntningar testades från statusbyte; vi hävdar inte fullständigt ljudregister-/grafikbevis vid RESET. Namnet gameplay i den allra första körningen råkade ha aktiv halo; slutresultaten ovan bygger på senare gameplay_arrow med aktiv pil.

## Händelsestyrda busspår, bild och ljud

Efter ett korrigerat testhölje körde Actions 49635267168, commit dbb4ba7a6640ffba009ea689cc08fccb8be5d899, på kvalificerad host 10 särskilt valda naturliga kontrollbandsbilder: L1→L2 vid frame96, två aktörer/pil204, svärds-/pilmarkör205, halostart med pil206, L2-halo/pil207, banpaus330, banbyte390, L2→L3 vid442, nivåskada542 samt L3-halo/pil1483. Samtliga 10 rapporterade 262 rasterlinjer. Actions-artefakten l3-event-ci.zip har SHA256 235704dc08e9a7d464912a9f5fad121d747ca64fe1c8208bd9251cc39f10283c och har CRC-kontrollerats. För L3-fallet fanns före körning L3, halo=12, aktiv pil och två icke-noll ägarbytes; efter körning halo=11, pil kvar och samma två ägare. Samtliga 10 nya F0-fönster hade 0 skrivkonflikter, lägsta observerade stackskrivning inom fönstret var $01F9. På frame206 fanns halo i post-state men inte pre-state: detta är en halostart, inte bevis att hela fysiska bildrutan redan renderade halo. Både pre/post-RAM sparades. Frame390 hade inga AUDV0/AUDV1-skrivningar i den bildrutan; detta ensamt bevisar varken förlorat eller korrekt ljud.

En avgränsad faktisk TIA-ordningskontroll jämförde bank3:s GRP1-skrivningar vid $F18A med föregående GRP0 vid $F16B och nästa GRP0. I var och en av de 10 råspårade bildrutorna följdes 92 sådana par, totalt 920: GRP1 skrevs 35–41 CPU-cykler efter linjens GRP0 och 29–41 cykler före nästa GRP0. Det stöder den utvalda VDEL-överföringsordningen på dessa par. I den faktiska FastBudget-vägen lästes INTIM=8 på frame204, 16 på205, 17 på206 och 9 på L3-fallet1483; de övriga utvalda bildrutorna hade ingen sådan F6A6/F6AB-avläsning. Dessa timervärden är punktobservationer, inte jämförbar generell cykelmarginal. GRP1-skrivningar från andra PC-adresser är inte kvalificerade av kontrollen. Absolut beam-origin/övriga TIA-deadlines, alla multiplexövergångar och universell timing är INTE bevisade. Timerläsningar, exakta cykelvärden, TIA-skrivningar och F0-data finns i l3_event_analysis.json, råbusspåren och beam_l3_gap.json. 38 faktiska observerframes runt valda händelser (160×228, 32-bitars rådata) och 778140 stereosamples PCM (31440 Hz, topp 26213, 0 klippta samples) finns i Actions-arkivet; dessa är inte en fullständig visuell eller auditiv acceptans.

Den första instrumenterade event-körningen dog med exit139 eftersom scriptet ersatte Python-referensen `video` till libretro-callbacken med en filreferens. Faulthandler pekade på efterföljande `retro_run`. Callbackreferensen skyddades genom att inspelningsfilen fick eget namn, varefter samma typ av målspår kördes. Det var ett observerhöljesfel, inte bevisat spelfel. Misslyckad körning och loggutdrag bevaras.

## Poäng och progression
RecordBest-maskinkoden i bank2 $FA40–$FA70 kördes i py65 NMOS 6502: 10154 syntetiska BCD- och prompt/attack/tillståndsfall, 131115 instruktioner, 0 differenser mot max-/no-update-oraklet. RESET-proven ovan kompletterar med tre faktiskt observerade score→best-situationer. Isolerad CPU-test kör inte Atari-bussen och bevisar inte alla samtidiga award/damage-vägar.

NextStage $F22F–$F260 kördes i samma CPU-emulator i 48 syntetiska giltiga stage/direction/tier-fall med 0 avvikelser mot källans pendelregel. **Ändpunkterna upprepas:** exempelvis 8→8→7 och 1→1→2; vid 1-vändning justeras tier enligt fryst kod. Detta är ett faktiskt implementerat beteende, inte en utfästelse att det uttryckligen har godkänts separat. Den tidigare controller-replayen observerade fram till bana8 och tillbaka mot bana1. Vägen efter 1-vändning är här isolerad CPU-evidens, inte en ny naturlig helomgång.

## Sammanhängande täckningsmatris

| Ursprunglig kategori | Status | Evidens och återstående gräns |
|---|---|---|
| Auktoritet/ROM/byggbarhet | PASS, avgränsat | Hash, exakt källcommit och native dubbelbygge verifierade; ingen release. |
| Verktyg/instrumentering | LIMITED | SMOKE_PASS på uppgivet jobb; observer jämförd mot tidigare state/raster/RGB/PCM-referens, inte allmän icke-perturbation. |
| Full statisk 4-bank/CFG | LIMITED | Listingbyte och prioriterade bankvägar kartlagda; full CFG, indirekta mål och alla alternativa returer kvar. |
| 16 KiB ROM-karta | LIMITED | Alla bytes klassificerade med verifierad offset och strukturella luckor; inga luckor är certifierade fritt användbara. |
| 128-byte RAM/livslängd | LIMITED | Samtliga bytes och direkt/konservativa opcode-referenser kartlagda; full faslivslängd och nåbara indexvärden återstår. |
| Stack/F0 | LIMITED | Villkorad källanalys, tidigare och nya stickprov; ej universell övre stackgräns. |
| Tvåplatsmodell | LIMITED | Källövergångstabell, lokalt kapacitetsvillkor och tidigare 12000 snapshots; full induktion och samtliga interframe-skrivningar ej bevisade. |
| CPU/RIOT/TIA och beam | LIMITED | Tidigare 18 reparerade vittnen, stock 633 kompletta262 och riktade RESET-raster; inga generella beamdeadlines eller universell WCET. |
| Spelarrörelse/magi/strid | LIMITED | Tidigare kvalificerade resultat och ett fåtal naturliga forks; samtliga kombinationer, svärdets exakta synlighet samt simultaneous damage/kill ej fullständigt kontrollerat. |
| Ranger/pil och två aktörer | LIMITED | Återanvänd tidigare referens samt ny RESET med aktiv pil; inga fullständiga escape-/return-/kantkombinationer. |
| Orb/tillväxt | LIMITED | Tidigare 7200 syntetiska fall och naturlig replay; nya RESET-kontroller under aktiv halo/pil. Samtidig skada/kill/tillväxt ej uttömmande. |
| Progression/poäng/best | LIMITED | 200000 tidigare CPU-scorefall, 10154 nya RecordBest-fall, 48 branchfall, tre naturliga reset/best-observationer; inte alla award/damage-race eller naturlig återvändning 1→2. |
| RESET/Game Over/FIRE | LIMITED | Sex riktade kontrollstyrda forks med RESET-håll/släpp och färsk FIRE, inklusive naturligt nådd död och resultat; enstaka lägen, inte alla cykelgränser eller ljudkanaler. |
| Softlocks/långtid | LIMITED | Tidigare fyra 54000-frame kontroller samt 12000 telemetri, inte en ny bred kampanj; frånvaro av softlock ej bevisad. |
| Grafik och ljud | LIMITED | Tidigare 120 konsekutiva observerframes, 30 s PCM och exakt överlapp; mänsklig lyssning och TIA-deadline vid alla attackhändelser återstår. |
| Testorakel/negativa kontroller | LIMITED | Byggfel och vissa orakelkontroller gjorda, men reset-harness rapporterar observationer och inte full independent observerjämförelse. |
| Städning | LIMITED | Ingen produktändring. HX11-001 åtgärdsförslag kvar som PR158 HOLD på grund av verifierad check/use-risk. |
| Originalhårdvara/mänsklig acceptans | NOT_TESTED | Ingen konsol, cartridge/TV eller mänsklig spel-/ljudbedömning; separat protokoll bifogat. |
| Releaseberedskap | NOT_TESTED | Ingen säkerställd full inventering av licenser, krediter, manual eller användaracceptans. Ingen release. |

## Risker och slutrekommendation
1. Obevisad global tvåplats-, stack/F0- och beamdeadlineintegritet: inga nya naturliga fel bevisade, men återstående vägar kan inte avskrivas. Historiska artificiella treplats/263-radersfall bevaras som otillåtna syntetiska negativa vittnen.
2. HX11-001 är ett verkligt verktygs-/proveniensproblem; PR158:s kontroll/läsningsrace kvarstår. Ingen bevisad gameplaykorruption eller grön CI vid fel.
3. Pendeländpunkter upprepas enligt kod. Det kan vara avsiktligt; detta uppdrag har inte verifierat separat användargodkännande för dubbla besök och klassificerar därför inte beteendet som nytt produktfel.
4. Fysisk originalhårdvara, mänsklig acceptans och full licens-/kreditinventering saknas. Git-trädet vid fryst commit innehöll ingen filväg med LICENSE, COPYING, NOTICE eller CREDITS; detta fastställer inte rättighetsläget och inkluderar inte en full granskning av arkiv och tredjepartsdelar.

Arbetsbudgeten för natural RESET-sökningen var max 12000 passiva frames efter checkpoint per död/resultat; båda nåddes efter 135 respektive 151 frames. Inga breda repriser eller de 200000 gamla scorefallen upprepades. Ett försök att utöka RESET-höljet med samtidig busspårning gav C-observerns exit139; det misslyckade försöket arkiveras som harness-fel, inte speldefekt. De tio händelsestyrda spåren och deras uttryckliga begränsningar redovisas ovan.

Rekommendation: bevara XXXV-C oförändrad, PR158 kvar på HOLD. Ingen grund finns för HEALTH_FINAL_PASS eller HEALTH_FINAL_PASS_WITH_LIMITATIONS eftersom komplett RAM-livslängd/CFG, kapacitetsinduktion och efterfrågad timing-/samtidighetsrevision kvarstår. MAIN avgör fortsatt arbete och produktbeslut.
