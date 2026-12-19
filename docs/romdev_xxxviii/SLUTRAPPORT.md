# THE SKRAUN — ROM DEVELOPMENT XXXVIII
## Automatisk banövergång och tydligt svårighetsval

**DEVELOPER_EMULATOR_PASS / NATIVE PLAYTEST / NO MERGE / NO RELEASE**

- Arbetsorder och ägarauktorisation: [#161](https://github.com/Odourman/the-skraun/issues/161).
- Fryst XXXVII: `8e30e26bd9d5de777b9aa17809eb9f4d1ed37073`, ROM SHA-256 `0a68f9058842b4c201cc017c3841b5bf02afff921c669976af1f39a24ca331a2`. Originalet reproducerat och inte ändrat. IPKG och XXXV-C har inte skrivits till.
- Källcommit för XXXVIII: `275741ffa984065dfcf7c5049610e76d0ec26209`; separat gren `romdev/xxxviii-stage-exit`.
- Exakt ROM SHA-256: `2ec6bebfde18e6e0f74d1d2b09226af0528bcc60f095e737eee00890a81e646f`. NTSC F6, 16 384 byte, 4 × 4 096 byte, standard 128 byte RAM; inga nya permanenta RAM-celler.

### Avgränsning

När sista fienden är avklarad blir StagePause en avslutsstatus. Skraun vänder åt höger och går 4 färgklockor per bild (första steget justeras till 4-klockorsrutnät). Den befintliga högervända A/B-gången används i sin rätta storlek, med normal figurpalett. Hinder och joystick styr inte den här sekvensen. Aktiva projektiler och halo avslutas; orben får stå kvar men kan inte plockas upp på den styrda vägen. Den ursprungliga uppdateringen av fysisk FIRE-latch får gå, men kan inte lämna kvar en attack på nästa bana. RESET avbryter till titel. Efter en bild där P0 är helt tom anropas gamla NextStage. Samma poäng, nivå, pendel och upprepade terminalbanor; samma ljudcue för vunnen/ny bana med nu snabbare mellanrum.

I XXXVII visade titelfältet bara valt lägesnamn tillsammans med FIRE. XXXVIII visar **CLASSIC** och **EXPERT** samtidigt, med en pil vid valet. Valets skärmlayout är samordnad med referensspelen THE CABIN och FISH SLUICE, vars bekräftelse- och rekordpolicyer inte överfördes. Originalarenan och den visuella identiteten är kvar, texten tar över det översta tomma utrymmet. Ingen ny logik för SELECT, kallstartsvalet Classic, FIRE-kant, RESET-prioritet eller delat rekord.

### Kvalificering på exakt ROM-SHA

| Kontroll | Faktiskt resultat |
|---|---|
| Gemensam Atari2600 toolchain | Faktisk `SMOKE_PASS`, separat observerprov |
| DASM och publicerad källa | Två rena, byteidentiska byggen; även ombyggnad från publicerade, byteidentiska källfiler |
| Stella, riktad banövergång | 480 diagnostiskt initierade, sedan realt exekverade övergångar: alla åtta banor, båda lägen/riktningar, fem startpositioner per kombination, alla tre storlekar. Båda upprepade ändpunktsbanor och konstant högerutgång. 11–41 bildrutor från initierad rörelse till helt avklarat utträde i just dessa prov. |
| Kant, input, rekvisita | 480 prov utan P0-wrap eller banbyte före helt tom bild. Två extra RESET/hold-prov och två riktade orb/halo/projektil/FIRE-prov: ingen hämtning/attack, oförändrad nivå under avslut, styrningen fungerar på nya banan. |
| Stella, verkliga rena inputsekvenser | 18 000 Classic + 18 018 Expert bilder inklusive två uppstartstransienter. Samtliga 36 016 mogna bilder hade 262 rader. Första faktiska Classic-vinst når bana 2 vid frame 618, Expert vid 9 197. |
| Gopher2600, verklig native input | 799 Classic + 9 599 Expert mogna bilder på exakt 262. Expert når bana 2 vid frame 2 422. Classic är kort referensprov, ej full bordskörning. Emulatorerna når inte samma matchläge på samma frame i alla fall. |
| Skyddad balans | 32 riktade riddarfall: **10 Classic, 2 Expert**, varning synlig i alla. 64 kadensprov: **6/8 och 8/8**. 15 input-/Ranger-/rekordprov: Rangersiktning **30** och befintligt delat rekord. |
| Pilar och ljud | 16 förutkvalificerade peakfall ger samma **9** fysiskt kollisionskontrollerade delsteg, 34 kollisionsfall PASS. I 512 matchade svåra fall identiska stegantal, RAM, TIA-ljudadresser/värden och RIOT-spår. I 160 tysta matchfall identiska jämförda RAM-, pixel- och ljudresultat. Ingen pilkurva eller AI omskriven. |
| Beam, RIOT och stack | Endast en tidig WSYNC-skrivning inne i VBLANK för P0-positioneringen ligger **13 CPU-cykler** senare i de 512 matchade fallen; övriga noterade video- och RIOT-händelser samt mogen rasterlängd är lika. Native Classic-spårets 105 bilder använder samma uppmätta P0-skrivfas genom hela utträdet: absolut CPU-tidsrest 40 mod 76. Första VBLANK-vänteavläsningen hade minst 504 konservativt räknade cykler kvar. Overscan använder sitt ärvda avsiktliga RIOT-underflow. Observerad stack högst **10 byte** i båda emulatorer. Inga nya bankportar. |
| Instrumentering | Samma observerbinär som tidigare stock/observer-kvalificering; ny 105-bilders A/B-kontroll av bussinstrumentering av/på på exakt final SHA med identiska bild-, PCM-, raster- och RAM-spår. Separata Gopher-instruktionsspår verifierar F6-portar och stack. |

Medierna är riktiga Stella-bilder och TIA-ljud från exakt samma ROM. Videon är en kort redigerad jämförelse av titelval och verkliga banvinster, byggd genom klippning av nativa, sammanhängande inputtaper. Diagnostiska prov är uttryckligen markerade i arkivet; videon innehåller ingen RAM-sättning. Eventuell äldre controller-tape kan divergera efter första ändrade banpaus och är inte en full kampanjregression.

**Begränsning:** utvecklarens avgränsade tester, inte fysisk maskinkvalificering, PAL, oberoende slutverifiering eller officiell release. Rekommendation: frys kandidat och provspela särskilt utfartens tempo i Classic och Expert innan promotion övervägs.
