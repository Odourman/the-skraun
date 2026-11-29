# HEALTH V — PASS_BOUNDED för riktade prov, naturlig strikt likvärdighet INCONCLUSIVE

- GitHub Actions 46276363601, native DASM byggde exakt PR81-kontroll och 16 KiB-kandidat. Artefakt 15316152210. I dess första jämförelse skilde 123/7200 råbildrutor och 122/7200 RIOT-prover kring första banpausen, med samma PCM. Första avvikelsen frame 857. Alla 48 syntetiska libretro-frames matchade exakt bild, RIOT och PCM. Röda jobbfärgen motsvarade den strikta A/B-assertionen. Artefaktens bytes finns kvar.
- GitHub Actions 46276618839, commit 6bc7778178a965e5182cf6820b0587d175c60e86, artefakt 15316156691, ZIP SHA-256 410e5178cf109aab64a8c187d449e0094a98710c184970982285fbec1dffdc85. Kontroll och kandidat återbyggdes i native DASM. F6-ROM 16 384 byte båda. Kandidat SHA-256 d7918496112dca4fe36af110acc19311615e9128a82c38c06d5eb7cabe356b4d, 370 faktiska byteändringar i tre homogent fyllda intervall om totalt 374 byte. Native Stella 6.7.1, 16 konsekutiva bildrutor per nivå och ROM, 48/48 med 262 per ROM. RIOT och SP vid slutet av varje fixture matchar. Labels och timingfix ligger utanför diffen.
- Syntetisk faktisk Stella libretro, 16 dubbelträff/rastesteg per nivå. Inga bild-, RIOT- eller PCM-avvikelser för bank 2, bank 3 och kombinationen över alla 48. Även upprepad kontroll matchade dessa fixtures.
- Naturlig faktisk Stella libretro, 7200 med samma input, separata processer. Samtliga PCM-WAV byteidentiska i omkörningen. Samma stage-, level- och lives per frame. Stage 3 och L2 nåddes. Denna körning saknar naturlig L3 och komplett åttabanevarv.

| 7200 frames jämfört med kontroll | Avvikande råbilder | Avvikande hela RIOT-dumpar | PCM |
|---|---:|---:|---|
| PR81 mot exakt samma PR81 | 13 | 101 | byteidentisk |
| Endast bank 2 | 4 | 4 | byteidentisk |
| Endast bank 3 | 14 | 101 | byteidentisk |
| Kombinerad | 2 | 2 | byteidentisk |

Samma-ROM A/A visar att frontendens naturliga körning inte är tillräckligt deterministisk för ett strikt PASS. A/A:s första skillnad vid frame 878 och bankdelarnas första skillnad har exakt samma tre byte: $81 PlayerY 100→99, $97 RenderBottom 67→68, $EA HUD/scratch 22→21. Kombinationens första avvikelse är två frames tidigare och går åt motsatt håll i samma tre byte. Det visade inga nya allokerade RAM-byten eller liv-/stage-/levelavvikelser och skillnaden kan inte attribueras säkert till patchen. Jobbets gröna slutkörning betyder att data samlades in. Sista jämförelseverktyget redovisar avvikelser och gör inte en likvärdighetsassertion som döljer A/A-variation.

Libretro rapporterade File open/read error även med absolut ROM-sökväg. Den startade ROM, levererade giltiga frames och PCM. Orsaken till varningen är öppen; inga produktslutsatser från den. Full TIA-busstrace, faktisk stack-high-water, fryst 264-reproduktion, dynamisk full 8-stage run, avgörande visir-/spriteprov, Gopher/PAL/fysisk Atari och formell oberoende Verification är NOT_TESTED.

Repro: kör branchens HEALTH V-workflow eller följ de separata stegen i reproduction/health5.yml med skripten på motsvarande scripts/health5_-namn. För varje isolerad produktionsanpassning måste MAIN granska patchbytes mot nyare kandidats ROM-adresser, sedan verifiera deterministisk lång rutt eller motsvarande trigger-synkad native kontroll omkring stagepaus.
