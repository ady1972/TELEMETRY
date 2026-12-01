# GOATS RT — RLCD 4.2 a tre colori

## Diagnosi TEST06: display fermo / live

[RACING DELTA TEST 06 FREEZE AB](RACING_DELTA_TEST_06_FREEZE_AB/README.md)
alterna 15s LIVE e 15s FERMO sulla scena racing mantenendo GPS/core attivi.
[YAML ESPHome](goats_racing_delta_test_06_freeze_ab.yaml). Solo diagnostica,
non una versione da usare per la presentazione continua in pista.

## Prova TEST05: solo blocchi cambiati

[RACING DELTA TEST 05 SPARSE](RACING_DELTA_TEST_05_SPARSE/README.md) evita
le tile invariate fra campi dinamici lontani. Conserva MY=1 corretto della TEST04.
[YAML ESPHome](goats_racing_delta_test_05_sparse.yaml). Allineamento TEST04
confermato, sfarfallio residuo: TEST05 da verificare sul pannello.

## Correzione del test parziale: TEST04

[RACING DELTA TEST 04 PARTIAL MY](RACING_DELTA_TEST_04_PARTIAL_MY/README.md)
compensa l ordine decrescente MY=1 del pannello.
[YAML ESPHome](goats_racing_delta_test_04_partial_my.yaml).
TEST03 ha prodotto schermata disallineata ed e da scartare. TEST04 ancora
in prova hardware; TEST01 e TEST02 conservate.

## Prova di refresh parziale

[RACING DELTA TEST 03 PARTIAL](RACING_DELTA_TEST_03_PARTIAL/README.md) invia
solo le finestre RAM cambiate, mantenendo Osptek HPM32 e bold della TEST02.
[YAML ESPHome](goats_racing_delta_test_03_partial.yaml). Variante sperimentale:
assenza di sfarfallio da verificare sul display, precedenti versioni conservate.

## Variante OSPTEK BOLD da provare

[RACING DELTA TEST 02 OSPTEK BOLD](RACING_DELTA_TEST_02_OSPTEK_BOLD/README.md):
profilo Osptek HPM32 della base stabile, con tutti i tratti del testo rinforzati.
[YAML ESPHome](goats_racing_delta_test_02_osptek_bold.yaml).
Validazione ottica sul dispositivo ancora necessaria; TEST01 conservata.

## RACING DELTA TEST 01 — base funzionante

Disponibile la [RACING DELTA TEST 01](RACING_DELTA_TEST_01/README.md), con
profilo Osptek stabile e **basso contrasto noto**. Gestione GNSS e refresh
conservati; i test sperimentali di contrasto restano separati.

- [YAML ESPHome](goats_racing_delta_test_01.yaml) e [pacchetto completo](RACING_DELTA_TEST_01/download/RACING_DELTA_TEST_01_ESPHOME.zip).
- [Stato, limiti e integrazioni pendenti](RACING_DELTA_TEST_01/STATO.md).
- [Salvataggio CSV e recupero USB](RACING_DELTA_TEST_01/STORAGE.md).

Le funzioni racing sono verificate in software; resta necessario il collaudo
in pista descritto nelle note. Le versioni precedenti rimangono inalterate.

## Versione **V0.40.5 BOOT FAST + FONT TEST**, per ESP32-S3 con display

riflettivo ST7306 rosso/nero/bianco. Importata dall'archivio
`GOATS_V0405_BOOT_FAST_FONT_TEST_2026_11_03.zip` fornito dall'utente.

I 14 file originali sono conservati senza modifiche nella sottocartella
[GOATS_V0405_BOOT_FAST_FONT_TEST](GOATS_V0405_BOOT_FAST_FONT_TEST/).
Le note originali descrivono anche release precedenti: per lo stato attuale
fare riferimento all'analisi dei sorgenti qui sotto.

## Diagnostico GPS DIAG2: correzione del contatore temporale - OK FUNZIONANTE

[**V0.40.5 GPS DIAG2**](GOATS_V0405_GPS_DIAG2/README.md) corregge il confronto
tra l'orologio Arduino del parser e quello ESPHome della schermata, che poteva
mostrare una falsa interruzione. Conserva gli stessi comandi e lo stesso lettore
GPS della V0.40.5. Il video della prova DIAG1 mostra frame UBX/NAV-PVT intorno
a 25 Hz, senza fix; DIAG2 deve ancora essere provata sull'hardware.
Aprire `goats_42_v0405_gps_diag2.yaml`.
[Pacchetto ESPHome DIAG2](GOATS_V0405_GPS_DIAG2/download/GOATS_V0405_GPS_DIAG2_ESPHOME.zip).

## Diagnostico GPS sulla V0.40.5 funzionante

[**V0.40.5 GPS DIAG1**](GOATS_V0405_GPS_DIAG1/README.md) mantiene la UART,
il configuratore e la sequenza di avvio originali, aggiungendo contatori
sullo schermo accessibili senza tasti. Aprire
`goats_42_v0405_gps_diag1.yaml` con la cartella di supporto affiancata.
[Pacchetto ESPHome con sorgenti e binari USB](GOATS_V0405_GPS_DIAG1/download/GOATS_V0405_GPS_DIAG1_ESPHOME.zip).
Compilazione e confronto software con il riferimento superati; collaudo
hardware ancora da eseguire. La V0.40.5 originale resta invariata.

## Versione allineata a TEST26

Disponibile anche [V0.40.6 TEST26](GOATS_V0406_TEST26/README.md), sviluppata
su richiesta dell'utente: GNSS passivo e logiche/menu della RLCD TEST26,
con driver ST7306 tricolore, quattro pulsanti e microSD SDMMC.
La V0.40.5 originale qui descritta rimane invariata.

## Versione STEP 3B - SMOOTH

Versione con telemetria testata e funzionante. DA correggere in merito al colore
( passare da nero a rosso per i delta) e sfarfallio schermo ancora presente da 
sistemare. TENERE COME BASE

## Apertura del progetto

Copiare nel workspace ESPHome Builder gli YAML di ingresso e le cartelle
omonime di supporto, mantenendoli affiancati:

```text
goats_42_color_v0405_boot_fast_font_test.yaml
GOATS_V0405_BOOT_FAST_FONT_TEST/
goats_42_color_v0406_test26.yaml
GOATS_V0406_TEST26/
```

Ogni YAML punta esclusivamente ai componenti e alle risorse della propria
cartella. Non condividere cartelle generiche `components` fra i progetti.
Per V0.40.6 aprire `goats_42_color_v0406_test26.yaml`.
Per V0.40.5 usare `goats_42_color_v0405_boot_fast_font_test.yaml`.
Il vecchio YAML dentro l'archivio V0.40.5 resta conservato come originale;
per Builder usare l'ingresso esterno con i percorsi aggiornati.

```sh
cd firmware/rlcd-42-3-colori
python -m esphome config goats_42_color_v0405_boot_fast_font_test.yaml
python -m esphome compile goats_42_color_v0405_boot_fast_font_test.yaml
```

Nessun caricamento sul dispositivo viene eseguito dall'importazione.

## Contenuto e comportamento rilevato

| Modulo | Funzione |
|---|---|
| YAML principale | ESP32-S3, flash 16 MB, Arduino, UART e componente locale |
| `goats_spi_diag.cpp/.h` | Driver ST7306 SPI 4 MHz, framebuffer 30.000 byte, layout logico 400x300 su pannello fisico 300x400, menu e pulsanti |
| `goats_font_bitmap.h`, `goats_speed_95.h`, `goats_layout39_font.h` | Font bitmap; etichette piccole a 16px, numeri grandi dedicati |
| `goats_m9n_cfg.h` | Configurazione attiva M9N in RAM, bootstrap baud e richiesta UBX NAV-PVT a 25 Hz |
| `goats_ubx_m9n_ak97_full.h` | Parser UBX/NMEA, stato GNSS e campioni con iTOW mappato sul tempo ESP |
| `goats_laptimer.h` | Traguardo, settori, LAST/BEST, delta e passo gara; dichiarato nelle note derivato da RLCD V1.7.18 |
| `goats_track_catalog.h` | Lettura catalogo GTC3 da NVS e ricerca circuito entro 350 m |
| `goats_lap_storage.h` | Metadati sessione e record per giro in NVS; nessun file CSV o export |
| `__init__.py` | Registrazione del componente e collegamento UART in ESPHome |

### Collegamenti definiti nell'archivio

| Funzione | GPIO |
|---|---|
| ST7306 CS / DC / RESET | 10 / 9 / 8 |
| ST7306 MOSI / SCLK | 11 / 12 |
| GNSS RX ESP / TX ESP | 1 / 2 |
| SU / GIU / INDIETRO / OK | 4 / 5 / 6 / 7, INPUT_PULLUP verso massa |

TE non collegato. Pinout conservato dall'archivio, non verificato su hardware.

Il GPS parte nel YAML a 38400 baud; il codice tenta 38400/9600/115200/230400
per portare il ricevitore a 230400, poi richiede epoche da 40 ms e configura
le costellazioni in RAM. Questa versione trasmette comandi al GNSS;
il progetto 5 pollici transflettivo usa invece ricezione passiva.

Il display aggiorna il cronometro ogni 20 ms e gli elementi ausiliari ogni
400 ms. Si tratta di intervalli richiesti dal loop, non di prestazioni misurate.
L'avvio usa una sequenza a stati ma contiene attese bloccanti nel reset,
nell'inizializzazione LCD e nella configurazione GPS.

## Limiti e incongruenze da conoscere

- Nessun catalogo circuiti è incluso: su un ESP32 nuovo il catalogo NVS
  `goats_tracks/catalog` deve già essere caricato con un mezzo esterno.
  Senza circuito non vengono rilevati giri. Import Manager non implementato.
- Le vecchie note citano LittleFS/CSV, ma il codice corrente salva in
  `goats_laps` su NVS. Il YAML conserva una partizione `goatsfs` da 2 MB
  che questo backend non usa.
- La chiave dei giri usa solo gli 8 bit bassi del numero giro: nella stessa
  sessione i nomi si ripetono ogni 256 giri e possono sovrascrivere record.
- I commit NVS avvengono durante l'elaborazione dei campioni: il loro impatto
  sui tempi di acquisizione va misurato.
- YAML e nome archivio indicano V0.40.5; la schermata Info indica V0.40.4
  e diversi messaggi diagnostici V0402. Conservati per mantenere l'importazione
  identica all'originale; da allineare in una successiva revisione.
- Il motore ignora il parametro `gnss_itow_ms`, ma riceve `now_ms` ricavato
  dal parser tramite mappatura dell'iTOW: non è corretto descriverlo come
  del tutto indipendente dal tempo GNSS. Non è presente interpolazione
  temporale dell'attraversamento della linea.
- Non sono presenti export USB/Manager, logging GNSS completo a 25 Hz,
  microSD, Wi-Fi o OTA. Le note indicano anche la terminazione automatica
  dopo 60 secondi come non ancora portata.

## Verifiche dell'importazione — 13/11/2026

- Integrità ZIP e corrispondenza byte per byte dei 14 file originali verificate.
- Analisi statica di configurazione, dipendenze locali, pinout e moduli.
- ESPHome non installato nell'ambiente di importazione: validazione ESPHome,
  compilazione/link ESP32 e prove hardware non eseguiti.
- Le note dell'archivio dichiarano questa variante non compilata né provata
  su hardware. Il progetto è sperimentale e non viene dichiarato pronto gara.
