# HEALTH VIII · slutarkiv
Vald ROM SHA-256 `427f419a401e5bc86b9edc94bf344fed5ae3f52526450608b1525a41aecd3b1a`, källa `99c13cf70bbdc5ae6d12abc5fea435f96e5bec7f`. Draft PR105. D2 är fortsatt MAIN:s primära mänskliga speltestbas.

Komplett arkiv har 208 manifestposter, 72 599 541 byte och SHA-256 `dc9f9167a7c5913dc74b1b16a11a4f1eea0e3412f306a56d76cb0d0ce1a0d9a1`. ZIP CRC och paketets fail-closed jämförelseverktyg passerade. Drive-metadata matchar hash, storlek och rätt HEALTH VIII-parent. Fyra byteidentiska större råspår är deduplicerade med explicit relativ referens och SHA över okomprimerade bytes. Alla unika spår ingår. Det tidigare 125 MiB-arkivet avvisades av Drives 100 MiB-gräns och ersätts i leveransen av detta kompletta arkiv.

- [Komplett ZIP](https://drive.google.com/file/d/15P8tw9JSUW6RMQ6nduNfiHwwGDwP1RI9/view)
- [Spelbar HEALTH-ROM](https://drive.google.com/file/d/1YpUw3ee-vbYzFfUm_lgahJadYHaOXikx/view)
- [Slutrapport](https://docs.google.com/document/d/14iUd0pxNPzZ_GSEtCC_Fqh0zLgyQRcwD/edit)
- [Faktiskt spelklipp med emulator-PCM](https://drive.google.com/file/d/1X44xoKokkMByifR0GBiWWuSkHddbvmyg/view)
- [Native CI SUCCESS](https://github.com/Odourman/the-skraun/actions/runs/47522384438)

Observerat resultat är 50 byte bank0 återvunna och exakt regressionsekvivalens i redovisad domän. CPU0 och RAM0. Global WCET, komplett maskbaserad deadline/contactkvalificering och hårdvaru-/mänsklig acceptans förblir öppna enligt slutrapportens mätgränser. Ingen release, integration eller XVII följer automatiskt.