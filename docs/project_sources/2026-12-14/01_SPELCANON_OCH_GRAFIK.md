# THE SKRAUN | 01 - SPELCANON OCH GRAFIK

**Snapshot 2026-12-14.** Bindande senare användarbeslut och den skyddade XXXV-C skiljs från planerade XXXVI-värden. Ursprungliga beslut 01–60 och visuell riktning gäller där de inte ersatts. Kontrollera exakt implementation i fryst källa; inte alla designmål är uttömmande verifierade.

## Spel och progression

- Atari 2600 originalkompatibilitet som mål, NTSC, 16 KiB F6. Åtta distinkta banor: skog 1–2, berg 3–4, dröm 5–6, natt 7–8. Pendelprogression 1…8…1. Smidig åttariktad joystickrörelse och glidning längs hinder, även L3. Ingen automatisk svårighetsökning som neutraliserar L3:s belöning.
- UPPRÄTT ljusgrå Skraun med horn, getlika ben, två A/B-gångposer och horisontell spegling. Godkänt U1-LEG1-original 8×12: https://github.com/Odourman/the-skraun/blob/graphics/u1-leg1-caprine-gait-20261116/graphics/u1_leg1/SOURCE_U1_LEG1.json ; originalets tidigare LEFT/RIGHT har omvänd visuell riktning. Bevara fryst XXXV-C:s faktiska kroppsgrafik, skalning och kollision, inte äldre preliminära mått som om de vore nya krav.
- L1 svårt, L2 medelsvårt, L3 starkt. Skada sänker en nivå; träff på L1 avslutar rundan. Nuvarande single-run-modell, inte äldre tre liv/extraliv. Bevara poäng, best score, banlogik, dödsreaktion, END-presentation och ny start på färsk FIRE; ingen hold-autorestart. Riddare 100 poäng, ranger 250.

## Magi, orb och presentation

- Magisk 360° halo: 12 bildrutors aktiv tid, ny FIRE-kant utan extra cooldown, ingen automatiskt upprepad attack vid kvarhållen knapp. Skraun kan röra sig; ökande räckvidd/styrka per nivå, passerar hinder, skyddar mot pilar, en träff per fiende per kast. Bevara faktisk fryst implementerad logik, inte äldre 0,5 s/levelberoende cooldown.
- L3-halo visar alternerande vänster/höger P0-halvor, inte hel cirkel varje fysisk bildruta. Fryst mask 52 rader, 732 gula pixlar per oklippt halva. Normal träfffärg $1A, ansluten träff $1E (ljusgul; ingen ny puls). Båda halvorna har observerats i native 60 Hz och i användarens slow motion; frame dropping i normal videouppspelning är en hypotes, inte fastställd orsak.
- Bevara nuvarande världsfärger, mörk nattkamouflage, statisk drömgrafik och faktiska färg-/renderingsregler. Äldre PF-guldmodell B var testmodell, inte mandat att återinföra den.
- Orb X30 eller X126, Y83 på alla åtta banor, fysisk 4×8 BL. En per banbesök; tillväxt L1→2/L2→3 endast vid laglig kontakt, inga fastlåsta uppgraderingar, L3 förbrukar inte orben. Bevara fryst orbens färg/blinkning, upptagningstoleranser och hela spelmekaniken. #150–153.
- Användaren har accepterat L3-kantklippning, alternering, mindre K2-flimmerförsämring (5,21 procentenheter i riktade handoff-prov, inte generell gameplayfrekvens), HMOVE-remsor och små kosmetiska avvikelser. Ingen ny grafikproduktion, multiplexer- eller halo-ombyggnad utan separat beslut.

## Fiender och strid

- **Max två totalt upptagna fiendeplatser** (riddare och Ranger tillsammans), med reserver enligt fryst spel. #127 ersätter det äldre kravet två riddare plus en ranger samtidigt. Ingen tredje aktiv plats och ingen tyst minskning till en.
- Riddare skadar bara genom läsbart svärdshugg; kroppskontakt skadar inte. Behåll riktning låst under slag, hitboxar, synlighetsgrind för svärdsträff, hinder, återhämtning, tålighet och knockback. Nuvarande AI har jakt, enkel K2-flankering, steg/axelfallback runt hinder och utfall i vissa lägen.
- Ranger är världskamouflerad, söker skottlinje, kan retirera och återkomma, en pil i luften; riktning låses vid avfyrning. Bevara pilens hastighet, kollisionslogik, skott-/escape-/återkomstregler och ljud. P1 visar fiender med multiplexering, M1 pil, BL orb; inga nya objektkrav.
- Ljud: bevara fryst tvåkanalsprioritering, djupt haloljud, svärds-/skott-/skade-/Game Over-feedback, inga nya musik- eller effektprojekt.

## Ny auktoriserad svårighetsprövning XXXVI (INTE redan implementerad)

| Parameter | Verifierad XXXV-C | Beställd XXXVI |
|---|---:|---:|
| Riddarens varning | 14 uppdateringstick | 8 |
| Svärdets attackfönster | 11 | 11 |
| Rangerns siktning | 30 uppdateringstick | 16 |
| Riddarens fria rörelsefrekvens | 6/8 möjliga tick | 7/8 |

−42,86% varning, −46,67% siktning, +16,67% fri rörelsekadens; inte garanti för faktiskt uppmätt hastighet eller svårighetsgrad. Bevara nominell attackstartförskjutning genom anpassad befintlig tröskeltabell. Oförändrad tålighet, skada, magi, pilhastighet, steglängd, svärdsattack, återhämtning, AI i övrigt och renderer. Endast #156 gäller för implementation; jämför med XXXV-C och leverera bevis innan nytt MAIN-beslut.
