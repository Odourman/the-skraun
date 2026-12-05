# HEALTH VIII till MAIN VII
Disposition HEALTH_VIII_TECHNICAL_IMPROVEMENT_CANDIDATE i testad domän.

Vald spelbar teknisk ROM har SHA-256427f419a401e5bc86b9edc94bf344fed5ae3f52526450608b1525a41aecd3b1a. 16384 byte, standard F6, NTSC. Källcommit99c13cf70bbdc5ae6d12abc5fea435f96e5bec7f.

- 50 byte bank0 återvunna, CPU0 och RAM0. Samtliga levande kodadresser och banker1/2/3 bevarade.
- Observatör kvalificerad mot samma Stella-commit, med exakt RAM/input/framebuffer/PCM över900 bildrutor.
- Matchad8000-framejämförelse,1000 riktade och440 RESET-frames är bitexakta för fulla RAM, bilder och PCM.
- Fyra cold-bankprov gav239 kompletta262-frameperioder per bank. Vald8000-fångst gav7999 kompletta262 och en uppstartsdel.
- Djup bus-/instruktionsserie och hela8000-profilen ingår. Ingen ny CPU-marginal har skapats i vald ROM. 12-cykelsvarianten förkastades efter ljudködivergens.
- D2 är fortsatt den primära mänskliga speltestbasen. Global WCET, komplett maskbaserad deadline/contactkvalificering och fysisk hårdvara förblir öppna.

[Draft PR105](https://github.com/Odourman/the-skraun/pull/105)
[Native Actions SUCCESS](https://github.com/Odourman/the-skraun/actions/runs/47522384438)
[MAIN:s D2-mottagning](https://github.com/Odourman/the-skraun/issues/103#issuecomment-7434238145)

Slutrapporten anger positiva prov, förkastade spår och återstående bevisgränser separat. HEALTH väljer en teknisk reserv, MAIN avgör fortsatt integration efter mänsklig acceptans. Ingen automatisk XVII, merge, PAL eller release.
