# THE SKRAUN — HEALTH V till MAIN VI

Fryst PR81, commit 57793d6e4acc8385f6b7eb6b6d36914611ffe76a, F6 NTSC, 16 384 byte. Kontroll-ROM SHA-256 1acd9669722eaccf714266d09b72195da9e2dbf77cd1637945e4ad66db6c4531. Filer och CI för originalet matchar Drive-paket och fryst commit. Kontroll och kandidat byggs med oförändrade bankadresser.

## För MAIN att välja

Prioritera bank 2-patchen om utvecklaren behöver ROM för en avgränsad rutin. Den tar bort två gamla prototypfamiljer som ligger efter avslutad aktiv kontrollström: ensamsprite-riddarens AI/svärdtest och den gamla sekventiella Ranger-vägen med sitt privata LaunchArrow. Den aktiva bank0-riddaren, bank0 SpawnArrow, bank2 ApplySwordDamage, bank2 UpdateArrow samt den nuvarande knockbackrutinen finns kvar på exakta adresser. Bank 3-patchen är mindre och gränsar till renderområdet. Flytta över den separat först efter att aktuell branch kontrollerats för återanvändning av samma hål.

| Bank | Kandidatens nya fria adressintervall | Sammanhängande per intervall |
|---|---|---|
| 0 | Inget | 0 byte |
| 1 | Inget | 0 byte |
| 2 | $F2AF–$F379 och $F480–$F518 | 203 + 153 byte |
| 3 | $F9A0–$F9B1 | 18 byte |

**Summa 374 byte användbar plats, varav 203 byte är största enskilda område.** ROM-formatet förblir 16 KiB. Placera ny kod inom respektive ORG-intervall och kontrollera att minsta nytt hopp inte flyttar levande kod eller tabeller. Bank 2:s stora områden är lämpliga för teknik utanför visible, inklusive framtida knockbackhjälpare, med separat kontroll av bankbyte och timer. Nära bank 3:s $F9A0 måste nya läsningar i ArrowRowPtr/WorldPFIndex prövas på nytt om pilgränserna ändras.

**Ingen RAM eller CPU frigjord i den här patchen.** Noll ändrade exekverade instruktioner är en egenskap i källmodellen. Den ger 0 direkt cykeldelta i VBLANK, visible och overscan på matchande tillstånd. Behandla gränser för live-path timing som separata från ROM-vinsten. Grön build eller totalrader kan inte användas för att hävda bättre flimmer. B2-maskerna och den aktiva väljaren lämnades byteexakta.

## Räckbarhet och bytes

- Från alla fyra resetvektorer följer CFG-modellen båda villkorsvägarna, JSR/RTS, litterala F6-hotspotbyten samt PHA/PLA. 18 543 överapproximerade tillstånd, noll instruktioner i de tre föreslagna intervallen. Samma modell på kandidat och kontroll. IRQ/NMI och fysiska bussavvikelser ligger utanför modellen. Några indirekta programhopp påträffades inte.
- Bank 2:s privata anrop i de två gamla grupperna saknar externa symbolanrop i livevägarna. Anropsmottagarna för aktiv skada, sikt och pil lämnas kvar där refererade. Kontrollen innehåller data i bank 2 före $F480 och aktiva data efter $F519. ORG avgränsar nya hål utan flytt av livekod.
- I bank 3 är gamla PositionMissile0 oanropad. M1-pilens Y-gate i UpdateArrow använder 6..175 och dess seed går från $F8E8+ceil(Y/2) till maximalt $F940. Index är högst 93 så data når högst $F99D och 0-vakten till $F99F behålls. Ranger SpawnArrow går via aktiv bank0 och UpdateArrow före visible. ORG behåller efterföljande UpdateAttack på $F9B2.
- EdgeMask4/6 förblir kvar. EdgeArt använder indirekt inde­xering från EdgeMask2 och Ranger-traversalens klippräkning når högre värden. Frånvaro av explicita namnreferenser räcker inte för att ta bort maskerna. Första försökets förkastade intervall $F37D–$F39F är sparat i historisk commit 385c73f5e69742cba2a8baef32d1c8858a23bb4e.
- CPU-reduktioner i Ranger-, bankbyte-, P1- och ljudvägar prioriteras först när de kan tidsmätas per fas. Den tidigare Ranger-ändringen med PCM-avvikelse återupptogs inte.

## RIOT och stack

| PR81-resurs | Ägare och konsekvens |
|---|---|
| $D0–$D6 / $D7–$DD | Två separata riddarslotar med X/Y, varning, hugg, vila, HP och facing. |
| $90/$91 | MoveX/Y, HUD-kod och tillfällig knockbackkandidat. Förbrukas olika faser. Kan inte bära tick-till-tick knockback. |
| $E8–$EB | Bank2 knockback använder KBDX/KBDY/KBMag/KBDir. Andra faser innefattar EnemyBottom, kollisionsscratch och HUD. Behåll som scratch. |
| $85/$BF | Två ljudköer. $EE/$EF delar ljudläge med fasbundna användningar. Håll orörda. |
| $F0–$FF | Reserverat för stack. Källmodellen når sex stackposter, 12 bytes, min SP $F3 och teoretisk lägsta skrivning $01F4. Native slut-SP är endast en punktobservation. Ingen faktiskt samplad stackbuss-high-water. |

Kandidat till 2 bytes påverkan från ny transient state: behåll facing bit 3 i $D6/$DD och använd övriga sju bitar för exempelvis fyra bits kvarvarande steg och tre bits riktning. Det är **SOURCE_ONLY** och frigör 0 byte i levererad ROM. Nuvarande BNE/BEQ på hela facingbyten skulle tolka nya bitar som vänstervändning, t.ex. KnightWithinHalo, SwordOverlapsBody, SwordAdvance och bank2 KBLocked. Dekoda bit 3 i alla läsare (inklusive KnightDir/REFP1) och bevara återstående bitar vid omskrivning. Nolla state när slot återvinns, vid död/reset/stagebyte och testa två samtidiga träffar. Ändra varken HP:s nolltest eller stacklayout. Kostnaden för maskning och nya tickar måste rymmas i aktuella bank2/3-budgetar.

## Rendering och timing

AdaptiveSelect delar en P1-slot mellan tre aktörer. I fast neutral scen använder den round robin. Enkelt aktivt hot får fas 1/2, resten alternerar på fas 0. Under stabilt treaktörsläge ger det ungefär 2 av 3 val för hotet, en av 6 för de andra. Det beskriver urval, inte verkliga pixlar. ExactNeutralPair kräver båda riddare levande, samma Y och facing i neutral pose, inget aktivt svärd och ingen M1-pil, med 16/32/64 clocks kopieringsavstånd. Vid andra lägen måste de dela slot. L3 lägger ytterligare villkor på P1 under aura. Delad P1 och VDELP1 är mer direkt relevanta än frigjord ROM för visirets upplevda flimmer. Upprepa exakt B2-mask, separera transparent visor med PF bakom från avhuggen/gruppmask och mät ett aktivt dubbelsvärd med pil vid samma Y från 24 konsekutiva frames. HEALTH ändrar ingen schemaläggning, rasterfärg eller grafik.

Tysta källändringar av underflow kräver inte försök i den här omgången. Bank3 bibehåller ColdGateway, TIMINT före INTIM och utgående OverScanCheckedWait, samt bank2:s BudgetedSound-väg. Använd de frysta PR81 263- och gamla F1/264-fallen som separata reproduktioner. Slutgiltiga aktörnivåer och vilka rasterprov som faktiskt kördes står i TEST_RESULT.md.

Integration: applicera respektive källa i separat commit på en kopia av aktuell ROM DEVELOPMENT-kandidat. Kontrollera nya blobbar, ORG, belastning och konflikt med knockback/hjälm. Inga beroenden i annan utvecklingsgren. Ingen gameplaypolicy eller release godkänns av HEALTH.

### Utpekad rasterflaskhals, SOURCE_ONLY

I bank3:s PairSecond slutförs GRP0-skrivningen cirka vid cykel 3, ENAM1 vid 15 och GRP1 vid 43 på både P0/P1-levande väg utan indirekt sidkorsning. P0-förberedelse till nästa rad och nästa WSYNC ger då cirka 73 cykler. Upp till tre cykler kan tillkomma vid samtidiga indirekta sidkorsningar; deras gemensamma nåbarhet behöver instrumenteras. Den normala PairFirst-vägen med PF1 och BL ger cirka 58 cykler under samma antaganden. Kontrollera separat specialraderna för färg, sista rasterparet, HMOVE och fysiska X och lämna lediga CPU-cykler utanför den verkliga beamgränsen orörda. Inga nya P1-, visir- eller aktiva renderoptimeringar levereras med ROM-rensningen.

**Integrationsgräns:** välj bank 2 först som prioriterad patch för MAIN-granskning. Exakt naturlig A/B är INCONCLUSIVE eftersom A/A också varierar runt banpausen. För in bank 3 separat bara om de 18 byten behövs och ny aktuell renderer har kontrollerats. Behåll PR81 oförändrad som spelbaseline tills MAIN har granskat adress- och beteenderesultaten. [Draft PR82](https://github.com/Odourman/the-skraun/pull/82) · [Actions slutprov](https://github.com/Odourman/the-skraun/actions/runs/46276618839).
