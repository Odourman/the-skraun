# HEALTH XI: begränsad fortsättningsanalys

Status HEALTH_FINAL_INCONCLUSIVE. Detta är inte en fullständig slutrevision, ny oberoende verifiering eller promotion av XXXV-C. Skyddad ROM, käll-ASM och PR154 har inte ändrats.

## Verktyg och byggreparation
Först kontrollerades den gemensamma V1-kedjans innehåll enligt föregående arkiv. Den lokala maskinen saknar Xvfb/xvfb-run, men har xauth och saknar administratörstillgång. Separat Actions-jobb 49403631053 kvalificerade orörd toolchain: den godkända X11-hjälparen godkände runnerns ImageMagick 6 via en värdsidesadapter, körde bootstrap och gav faktisk SMOKE_PASS med Stella FIRE RGB före/under/efter och Gopher. Detta är kvalifikation av den runnern, inte av lokal miljö eller av varje efterföljande runner. Jobb 49404053837 körde smoke och automatiserade byggverktygstester i samma jobb. Nyare jobbs status se GitHub.

Den föreslagna byggverktygsändringen finns på separat gren. Den använder UUID för aktuell byggning, exklusivt flock-lås, tar bort status och båda utdataalias samt manifest före bygge, använder separat temporärkatalog, kontrollerar alla fyra exitkoder och bankstorlekar samt hela 16 KiB-ROM:ens frysta SHA, publicerar genom separata atomiska namnbyten, läser tillbaka båda ROM-filer och publicerar marker sist. Konsumentkontrollen kräver samma UUID, korrekt innehåll och giltigt manifest. Ett `SIGKILL` mellan publikation av alias kan lämna en enstaka fil; avsikten är då att marker saknas och en korrekt konsument ska vägra. Utan konsumentkontroll kan en enskild fil inte säkert räknas som godkänd. Genomgång och anpassning av samtliga historiska/fristående konsumenter är ofullständig och förändringen ska inte slås samman som färdig lösning.

Lokala test: två helt separata byggkataloger producerade fryst SHA; båda aliasen jämfördes. Fel SHA, saknad DASM, enbytesbank, trasig ASM efter lyckat bygge, saknat bygg-ID, föråldrat ID, skadat manifest, skadat sekundärt alias, saknad marker och SIGKILL under assemblering avvisades. För testkod och loggar se separat gren och Actions. Ingen total krock- eller samtidighetsgaranti är fastställd.

Genomsökning av 68 workflowfiler hittade många historiska flöden som använder samma sökväg eller tidigare bygginterface. De har inte alla granskats. Den äldre HEALTH-1-kontrollen innehåller annan SHA än XXXV-C och kan inte användas som aktuell kandidatverifiering. `if: always()`-arkivering är inte i sig bevis att CI gav falskt grönt.

## F0 / stack: begränsad statisk analys och omräkning
Fryst bank3-listning visar `STA $F0` vid $F2BB och relevant `LDA $F0` vid $F14A. Efter skrivningen återvänder SetBallWidth; därefter anropas PlanP1Enter, som växlar från bank3 till bank2 via $FFF8 och tillbaka via $FFF9; därefter PrepareHudLife och HudDraw. I den undersökta plannerkoden finns en väg med tre PHA samt ett nästlat JSR. Om SP före det ursprungliga SetBallWidth-anropet är $FF och alla returer på den granskade vägen är balanserade innebär detta högst sju samtidigt staplade byte, SP $F8 och lägsta stackskrivning $01F9. Detta är ett villkorat delresultat, inte ett bevis för alla ingångs-SP, alla alternativa vägar, direktadresserade skrivningar, återställningar eller global stackbalans.

Den oberoende ZIP:ens SHA-256 är 2290f05973c4462b15d9ddcbae79fd5ed3cdb2913b65d06ab9daf7fa7c5ef384 och alla 395 manifestposter verifierades. Egen omräkning av arkiverade 32-byte busspår med write-PC $F2BB och read-PC $F14A gav 80 mätbara fönster, 0 skrivningar till $F0/$01F0 mellan skrivning och sista avläsning, 0 värdemissmatch och lägsta observerad stackskrivning $01F9. Fem bus.bin från naturliga långkörningar var tomma och ger ingen bussevidens. Detta är analys av tidigare vittnen, inte nya emulatorobservationer eller ett globalt bevis.

## Två upptagna fiendeplatser
Källgranskning av `ActorInitialize` visar att actor-RAM rensas och att exakt två riddare initieras; framtida reserver packas separat. `ReserveTick` behandlar icke-noll K1Alive, K2Alive och RAlive som upptagna, och kommentaren anger att bortavarande Ranger fortfarande äger sin plats. I den granskade kapacitetsgrenen släpps spawn vidare endast när antalet av de tre icke-nollflaggorna är mindre än två. Detta lokala uttalande är inte ett fullständigt induktionsbevis för alla andra skrivningar, alias, avbrott och övergångar. De två tidigare syntetiska 263-radersfallen kan inte förklaras onåbara enbart av denna granskning.

## Poängmodell
En egen aritmetisk modell av källans BCD-uppdatering och mättnadsgren jämfördes med min(99999, poäng + belöning) för alla 100000 giltiga femsiffriga startvärden och båda belöningarna 100/250: 200000 par utan modellavvikelse. Modellen kopierar den lästa algoritmen och är inte körning av originalinstruktioner; reset, best score och samtidiga händelser är inte verifierade av detta.

## Täckning och begränsningar
En maskinellt skapad RIOT-symbolinventering omfattar 195 banklokala symboldefinitioner på 88 olika fysiska adresser av 128. Den är endast textuell och missar bland annat indexerade, indirekta och numeriska referenser; den är inte en komplett livslängdskarta. Komplett kontrollflöde, fullständigt stack- och tvåplatsbevis, timing/beam, alla reset- och gameplaykombinationer, progression/softlocks, ljud/bild, ROM-utrymmesbudget, testorakel, fysisk konsol och releaseberedskap återstår. Inga nya gameplayfel eller generell felfrihet har bevisats.

## Actions-resultat på verktygsgrenen

Run [49405405156](https://github.com/Odourman/the-skraun/actions/runs/49405405156), exakt head `d3c0a7639b977fe75772844b30a883e4851e545b`, avslutades success. Samma jobb genomförde godkänt X11-bootstrap med bokstavligt SMOKE_PASS, negativa byggtesterna och riktad emulatorprovning. Stella-observationens check rapporterade 633 kompletta 262-radersbilder, paired_falls 632; testet är begränsat och inte generell timing- eller spelbarhetsverifikation. Gopher regress add/run för 1800 NTSC F6 frames jämförde mot en nygenererad referens; det är självjämförelse. Testet tog inte fram PCM eller lång gameplayvideo.

GitHub-artifact 16813589088 är nedladdat och CRC-kontrollerat; SHA-256 `671dc8c234b2b65f03d313e40649dbf03c5433e8b078824dcebbca07f6f4709c`. Medföljande ROM har exakt fryst SHA `533204f6090ecdf2d55092564e9fd737e6a9d7dbb3809ce9dd74e722704f3509`. [Arkivkopia](https://drive.google.com/file/d/1i8zDlRHIrSi5ONMcxodk_yj3E8wAINSQ/view) är återläst och bytejämförd. Kvalificeringen gäller denna runner och detta jobb.

Vektorer lästa ur originalets fyra 4K-banker: bank0 RESET/IRQ $FFE8/$FFE8, bank1 $FFE8/$FFE8, bank2 $F6A0/$F6A0, bank3 $F000/$F000. NMI-fälten är $FFFF. Detta är råa bytevärden, inte fullständig bekräftelse av återställningsvägar och bankswitching på hårdvara.

Risk: konsumenten måste kontrollera både processens lyckade exit och färsk marker med rätt UUID; en läsare som ignorerar markern är inte skyddad. Samtidigt bygge kan starta efter fräschhetskontroll men före läsning: konsumtion och kontroll saknar gemensamt långlivat läslås. Flera äldre workflows använder tidigare CLI eller andra frysta SHA. Draften ska därför inte betraktas som färdig för merge.
