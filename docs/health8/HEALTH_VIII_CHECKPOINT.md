# THE SKRAUN · HEALTH VIII · bevarad delcheckpoint

2026-12-05. Disposition HEALTH_VIII_PARTIAL. D2 är fortsatt den primära mänskliga speltestkandidaten.

Live PR104 är draft, omärkt för merge, HEAD eaf6fb5aaf1d456494774dfeb1d5012094076fc4. Issue103:s MAIN-mottagning är fortfarande senaste returnerade beslut. Utvecklarens Drive-destination var tom vid kontrollen. Båda originala Actions-arkiven hämtades och verifierades mot arbetsorderns SHA och ZIP CRC.

Två lokala native DASM-byggen med gemensamma V1 gav byteexakt D2 SHA c581d691c2fd5c2f184b5ace6b402943d297295ec7f78d14cba7d57704149cac. V1 Gopher0.55.0 gav godkänd 600-bildrutors repeatability för D2. Dess redan registrerade 1800-smoke avser toolchainens tidigare testobjekt och ska inte räknas som Skraun. Ny stock Stella6.7.1 native debuggerkörning av projektets riktiga stage2/L3-inputscript gav 633 kompletta 262-radersperioder, 632 parade efterföljande VSYNC-fall och session_scanEnd262. Detta är HEALTH_OBSERVED timing i testad domän, ingen fysisk TIA-kvalificering.

H8-001, P1, resursåtervinning. PairNeutralFacing i bank0 $FC1F–$FC41 saknar symbolreferenser i bankkällorna efter D2:s förändring av ExactNeutralPair till endast NUSIZ-reset. Experimentet tar bort 35 byte och förankrar InitializeAim på oförändrad $FC42. ROM-diff är exakt dessa 35 byte, övriga banker och ArrowRowPtr-guard oförändrade. Kandidat SHA 6189aa11d1a77eb651e6bf2340ab086afb14f1cc673d26241b642a39ea36fed3, F6 NTSC 16384 byte. Samma färska Stella-serie gav 633 kompletta 262-radersperioder. ROM-potential35, CPU-vinst0, RAM-vinst0. Ett globalt bevis över indirekta dataläsningar och full dynamisk equivalence återstår. Experimentet är därför inte vald slutkandidat.

H8-002, P0 granskning av bevarad pilfix. D2:s verkliga bytes $F8EB–$F93F är noll och $F940 är $02. Området är dynamiskt läst skyddsdata och får inte räknas som ledigt ROM. M1-pixelmotprov på PR102 och D2 återstår.

Timergranskning. D2 BudgetedSound jämför INTIM mot6 och35 efter BIT TIMINT, och kan rearm med TIM1T0. RangerCheckTimer använder7/12/35. BlankWait och ResultWait använder BIT före INTIM, OverScanWait väntar bit7. Den historiska kommentaren om TIM64T33 bevisar inget fel när aktiv overscan laddar34. Ingen timerpatch motiveras av en kommentar. CPU/bus-trace över race återstår.

Livscykelgranskning. Knights sätts $8C vid död, rensas när nedräkning nått $80 och award ges först då. Ranger sätter signbit och RCool12, clears och award när RCool nått0. Färsk orakelprovning av dubbelaward, reserv och korsande fastransaktioner återstår.

Den hämtade historiska gameplayvideon och dess råa state-JSON är arkivevidens. Den är inte HEALTH:s nya spelning. JSON-omräkning finns i checkpoint.json. Full decode startades separat. Filmen ska inte kallas fem minuter aktiv gameplay när stora delar är resultatvy.

Återstående större leveransdelar är observatörens A/A-kvalificering, full RAM/stack/banklifetime, riktiga CPU- och beamprofiler, combat/arrow/synlighet/audio-orakel och selektiv regression. Denna checkpoint är inte slutleveransen enligt arbetsordern. Fryst D2 och originalarkiven är sparade lokalt. Ingen promotion, main-merge, XVII eller release.
