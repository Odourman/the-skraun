# Bankvägar, stack och fiendeägande – avgränsad källanalys

Bas: XXXV-C:s exakt hashmatchande ROM och de fyra DASM-listningarna. F6-hotspots $FFF6/$FFF7/$FFF8/$FFF9 väljer bank 0/1/2/3. Kontrollera nästa instruktionsbyte i den nyvalda banken, inte kommentaren i den lämnande banken.

| Förlopp | Kontroll av faktiskt bankbyte/retur | Gräns |
|---|---|---|
| Gameplay | bank3 $F680 `AD F8 FF` → bank2 $F683 `JMP $F100` → bank2 gameplay → bank2 $F690 `AD F9 FF` → bank3 $F693 `RTS`. | Spårar inte alla grenars RAM-livstider. |
| Fiende-AI | bank2 $F6C0 läser $FFF6 → bank0 $F6C3 `JMP $F100`; bank0 $F6D0 läser $FFF8 → bank2 $F6D3 `RTS`. | Återhoppet beror på faktiskt bevarad anropsstack. |
| P1-planering | bank3 $F5F4 läser $FFF8 → bank2 $F5F7 `JMP $FA71`; bank2 $F5FA läser $FFF9 → bank3 $F5FD `RTS`. | Indirekta data- och alla exceptionella vägar är inte fullständigt formellt genomgångna. |
| HUD | bank3 $F6B8 läser $FFF7 → bank1 $F6BB `JMP $F300`; bank1 $F6C0 läser $FFF9 → bank3 $F6C3 `RTS`. | Gäller denna gateway, inte samtliga ljud-/resultatvägar. |
| Sent timerfall | FastBudget bank2 $F6A6 kan gå till XXXVFastRearm och HXLateReturn; den senare tar två PLA för att avlägsna returnivån från UpdateArrow innan färg återställs och GameBankReturn gör bankbyte/RTS. | Rätt balans är villkorad av inträdesvägen; universell reachability/stackdjup ej bevisad. |
| Resultat | bank3 FrameDispatch vid Lives=0 och Invulnerable=0 tar två PLA för att kasta sin egen retur, kallar ResultBankEnter och går till ResultOverscan. | RESET/GameOver-prov i rapport är exempel, inte fullständig bevisning. |

Missvisande historiska kommentarer i bank3 vid GameBankEnter/GameBankReturn beskriver F8/bank0 och bank1 trots faktisk F6-mappning bank2 respektive bank3. Inga kommentarer har ändrats under detta uppdrag.

## Ägarövergångar

| Tillstånd / övergång | Faktisk källväg | Slotkonsekvens / osäkerhet |
|---|---|---|
| Kall start / ny våg | bank2 InitializeGame/SetNewStage → ActorInitialize bank0; D0–EF rensas, därefter K1Alive=3 och K2Alive=3, RAlive=0, kvoter lagras i Reserves. | Två upptagna efter initiering; kvoter är framtida reserver, inte tredje plats. Mellanliggande maskincykler är inte en induktionsbevisning. |
| Reserv | ReserveTick kontrollerar icke-noll K1/K2 och RAlive innan ReserveKnight/ReserveRanger; away Ranger räknas. | Den lokala kapacitetstabellen har åtta booleska fall; alla andra möjliga minnesskrivare/index har inte eliminerats. |
| Riddare skadas/dör | KnightTick kan minska K1Alive,x; vid död skrivs $8F. XVIKnightCorpse räknar ned och först vid $80 skrivs 0 och AwardKnight anropas. | Corpse är icke-noll och äger plats till frigivning; X=0/7 kräver korrekt anropsväg. |
| Ranger dör | XVIRangerKilled skriver negativ flagga, stoppar pil och laddar RCool; XVIRangerCorpse räknar ned innan RAlive=0 och AwardRanger. | Corpse äger plats tills färdig; ovanliga alias/initialisering ej globalt uteslutna. |
| Ranger lämnar/away | RangerCommitExit och XXIVDepart skriver positiva tillstånd, away $02; XXIVAwayCheck inväntar och återvänder. | RAlive är icke-noll och reserverar plats. Inte bevisat att samtliga bitoperationer bevarar icke-noll för alla icke-naturliga tillstånd. |
| Retur | XXIVReturnPick väljer kant, EdgeEnter kodar kant/inträde i RAlive. | Ingen ny plats reserveras vid retur om away redan ägde den; alla möjliga andra skrivvägar behöver path-bevis. |
| RESET / Game Over | ResetGate känner av SWCHB-kant och registrerar best före ny initialisering; Result-path passerar egen returnhantering. | Sex riktade nya fall ger begränsad dynamisk evidens, inte komplett samtidig död/poäng- eller audioanalys. |

För alla direkta och konservativt möjliga indexerade/indirekta/stackspeglande skrivare av $D5/$DC/$E3: se ownership_possible_writers.csv och ram_opcode_instructions.csv. Konservativa 0–255-index inkluderar många omöjliga kandidater och bevisar inte att en sådan väg exekveras.
