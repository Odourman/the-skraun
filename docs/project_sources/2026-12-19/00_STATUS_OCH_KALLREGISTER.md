# THE SKRAUN – Project Sources / aktuell status, MAIN X

**2026-12-19 · XXXVIII = PLAYTEST_FREEZE / VERIFICATION_PREPARED / NOT_AUTHORIZED_TO_START / RELEASE_HOLD.**

Denna navigator ersätter MAIN IX:s status från 14 december **för aktuellt speltest och auktorisation**. Originalen och deras historiska slutsatser finns kvar. Inga nya ROM- eller speländringar, implementationer, optimeringar, merges, PAL-versioner eller releases är auktoriserade. Detta är inte ett nytt releasebeslut.

## 00 Läs först / auktoritet

1. Uttryckliga ägarbeslut och den aktuella avgränsningen från MAIN styr.
2. [Issue #161](https://github.com/Odourman/the-skraun/issues/161) är koordinationspunkt för XXXVIII. [Utvecklingshandoffen](https://github.com/Odourman/the-skraun/issues/161#issuecomment-7873809322) redovisar utvecklarens bevis, inte en oberoende slutverifiering.
3. [Tidigare canon](../2026-12-14/01_SPELCANON_OCH_GRAFIK.md) och [tekniska grindar](../2026-12-14/04_TEKNISKA_GRINDAR.md) gäller där senare uttryckliga beslut inte ersatt dem. XXXVI förblir återkallad. För exakt XXXVIII-scope gäller #160 och #161, inte äldre svårighetsvärden.
4. Nästa beslut: användarens speltest. [Vilande arbetsorder för oberoende verifiering](VERIFICATION_XXXVIII_DRAFT.md) får inte aktiveras utan separat uttryckligt mandat från MAIN eller ägaren.

## 02 Fryst kandidat

- NTSC F6, exakt 16 384 byte. [Spelbar BIN](https://drive.google.com/uc?export=download&id=1RGyRoWDHdXBslNIKnjd1S1_iFpg5RC1T).
- Källcommit [`275741ffa984065dfcf7c5049610e76d0ec26209`](https://github.com/Odourman/the-skraun/commit/275741ffa984065dfcf7c5049610e76d0ec26209).
- ROM SHA-256 `2ec6bebfde18e6e0f74d1d2b09226af0528bcc60f095e737eee00890a81e646f`.
- Evidenscommit [`22485568f7ad56ba8cad9080180f3032977af6f0`](https://github.com/Odourman/the-skraun/commit/22485568f7ad56ba8cad9080180f3032977af6f0); gren `romdev/xxxviii-stage-exit` lämnad oförändrad.
- Utvecklarens bygg- och emulatorkontroller: PASS för rapporterat scope. Fristående arkiv-/byggkontroll är inte oberoende spelverifiering. Mänskligt speltest, oberoende slutverifiering och fysisk NTSC-hårdvara: ej genomförda i detta uppdrag.

## 03 Källregister

| Källtyp | Referens | Status |
| --- | --- | --- |
| Primär kontroll | [#160](https://github.com/Odourman/the-skraun/issues/160), [#161](https://github.com/Odourman/the-skraun/issues/161) | Historiskt XXXVII-mandat respektive aktivt XXXVIII-spelteststopp |
| Originalkällor och utvecklingsbevis | [Rapport, bygginstruktion och källdiff](https://github.com/Odourman/the-skraun/tree/22485568f7ad56ba8cad9080180f3032977af6f0/docs/romdev_xxxviii) | Versionsbundet, ej oberoende |
| Drive-arkiv | [Kandidatfolder](https://drive.google.com/drive/folders/1S2RsN1XhqaKsDXbZOGj4X0-8dEwIbc4r), [ZIP](https://drive.google.com/file/d/1P6pCZqnKqU_R4i4GzEHhfII0dA4fvPs9/view), [leveransmanifest](https://drive.google.com/file/d/1kT7axh9ULRBH4-v-tpkoWC_hYylOQfkr/view) | ZIP 17 935 672 byte, SHA-256 `d5ef9fa41aa5d0e99a79be31df64a63210b438137a56f39d1a075d616b146bb2` |
| Visuellt speltestunderlag | [Video](https://drive.google.com/file/d/1XaHal-asmFlTA7kffr0JHqGO7Ups09Ey/view), [Classic](https://drive.google.com/file/d/10MLr2CKKrlVNzpENQFzcnq0NqyFt5RAf/view), [Expert](https://drive.google.com/file/d/1BLFZXSMISEgNC6MRwdzrXd5NGWuPRgRX/view) | Faktisk emulering, inte fysisk hårdvara |
| XXXVII | [Fryst utvecklingsbas](https://github.com/Odourman/the-skraun/issues/160#issuecomment-7844402707), [Drive](https://drive.google.com/drive/folders/10X1-sh98ZCxrt-MYCCYZPTdW8CgZoY0-) | `8e30e26bd9d5de777b9aa17809eb9f4d1ed37073` / `0a68f9058842b4c201cc017c3841b5bf02afff921c669976af1f39a24ca331a2` |
| IPKG | [#160](https://github.com/Odourman/the-skraun/issues/160), [IPKG-källcommit](https://github.com/Odourman/the-skraun/commit/8b7ec9db7763feee286809ab7b9885fa4044f689) | Fryst. ROM `74453daa275fa8fe8fbe0f5946f751b229b6b305f68abd1ca48f16a459980621` |
| XXXV-C | [MAIN IX:s exakta acceptans](https://github.com/Odourman/the-skraun/issues/155#issuecomment-7680522516) | Fryst. `ac110a92a4784fd055cb3eda517a6ce559695e5b` / `533204f6090ecdf2d55092564e9fd737e6a9d7dbb3809ce9dd74e722704f3509`. Dess tidigare oberoende resultat överförs inte till XXXVIII. |

Det tidigare ZIP-ID:t i utvecklingshandoffen gick inte att läsa (Drive 404). Den bevarade leveranskopian lades tillbaka i samma kandidatfolder utan att ändra innehållet; ny länk ovan. Inget gammalt original raderades eller ersattes. Historiska [Project Sources 14 december](../2026-12-14/00_LAS_FORST.md) och [Drive-spegel](https://drive.google.com/drive/folders/1mOxy0gO1d_3AY6zITIP3iRzFxDeImTNF) bevaras som historik.

## Arkivkontroll 2026-12-19

Lokalt omräknad ROM- och ZIP-SHA-256; 231/231 poster i ZIP:ens manifest och samtliga ZIP-CRC matchade. Drive-metadata matchade de sju leveransobjektens storlek/hash och kandidatfolder. Två rena DASM-byggen från exakt publicerad källcommit gav byteidentisk fryst ROM. Den bevarade toolchain-loggen visar SMOKE_PASS från utvecklingen; inga nya spel- eller hårdvarutester kördes i denna förberedelse. [Bygglogg för arkivkontrollen](FREEZE_BUILD.log).
