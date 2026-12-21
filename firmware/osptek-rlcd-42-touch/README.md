# GOATS RT · Osptek RLCD 4,2″ touch

Il pannello Osptek 4,2″ touch ricevuto è riflettivo a tre colori
**bianco, nero e rosso**. La variante tricolore touch documentata da Osptek è
la **YDP420HT005-V3**, con ST7306 via SPI e FT3269 via I²C. Verificare la sigla
sul flat del pannello ricevuto. [Scheda Osptek della variante tricolore](https://github.com/osptek/display-rlcd-4.2inch-300x400/tree/main/versions/YDP420HT005-V3).

[Schema A4](Schema-collegamenti-Osptek-4-2.pdf) ·
[Binario factory per flash USB a `0x0`](GOATS_OSPTEK_V012/download/GOATS_OSPTEK_V012.factory.bin) ·
[ZIP ESPHome autonomo](GOATS_OSPTEK_V012/download/GOATS_OSPTEK_V012_ESPHOME.zip) ·
[Checksum SHA-256](GOATS_OSPTEK_V012/download/SHA256SUMS.txt).

## V1.1.2 PitWall · ESP32-S3 N16R8

Nella barra inferiore **MENU** è a sinistra dell’icona batteria. Il testo
rimane grande e l’area touch coincide con il nuovo riquadro di MENU.
Il Manager V5.4.15.39 rileva la build nel canale firmato `n16r8`.

[ZIP ESPHome](GOATS_OSPTEK_V112_N16R8_PITWALL/download/GOATS_OSPTEK_V112_N16R8_PITWALL_ESPHOME.zip) ·
[Binario factory](GOATS_OSPTEK_V112_N16R8_PITWALL/download/GOATS_OSPTEK_V112_N16R8_PITWALL.factory.bin) ·
[SHA-256](GOATS_OSPTEK_V112_N16R8_PITWALL/download/SHA256SUMS.txt).

## V1.1.1 PitWall · ESP32-S3 N16R8

**INFO GPS** mostra il seriale commerciale assegnato. Il pulsante
**MENU** usa un carattere più grande e l’icona batteria è a sinistra,
fuori dal pulsante. Il cablaggio è quello della V1.1.0 N16R8 PitWall.

Il Manager V5.4.15.38 riconosce le build N16R8 PitWall V1.1.x e usa
il canale firmato `n16r8`. Per la prima installazione è disponibile
il factory USB a `0x0`.

[ZIP ESPHome](GOATS_OSPTEK_V111_N16R8_PITWALL/download/GOATS_OSPTEK_V111_N16R8_PITWALL_ESPHOME.zip) ·
[Binario factory](GOATS_OSPTEK_V111_N16R8_PITWALL/download/GOATS_OSPTEK_V111_N16R8_PITWALL.factory.bin) ·
[SHA-256](GOATS_OSPTEK_V111_N16R8_PITWALL/download/SHA256SUMS.txt) ·
[Manager V5.4.15.38](../../windows/v5.4.15.38-burst4/README.md).

## V1.1.0 PitWall · ESP32-S3 N16R8

Variante di collaudo con schermate **Gara** e **Qualifica** basate sulle
griglie da 400 × 300 della RLCD 4.2 RC3.9.6 PitWall. Gara mostra delta
giro e settori, posizione, distacchi davanti/dietro, giro corrente,
best lap e velocità. Qualifica mostra delta e settori, posizione,
distacco dalla pole e giro corrente. Sul tricolore i delta favorevoli
usano il fondo rosso. I valori PitWall scaduti o mancanti sono indicati
con un trattino.

- In Racing, scorrere a sinistra per avanzare **Delta → Lap Time →
  Qualifica → Gara**, a destra per tornare alla schermata precedente.
  Per scegliere la schermata di avvio usare **MENU → OPZIONI GARA →
  MODALITA SCHERMATA**.
- Aprire **MENU → BLUETOOTH → ASSOCIA TELEFONO**. L’app PitWall usa
  il servizio BLE della RC3.9.6. Scegliere **GOATS OSPTEK 4.2** e
  confermare il codice mostrato sul display entro 60 secondi.
- Si possono memorizzare quattro telefoni. Uno alla volta invia i dati.
  Per associarne un altro, disconnettere il telefono attivo, aprire di
  nuovo l’associazione e inserire il nuovo codice. **TELEFONI ASSOCIATI**
  consente di rimuovere un telefono con conferma.
- Se il telefono attivo perde il collegamento, i distacchi mostrano un trattino
  mentre la pagina attende dati nuovi.
  Gli altri telefoni associati hanno 10 secondi di precedenza prima
  che il precedente possa ricollegarsi. L’app sul telefono subentrante
  deve essere in modalità di collegamento o riconnessione.
- In Qualifica e Gara tenere premuto **MENU** per 3 secondi per aprire
  la conferma di fine sessione.

Usare il cablaggio N16R8 già documentato. Installazione factory USB a
`0x0` o tramite ESPHome. Questa build è separata dai pacchetti del
Manager. Conservare il factory V1.0.0 N16R8 per il ripristino.

[ZIP ESPHome](GOATS_OSPTEK_V110_N16R8_PITWALL/download/GOATS_OSPTEK_V110_N16R8_PITWALL_ESPHOME.zip) ·
[Binario factory](GOATS_OSPTEK_V110_N16R8_PITWALL/download/GOATS_OSPTEK_V110_N16R8_PITWALL.factory.bin) ·
[SHA-256](GOATS_OSPTEK_V110_N16R8_PITWALL/download/SHA256SUMS.txt) ·
[PDF collegamenti N16R8](GOATS_OSPTEK_V100_N16R8/Schema-collegamenti-Osptek-V100-N16R8.pdf).

## V1.0.0 · ESP32-S3 N16R8

Variante factory per ESP32-S3 con flash da 16 MB e PSRAM octal da 8 MB.
GPIO35–37 sono riservati alla memoria. Il lettore microSD su SPI3 usa
**CS GPIO42, MOSI GPIO40, CLK GPIO39 e MISO GPIO41**. Display e touch
usano GPIO4–7 e GPIO15–18, GPS usa GPIO14/13 e batteria usa GPIO1,
come nel PINOUT_V3. Si conserva il layout firmware nei primi 8 MB
della flash. [Datasheet Espressif ESP32-S3-WROOM-1 e WROOM-1U](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf).

Per l’installazione via USB usare il factory N16R8 a `0x0`.
Il pacchetto del canale Manager `pinout-v2` è per il cablaggio precedente.
La build N16R8 richiede il collaudo sul dispositivo.

[Schema A4](GOATS_OSPTEK_V100_N16R8/Schema-collegamenti-Osptek-V100-N16R8.pdf) ·
[YAML](goats_osptek_42_touch_v100_n16r8.yaml) ·
[Binario factory](GOATS_OSPTEK_V100_N16R8/download/GOATS_OSPTEK_V100_N16R8.factory.bin) ·
[ZIP ESPHome](GOATS_OSPTEK_V100_N16R8/download/GOATS_OSPTEK_V100_N16R8_ESPHOME.zip) ·
[Checksum SHA-256](GOATS_OSPTEK_V100_N16R8/download/SHA256SUMS.txt).

Per diagnosticare uno schermo bianco dopo il cambio di cablaggio, usare il
[test display e touch per N16R8](test-display-n16r8/README.md).

## V1.0.0 · PINOUT_V3 per installazione factory

Variante con revisione hardware `PINOUT_V3` e versione a display **V1.0.0**.
Richiede GPIO35–38 liberi. Sui moduli ESP32-S3 con memoria octal, ad esempio
ESP32-S3-WROOM-1-N8R8, GPIO35–37 sono riservati. Su alcune DevKit GPIO38
è collegato al LED RGB. Verificare il modello e lo schema della scheda
prima di saldare.

| Modulo | Collegamenti GPIO ESP32-S3 |
|---|---|
| LCD (SPI2) | RESET 4, SDI 5, SCK 6, CS 7, RS 15 |
| Touch | TP_RST 16, TP_SDA 17, TP_SCL 18 |
| GPS | TX modulo → 14, RX modulo ← 13 |
| microSD (SPI3) | CS 35, MOSI 36, CLK 37, MISO 38 |
| Batteria | ADC1 su GPIO1, partitore 47 kΩ + 47 kΩ |
| USB nativa | D− 19, D+ 20 |

Installare via USB con il binario factory a `0x0`. La variante ha
un’identità applicativa distinta dal firmware firmato `pinout-v2`.
Il cablaggio PINOUT_V3 richiede il binario indicato qui. La compilazione
è verificata. Il collaudo di display, touch, GPS, microSD e batteria
va effettuato su una scheda con i GPIO richiesti disponibili.

[PDF A4](GOATS_OSPTEK_V100_PINOUT_V3/Schema-collegamenti-Osptek-V100-PINOUT-V3.pdf) ·
[YAML](goats_osptek_42_touch_v100_pinout_v3.yaml) ·
[Binario factory](GOATS_OSPTEK_V100_PINOUT_V3/download/GOATS_OSPTEK_V100_PINOUT_V3.factory.bin) ·
[ZIP ESPHome](GOATS_OSPTEK_V100_PINOUT_V3/download/GOATS_OSPTEK_V100_PINOUT_V3_ESPHOME.zip) ·
[Checksum SHA-256](GOATS_OSPTEK_V100_PINOUT_V3/download/SHA256SUMS.txt).

## V1.0.0 · Nuovo cablaggio e identificazione USB

Derivata dalla V0.1.00. Il Manager V5.4.15.36 usa l’identità USB GOATS
(`GID_GET`) con modello commerciale `T42` e MAC eFuse di fabbrica.
Per sincronizzare il seriale dal registro, aprire **MENU → INFO GPS** a
sessione ferma. Il firmware registra la variante `PINOUT_V2` insieme al
seriale in NVS. Il MAC resta stabile anche dopo una cancellazione completa
della flash. In quel caso risincronizzare il seriale esistente dal registro.
L’associazione usa il flusso GOATS esistente con codice monouso.

Il connettore della scheda va verificato prima della prima installazione
factory. Il Manager riconosce la famiglia dall’identità dell’applicazione
installata e verifica la compatibilità del canale prima di aggiornare,
anche con pacchetti firmati selezionati a mano. Il canale dedicato è
`signed-v4/OSPTEK_TOUCH_42/pinout-v2/`. I firmware per il cablaggio
precedente sono distribuiti nel canale `standard`.

| Modulo | Segnali e GPIO ESP32-S3 |
|---|---|
| GNSS | TX modulo → GPIO14 (RX), RX modulo → GPIO13 (TX) |
| LCD (SPI2) | CLK GPIO12, MOSI GPIO11, CS GPIO10, RS GPIO9, RESET GPIO8 |
| Touch | SCL GPIO7, SDA GPIO6, RESET GPIO5 |
| microSD (SPI3) | CLK GPIO39, MOSI GPIO40, MISO GPIO41, CS GPIO42 |
| Batteria | ADC GPIO15, partitore 47 kΩ + 47 kΩ |
| USB nativa | D− GPIO19, D+ GPIO20 |

[PDF A4](GOATS_OSPTEK_V100/Schema-collegamenti-Osptek-V100.pdf) ·
[YAML](goats_osptek_42_touch_v100.yaml) · [Sorgenti](GOATS_OSPTEK_V100/) ·
[Factory USB a `0x0`](GOATS_OSPTEK_V100/download/GOATS_OSPTEK_V100.factory.bin) ·
[Applicazione per la firma](usb/GOATS-OSPTEK_TOUCH_42-1.0.0.bin) ·
[ZIP ESPHome](GOATS_OSPTEK_V100/download/GOATS_OSPTEK_V100_ESPHOME.zip) ·
[Pacchetto Manager firmato Ed25519](https://raw.githubusercontent.com/ady1972/TELEMETRY/rc3-usb-packages/signed-v4/OSPTEK_TOUCH_42/pinout-v2/GOATS-OSPTEK_TOUCH_42-1.0.0.zip) ·
[SHA-256](GOATS_OSPTEK_V100/download/SHA256SUMS.txt) ·
[Manager Windows V5.4.15.36](../../windows/v5.4.15.36-burst4/README.md).

Compilazione ESPHome completata. GitHub Actions ha firmato il pacchetto
ufficiale e il download è stato verificato con il codice del Manager
V5.4.15.36. Il collaudo USB, Mass Storage, importazione CSV e associazione
all’account richiede il dispositivo fisico.
[Workflow di pubblicazione](https://github.com/ady1972/TELEMETRY/actions/runs/50272384828).

## V0.1.00 · Cablaggio ottimizzato e GPS RX/TX (17/12/2026)

Variante della V0.0.11 per semplificare il cablaggio nel case, con USB in alto.
Non sostituisce la V0.0.11 originale né la V0.0.12.

| Componente | Segnale | GPIO ESP32-S3 | Posizione |
| --- | --- | --- | --- |
| GPS | TX del modulo (RX ESP32) | 14 | Superiore |
| GPS | RX del modulo (TX ESP32) | 13 | Superiore |
| LCD | CLK / MOSI / CS / RS / RESET | 12 / 11 / 10 / 9 / 8 | Destra |
| Touch | SCL / SDA / RESET | 7 / 6 / 5 | Destra |
| microSD | CLK / MOSI / MISO / CS | 39 / 40 / 41 / 42 | Sinistra |
| Batteria | ADC, partitore 47 kΩ + 47 kΩ | 15 | Destra |
| USB nativa | D− / D+ | 19 / 20 | Riservati |

UART GNSS a 230400 baud, buffer RX 8192 byte; TX predisposto ma nessun comando
inviato al ricevitore. LCD su SPI2, microSD su SPI3. Massa comune;
alimentazione secondo le specifiche dei moduli. Le logiche Racing, sessioni
e Manager restano quelle della V0.0.11.

[Schema collegamenti A4 (PDF)](GOATS_OSPTEK_V0100/Schema-collegamenti-Osptek-V0100.pdf) ·
[Tabella collegamenti](GOATS_OSPTEK_V0100/COLLEGAMENTI_NUOVI.txt) ·
[YAML ESPHome](goats_osptek_42_touch_v0100.yaml) ·
[Sorgenti e risorse](GOATS_OSPTEK_V0100/).

Per compilare dalla cartella del progetto:

```sh
esphome compile goats_osptek_42_touch_v0100.yaml
```

**Stato:** sorgenti disponibili, compilazione e collaudo hardware da eseguire.
Il catalogo signed-v4 attuale non accetta ancora la serie 0.1.xx; firma e pubblicazione Manager richiedono un adeguamento dedicato.
Nessun BIN factory o ZIP autonomo pubblicato per questa variante.
Non utilizzare il binario della V0.0.11 originale con il nuovo cablaggio.

## V0.0.11 · Indicatore batteria 1S

Aggiunge l’icona batteria in basso a destra, accanto a MENU.
In **INFO GPS** sono disponibili tensione e percentuale stimata.
Per una Li-ion/LiPo **1S da 4,2 V a piena carica**, collegare il
nodo del partitore **47 kΩ + 47 kΩ** a **GPIO15**, con massa comune
e un condensatore da **100 nF** tra nodo e massa. L’icona mostra
`?` se la misura è assente o fuori intervallo.

[Schema A4](Schema-collegamenti-Osptek-4-2.pdf) ·
[Binario factory per flash USB a `0x0`](GOATS_OSPTEK_V011/download/GOATS_OSPTEK_V011.factory.bin) ·
[ZIP ESPHome autonomo](GOATS_OSPTEK_V011/download/GOATS_OSPTEK_V011_ESPHOME.zip) ·
[Checksum SHA-256](GOATS_OSPTEK_V011/download/SHA256SUMS.txt).

## V0.0.10 · Lettore microSD SPI sui GPIO4–7

Collegare **CS → GPIO4**, **CLK → GPIO5**, **MOSI → GPIO6** e
**MISO → GPIO7**, oltre a 3V3 e GND. Inserire una microSD FAT32 prima
dell’accensione. La V0.0.9 resta disponibile per il cablaggio precedente.

[Schema A4](Schema-collegamenti-Osptek-4-2.pdf) ·
[Binario factory per flash USB a `0x0`](GOATS_OSPTEK_V010/download/GOATS_OSPTEK_V010.factory.bin) ·
[ZIP ESPHome autonomo](GOATS_OSPTEK_V010/download/GOATS_OSPTEK_V010_ESPHOME.zip) ·
[Checksum SHA-256](GOATS_OSPTEK_V010/download/SHA256SUMS.txt).

## V0.0.9 · Lettore microSD SDSPI a 3,3 V

Collegare **CS → GPIO4**, **MOSI → GPIO21**, **CLK → GPIO38** e
**MISO → GPIO39**, con 3V3 e GND comune. Inserire una microSD FAT32
prima dell’avvio. Questo firmware usa il lettore su SPI3 e il display su
SPI2. GPS, formato CSV e comandi Manager seguono la V0.0.8.

[Schema A4](Schema-collegamenti-Osptek-4-2.pdf) ·
[Binario factory per flash USB a `0x0`](GOATS_OSPTEK_V009/download/GOATS_OSPTEK_V009.factory.bin) ·
[ZIP ESPHome autonomo](GOATS_OSPTEK_V009/download/GOATS_OSPTEK_V009_ESPHOME.zip) ·
[Checksum SHA-256](GOATS_OSPTEK_V009/download/SHA256SUMS.txt).

La build ha `sd_enabled: "true"`. Il funzionamento senza scheda resta
disponibile. Sul dispositivo verificare il mount nel log `SD_R14`, il
salvataggio e l’importazione di una sessione e l’accesso USB Mass Storage
dopo aver chiuso la sessione.

## V0.0.8 · Avvisi giro a 5 secondi

Il lampeggio dell'ultimo giro e l'avviso NEW BEST LAP durano 5 secondi per
impostazione predefinita. Il menu consente di regolare i due avvisi.

[Binario factory per flash USB a `0x0`](GOATS_OSPTEK_V008/download/GOATS_OSPTEK_V008.factory.bin)
· [ZIP ESPHome autonomo](GOATS_OSPTEK_V008/download/GOATS_OSPTEK_V008_ESPHOME.zip)
· [Checksum SHA-256](GOATS_OSPTEK_V008/download/SHA256SUMS.txt).

## V0.0.7 · DELTA come schermata iniziale

All'avvio Racing mostra **DELTA** se non c'è una preferenza salvata.
La voce **MENU → OPZIONI GARA → MODALITA SCHERMATA** permette di salvare
**DELTA** o **LAP TIME** come preferenza permanente.

[Binario factory per flash USB a `0x0`](GOATS_OSPTEK_V007/download/GOATS_OSPTEK_V007.factory.bin)
· [ZIP ESPHome autonomo](GOATS_OSPTEK_V007/download/GOATS_OSPTEK_V007_ESPHOME.zip)
· [Checksum SHA-256](GOATS_OSPTEK_V007/download/SHA256SUMS.txt).

## V0.0.6 · Cronometro, bandiera touch e chiusura senza microSD

[Binario factory per flash USB a `0x0`](GOATS_OSPTEK_V006/download/GOATS_OSPTEK_V006.factory.bin)
· [ZIP ESPHome autonomo](GOATS_OSPTEK_V006/download/GOATS_OSPTEK_V006_ESPHOME.zip)
· [Checksum SHA-256](GOATS_OSPTEK_V006/download/SHA256SUMS.txt).

La build factory è configurata **senza microSD**, per il prototipo con
slot non saldato. Per una scheda con lettore SDMMC installato, impostare
`sd_enabled: "true"` in `goats_osptek_42_touch_v006.yaml` e ricompilare.
Il firmware prova il mount una volta all'avvio. Se si inserisce la
scheda dopo l'accensione, riavviare per rilevarla.

- Il cronometro visivo legge il tempo monotono a ogni frame. Il punto
  di partenza resta quello impostato dal motore RC3.3 al passaggio
  sul traguardo. Il ridisegno è richiesto ogni 100 ms. L'invio SPI
  elabora solo le righe variate in tranche di circa 2 ms, senza
  cambiare il refresh fisico nominale ST7306 di 8 Hz.
- Durante la sessione appare una **bandiera a scacchi in alto a destra**.
  Un tocco apre la stessa conferma della pressione prolungata di MENU.
  **TORNA ALLA TELEMETRIA** lascia in corso la sessione.
- Senza SD, **SALVA E TERMINA** mostra subito **MICROSD NON DISPONIBILE**.
  Si può tornare alla scelta o proseguire con **TERMINA SENZA SALVARE**.
  Lo scarto elimina dall'indice NVS solo i giri della sessione corrente.
  Se erano già stati aperti file di sessione su SD, lo scarto tenta di
  chiuderli e rimuoverli, senza eseguire il salvataggio o l'esportazione.

Sulla porta USB-UART, `TOUCH_DIAG` misura rilascio, azione e inizio del
disegno della conferma, `SAVE_DIAG` misura la chiusura e `LCD_DIAG`
riporta la durata massima di un frame e i frame saltati. Con SD attiva
le operazioni FatFS, inclusi sync e chiusura dei file, possono ancora
bloccarsi durante l'accesso alla scheda. Verificare su hardware la
cadenza effettiva del display, la reattività touch, tre sessioni
consecutive e un salvataggio completo con microSD FAT32.

## V0.0.5 · Lap timer RC3.3 con touch

Porting di [RLCD RC3.3](../rlcd-42/goats_rlcd_rc3_3.yaml) dalla revisione
`eb6df7e368c3ec98372b1afad95c62da3667a81a`. Include cronometraggio GNSS,
riconoscimento circuito e settori, best lap, schermate LAP TIME e DELTA,
menu, riepiloghi e archiviazione delle sessioni, CSV su microSD,
trasferimenti Manager e USB Mass Storage. Il MG902 lavora in ricezione
passiva su GPIO1 a 230400 baud con UBX NAV-PVT attesi a 25 Hz.

- Toccare il riquadro superiore della schermata Racing per alternare
  **LAP TIME** e **DELTA**. I delta negativi hanno sfondo rosso e testo
  bianco nel riquadro DELTA, nei settori e nel popup post-giro.
- Toccare **MENU** in basso a destra per aprire il menu RC3.3. Toccare
  una voce oppure usare **PREV**, **SUCC**, **OK** e **INDIETRO**.
- Tenere premuto **MENU** per almeno tre secondi e rilasciare per aprire
  la conferma di fine sessione.
- Verificare che **INFO GPS** mostri circa 25 Hz. Dopo aver salvato una
  sessione, controllare riepilogo, CSV, importazione via Manager e
  riapertura dopo il riavvio. Per USB Mass Storage, chiudere la sessione
  e poi seguire la conferma del menu.
- La batteria è indicata come non misurata nella pagina INFO GPS.
  Il cablaggio Osptek documentato è privo dell'ingresso ADC calibrato
  sulla scheda della RC3.3.

[Schema dei collegamenti](COLLEGAMENTI.md). In questa build la porta USB
nativa è riservata al Manager e alla condivisione microSD. I log escono
da UART0, disponibile sulla porta USB-UART delle DevKitC-1 che la espongono.

[Binario factory V0.0.5 per flash USB a `0x0`](GOATS_OSPTEK_V005/download/GOATS_OSPTEK_V005.factory.bin)
· [ZIP ESPHome V0.0.5](GOATS_OSPTEK_V005/download/GOATS_OSPTEK_V005_ESPHOME.zip)
· [Checksum SHA-256](GOATS_OSPTEK_V005/download/SHA256SUMS.txt).

Il binario è per ESP32-S3 con almeno 8 MB di flash. Per compilare in
ESPHome 2026.11.1, estrarre lo ZIP nel workspace lasciando allo stesso
livello il file `goats_osptek_42_touch_v005.yaml` e la cartella
`GOATS_OSPTEK_V005`. Il pacchetto contiene i sorgenti, il font e lo splash.
In compilazione ESPHome scarica il framework e la dipendenza TinyUSB
dichiarata nello YAML.

La V0.0.5 è una build di collaudo. La verifica su pista e le prove
hardware di archiviazione, USB e frequenza GNSS durante il refresh
vanno eseguite sul prototipo.

## V0.0.4 · Collaudo da banco del pannello tricolore

La V0.0.4 allinea il touch al display ruotando le coordinate FT3269 di 180°.
La correzione della specchiatura del display è stata verificata sul pannello con la V0.0.3.
In BANCO verificare che la scritta sia leggibile, che il tasto RACING
sia in alto a destra e che la croce coincida con il dito sui quattro bersagli.

- **Display.** All’avvio, schermate intere bianca, nera e rossa, poi una
  scacchiera a tre colori. Verificare bordi, orientamento e uniformità.
- **Touch.** Nella pagina BANCO, toccare al centro e sui quattro bersagli.
  La croce deve seguire il dito e sparire al rilascio. Confrontare le coordinate
  RAW/LCD e i due contatori. Tenere premuto e ripetere con un tocco breve.
- **Racing.** Toccare **RACING** in alto a destra. Toccare **CAMBIA** in basso
  per passare tra LAP TIME e DELTA, oppure **BANCO** per tornare al collaudo.
  Le schermate usano la geometria dei riquadri e il font della tricolore
  RC3.3 STEP3B SMOOTH, con tempi e delta simulati.
- **GNSS.** Collegare il MG902 già configurato. In BANCO, attendere almeno due
  secondi per osservare la frequenza NAV-PVT, attesa intorno a 25 Hz anche
  prima del fix. Con fix, il valore velocità in Racing proviene dal ricevitore.
- **microSD.** Con scheda FAT32 inserita, toccare **SD: NON PROVATA**.
  Attendere **SD: FAT OK** oppure leggere il dettaglio dell’errore nel log USB.
- **USB.** Collegarsi alla porta USB nativa dell’ESP32-S3 per caricamento e log.

[Schema dei collegamenti e numerazione H1](COLLEGAMENTI.md).

Scaricare lo [ZIP ESPHome V0.0.4](GOATS_OSPTEK_V004/download/GOATS_OSPTEK_V004_ESPHOME.zip)
ed estrarlo nella cartella ESPHome. Su Windows, per esempio, il file YAML
`goats_osptek_42_touch_v004.yaml` e la cartella `GOATS_OSPTEK_V004` devono
trovarsi entrambi in `C:\Users\ady19\esphome`. Aprire lo YAML V0.0.4 in ESPHome.
Componenti, header e font sono inclusi nella cartella di supporto.

La build include copie del font della tricolore STEP3B SMOOTH e del parser
passivo MG902 e del packing ST7306 della tricolore V0.40.6 TEST26.
Il profilo assume una ESP32-S3 con almeno 8 MB di flash. Adattare `board`
e `flash_size` al modello ricevuto prima del flash.

```sh
cd firmware/osptek-rlcd-42-touch
esphome compile goats_osptek_42_touch_v004.yaml
esphome run goats_osptek_42_touch_v004.yaml --device /dev/ttyACM0
```

Scaricare il [binario factory V0.0.4](GOATS_OSPTEK_V004/download/GOATS_OSPTEK_V004.factory.bin)
e caricarlo a `0x0` sulla ESP32-S3 da almeno 8 MB di flash.
[Checksum SHA-256](GOATS_OSPTEK_V004/download/SHA256SUMS.txt).

```sh
python -m esptool --chip esp32s3 --port /dev/ttyACM0 write-flash 0x0 GOATS_OSPTEK_V004.factory.bin
```

Sostituire `/dev/ttyACM0` con la porta rilevata sul PC. Compilazione verificata
con ESPHome 2026.11.1 ed ESP-IDF 5.5.6.
Cronometraggio in pista,
registrazione sessioni, comandi Manager e funzioni del menu fanno parte del
porting successivo. Verifica al banco sull’hardware ricevuto da eseguire.

La V0.0.4 riusa il packing e la sequenza ST7306 della tricolore V0.40.6
TEST26, con SPI a 4 MHz e refresh nominale LPM a 8 Hz come STEP3B SMOOTH.
La trasformazione touch è adattata dalla demo ESP32-S3 Osptek, © OSPTEK,
CC BY 4.0. [Sorgente Osptek](https://github.com/osptek/display-rlcd-4.2inch-300x400/tree/b79ce55f16f542d92d843eb70df323da3fec2d87/examples/esp32s3-4.2-st7305-bringup) · [Licenza CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Riferimenti per Codex

- [Repository Osptek su Gitee](https://gitee.com/osptek/display-rlcd-4.2inch-300x400)
- [Demo SPI ESP32-S3 per ST7306](https://github.com/osptek/display-rlcd-4.2inch-300x400/tree/main/examples/esp32s3-st7306-spi-demo)
- [Documentazione della variante touch e schema dell’adattatore](https://github.com/osptek/display-rlcd-4.2inch-300x400/tree/main/versions/YDP420HT005-V3)
- [Firmware RLCD GOATS](../rlcd-42/README.md), [firmware Guition](../guition-43/README.md), [roadmap ufficiale](../../ROADMAP.md) e [istruzioni di sviluppo](../../AGENTS.md).

## Roadmap di allineamento

- [ ] **Identificare l’hardware.** Annotare modello della scheda ESP32-S3, revisione adattatore e orientamento del flat. Risolvere la discrepanza 2,8/3,3 V verificando alimentazione e livelli logici sullo schema della revisione ricevuta. Documentare i GPIO disponibili per display, touch, GNSS, SD e USB.
- [ ] **Collaudare il pannello al banco.** Partire dalla demo Osptek, registrando la revisione usata. Verificare nero, bianco, rosso, orientamento orizzontale 400 × 300, bordi e leggibilità. Controllare tocco e rilascio al centro e ai quattro angoli. Salvare pinout, configurazione e risultati.
- [ ] **Preparare il target ESPHome.** Creare nella cartella progetto uno YAML di ingresso e una cartella GOATS dedicata alla versione con driver e risorse. Verificare compilazione, avvio dopo spegnimento e ripetibilità dei test display/touch.
- [ ] **Portare il cronometraggio.** Identificare il commit RLCD ufficiale collaudato al momento del porting e annotarlo. Usare TEST26 come riferimento per traguardo e settori. Conservare MG902/M9N, UBX NAV-PVT a 25 Hz e 230400 baud. Confrontare sugli stessi punti GNSS circuito rilevato, attraversamenti, tempi giro, settori, delta e best lap.
- [ ] **Allineare schermate e comandi.** Adattare il layout alla variante tricolore, modalità DELTA/LAP TIME, sessione libera, menu e riepiloghi della versione ufficiale scelta. Usare il Guition come riferimento per navigazione touch e conferme. Verificare che un singolo tocco generi una sola azione e che gli aggiornamenti grafici consentano l’acquisizione a 25 Hz.
- [ ] **Allineare sessioni e trasferimenti.** Verificare microSD, nomi file, data/ora, formato CSV e flusso USB con i Manager ufficiali. Provare salvataggio, riapertura dopo riavvio e importazione di una sessione. Confrontare numero di punti e intervalli temporali con il riferimento.
- [ ] **Validare in pista.** Affiancare il prototipo a un RLCD ufficiale, confrontare giri e settori con il timing pista e verificare la registrazione durante uno stint. Annotare versioni, durata, scarti osservati, eventuali riavvii e punti mancanti. Preparare lo ZIP completo di YAML, sorgenti e dipendenze dopo il collaudo.

Per ogni fase aggiornare qui il commit di riferimento, le prove eseguite e le anomalie aperte. La promozione a firmware ufficiale richiede un confronto hardware documentato.
