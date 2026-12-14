# THE SKRAUN | 02 - STATUS OCH AUKTORISATION

**MAIN IX, 2026-12-14.** Kontrollera alltid live GitHub. Detta är en dokumenterad statuspunkt, inte ny auktorisation eller implementation.

## Skyddad kandidat XXXV-C

- NTSC, F6, 16 384 byte. Draft PR154: https://github.com/Odourman/the-skraun/pull/154
- Fryst commit `ac110a92a4784fd055cb3eda517a6ce559695e5b`
- ROM SHA-256 `533204f6090ecdf2d55092564e9fd737e6a9d7dbb3809ce9dd74e722704f3509`
- ROM https://drive.google.com/file/d/18UxWCXdFTLq0k8XUxbvlVve-2HRaT5AG/view
- Utvecklingsarkiv https://drive.google.com/drive/folders/1KxDe49z2Vtm1d06nRB0-N-V_HjrMe3jg
- #153: XXXV-C reparerade 18/18 nya XXXIV-A timingfall, 30 cykler återvunna, 21–22 cyklers marginal; exakt 18 ändrade byte i bank2, orb/renderkod oförändrad. MAIN_REVIEWED, PARTIAL_PASS_WITH_LIMITATIONS.
- #155: separat oberoende slutrevision, FINAL_VERIFICATION_PASS_WITH_LIMITATIONS. 228 000 nya native controllerbilder, 227 995 kompletta 262-radersbilder, 5 startup30 och 0 nya onormala kompletta bilder. 18 reparerade vittnen oberoende återkörda. 80 uppmätta färglivsfönster för $F0 utan överskrivning, min observerad SP $F6. Rapport och MAIN:s beslut: https://github.com/Odourman/the-skraun/issues/155#issuecomment-7680461399 och https://github.com/Odourman/the-skraun/issues/155#issuecomment-7680522516.
- Kvar: två reproducerade syntetiska 263-radersfall vid otillåten tre-fiende-injektion; tvåplatskontroller 48/48 normala; universell onåbarhet ej bevisad. $F0 stackalias ej formellt eliminerad, ingen universell WCET. Användaren accepterar nuvarande spel; fysisk NTSC-hårdvara återstår. Ingen release, merge, PAL eller ny hårdvarugaranti.

## Skyddade äldre referenser

| Kandidat | Commit | SHA-256 | Disposition |
|---|---|---|---|
| XXXIII-A | `3d3202e217ff7ad7bb8df757e32a3c58bd221f07` | `9535c513b1b3f8e9f44d5ae9ca366048639993a7aea91f7d00d91772e5b34d8e` | Reserv före orbflytt |
| XXXIV-A | `c3aae6eeca5cfe1eb3973fb56a8f330d99c956e9` | `8bbed9e4826c0779315939c5d7d176a6cecf29357e932789c2cb7d3fcd76dd55` | Diagnostisk negativ timing, ej promotion |

XXXIII-A ROM https://drive.google.com/file/d/13XFnv6kI9BnvbEXPvEKVO7jWE4TdKD5F/view ; XXXIV-A ROM https://drive.google.com/file/d/17mNMW92oIk1vRe0YwOvdof0Rsof3ZTsG/view. Bevara båda och XXXV-C oförändrade.

## XXXVI AVBRUTEN — ingen aktiv implementation

Användaren valde att behålla nuvarande spelbalans och avstod från svårare riddare. Hela #156 (inklusive Ranger-siktning, kadens och attackförskjutning) är återkallad och stängd som not_planned: https://github.com/Odourman/the-skraun/issues/156. Ingen XXXVI-leverans eller motsvarande PR hittades vid livekontrollen. Inget ytterligare arbete enligt ordern; bevara eventuella tidigare bevis, ingen promotion. XXXV-C är oförändrad, föredragen verifierad slutkandidat.

Nästa rekommenderade steg är ett praktiskt NTSC-hårdvarutest och separat användarbeslut om release. Ingen ny implementation, verifieringskampanj, produktmerge, PAL eller release auktoriseras här.
