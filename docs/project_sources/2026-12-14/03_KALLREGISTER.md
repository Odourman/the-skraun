# THE SKRAUN | 03 - KÄLLREGISTER

**Kontrollpunkt 2026-12-14.** Följ 00:s auktoritetsordning. Länkarna nedan är navigatorer, inte ersättning för innehålls-, commit- och hashkontroll.

## Design och aktuellt beslut

- Historisk beslutslogg 01–60: https://github.com/Odourman/the-skraun/blob/main/docs/DESIGN_DECISIONS_01-60_2026-11-16.md
- Historisk visuell riktning: https://github.com/Odourman/the-skraun/blob/main/docs/SKRAUN_VISUAL_DIRECTION_2026-11-16.md
- Godkänt U1-LEG1-original: https://github.com/Odourman/the-skraun/blob/graphics/u1-leg1-caprine-gait-20261116/graphics/u1_leg1/SOURCE_U1_LEG1.json
- Senare tvåplatsbeslut och låsta kompromisser #127: https://github.com/Odourman/the-skraun/issues/127
- Stängd L3-halo-research #133: https://github.com/Odourman/the-skraun/issues/133 (ingen ny halo-implementation genom detta).
- Orbens färg och sidoplacering #146: https://github.com/Odourman/the-skraun/issues/146#issuecomment-7675900479
- Ljusgul halo och video stress #148: https://github.com/Odourman/the-skraun/issues/148#issuecomment-7676314572 och https://github.com/Odourman/the-skraun/issues/148#issuecomment-7677417142
- Orbgeometri research #150: https://github.com/Odourman/the-skraun/issues/150#issuecomment-7677955075 ; X30/126 Y83 auktoriserad #151 och negativ timinggranskning https://github.com/Odourman/the-skraun/issues/151#issuecomment-7678649465
- Återkallad/stängd historisk arbetsorder #156: https://github.com/Odourman/the-skraun/issues/156

## XXXV-C och oberoende verifiering

- Fryst källa (fyra ASM-banker och build.py): https://github.com/Odourman/the-skraun/tree/ac110a92a4784fd055cb3eda517a6ce559695e5b/experiments/fullgame1_arrow_halo_20261125
- PR154 https://github.com/Odourman/the-skraun/pull/154 ; utvecklarhandoff https://github.com/Odourman/the-skraun/issues/153#issuecomment-7679173991 ; MAIN https://github.com/Odourman/the-skraun/issues/153#issuecomment-7679246554
- Native CI https://github.com/Odourman/the-skraun/actions/runs/49154163730
- XXXV Drive https://drive.google.com/drive/folders/1KxDe49z2Vtm1d06nRB0-N-V_HjrMe3jg ; ROM https://drive.google.com/file/d/18UxWCXdFTLq0k8XUxbvlVve-2HRaT5AG/view ; femminutersvideo https://drive.google.com/file/d/1h4sU1g6y_OIQ4lnGFxwFBIDxHgMhdLSc/view
- SHA-manifest https://drive.google.com/file/d/15NyvlFFKlI0fXZ3q1VulXHSZU6vrthcy/view ; source/tests https://drive.google.com/file/d/16vNaQkoV30GAtmyH5sZYBKV_vUykKnY9/view ; timing https://drive.google.com/file/d/1BntRKEy47wRtq8G5lMZtJFrcu_7EZ1QD/view ; growth https://drive.google.com/file/d/1cJ71ezAHw3StdcfFJrrZ_ubuwfiHfgGk/view ; multiframe https://drive.google.com/file/d/19gVs8W8DghfVDxxtg7OFdkM72ADMvP25/view
- Oberoende order https://github.com/Odourman/the-skraun/issues/155 ; slutleverans https://github.com/Odourman/the-skraun/issues/155#issuecomment-7680461399 ; MAIN-acceptans https://github.com/Odourman/the-skraun/issues/155#issuecomment-7680522516
- Verifieringsrapport https://github.com/Odourman/the-skraun/blob/verification/xxxv-c-main-ix-final-20261213/verification/MAIN_IX_XXXV_C_FINAL_INDEPENDENT_2026-12-13.md
- Oberoende ZIP https://drive.google.com/file/d/1nKtb0I-eQvaOZGmEp2DDk-zyIqynzCE8/view ; 21 811 197 byte, SHA-256 `2290f05973c4462b15d9ddcbae79fd5ed3cdb2913b65d06ab9daf7fa7c5ef384`, 395 manifestposter. MAIN har tidigare omräknat dem, inte gjort egen emulatorreplay.

## Verktyg, roller och historik

- Gemensam toolchain https://drive.google.com/drive/folders/1Kk5e-WePyS9Abz8On0nRBGpcWVuBvh4F ; X11-helper https://drive.google.com/file/d/1gRmPef2MdPmMY-9YrJYJRSOFPG-vaeNC/view . Kontrollera aktuell godkänd version. V1 i den oberoende revisionen: ZIP SHA-256 `b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b`. Observer SHA-256 `82a500026eb13e0c8e5df989b7aaf4b3d252a9b0ccb1bb4b587aa597488d9f9c`, separat kvalificering, inte stock Stella.
- MAIN IX beslutar och granskar. Ingen aktiv ROM DEVELOPMENT-order; XXXVI är avbruten och ska inte startas eller fortsätta. RESEARCH rådgivande, GRAPHICS endast beställd konst, VERIFICATION separat order och egna tester.
- Historisk MAIN III/N6/N7: https://github.com/Odourman/the-skraun/blob/main/docs/CURRENT_MAIN_STATE_2026-11-17.md ; #30, #31, #33 är tidigare teknikspår, inte öppna nya arbetsorder för nuvarande kandidat. Arkivets gamla tre-fiendekrav och 4 KiB-diagnostik får inte användas som aktuell canon.
