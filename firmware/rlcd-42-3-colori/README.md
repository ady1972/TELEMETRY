# GOATS RT — RLCD 4.2 a tre colori

## RACING DELTA TEST 01 — base funzionante, basso contrasto noto

[Base funzionante di riferimento](RACING_DELTA_TEST_01/README.md), designata dall’utente il 1 dicembre 2026. Profilo Osptek stabile, basso contrasto noto.
[Stato e integrazioni pendenti](RACING_DELTA_TEST_01/STATO.md). Basata sulla STEP3N:
DELTA predefinita, avvisi originali post-giro/BEST LAP, AUTO SESSION con
timeout 60 s e riarmo. Nessuna modifica a profilo LCD, contrasto, refresh o GNSS.
Nuovi CSV riepilogativi dei soli giri, archivio flash esistente da 2 MiB
senza formattazione; downloader USB da PC incluso. I CSV non contengono
tracce GPS e richiedono un lettore di riepiloghi, non l'importatore cartografico.

[YAML ESPHome](goats_racing_delta_test_01.yaml) ·
[ZIP completo](RACING_DELTA_TEST_01/download/RACING_DELTA_TEST_01_ESPHOME.zip) ·
[Changelog](RACING_DELTA_TEST_01/CHANGELOG.md).
Build e test software distinti dal collaudo hardware, ancora necessario.

## RC3.3 STEP3H — delta rossi e cronometro corrente

[STEP3H](GOATS_DIAG3_RC33_STEP3H_RACING/README.md) sostituisce con il rosso
il fondo nero dei delta negativi. Il tempo corrente resta visibile e avanza
durante il lampeggio post-giro, usando il clock monotono UI già presente;
tempi registrati, settori e GNSS restano invariati. Compilazione e test software
passati, prova hardware da eseguire. Sfarfallio noto lasciato in sospeso.

[YAML Racing FULL](goats_42_diag3_rc33_step3h_racing.yaml) ·
[YAML Info GPS FULL](goats_42_diag3_rc33_step3h_diag.yaml) ·
[ZIP ESPHome](GOATS_DIAG3_RC33_STEP3H_RACING/download/GOATS_DIAG3_RC33_STEP3H_RACING_ESPHOME.zip).
La [STEP3B originale è pubblicata come base di riferimento](https://github.com/ady1972/TELEMETRY/releases/tag/rlcd-rc33-step3b-smooth-base),
con note sul cambio colore richiesto e sullo sfarfallio ancora presente.

## RC3.3 STEP3G — calcoli del core riutilizzati senza approssimazioni

[STEP3G](GOATS_DIAG3_RC33_STEP3G_CORELOAD/README.md) riusa i coseni degli
argomenti double identici in AUTO/proiezioni, mantenendo ogni campione a 25 Hz
ed ogni regola RC3.3. Replay STEP3F/cache off/cache on: stessi stati e CSV
byte per byte, meno valutazioni cos. Diagnostica con tempo core medio/massimo.
Riscontro precedente: CORE_ONLY sfarfalla meno ma sfarfalla; TE confermato non
collegato e non usato. Efficacia sul pannello ancora da verificare.

[YAML FULL CACHE](goats_42_diag3_rc33_step3g_coreload.yaml) ·
[YAML riferimento senza cache](goats_42_diag3_rc33_step3g_coreload_reference.yaml) ·
[ZIP ESPHome](GOATS_DIAG3_RC33_STEP3G_CORELOAD/download/GOATS_DIAG3_RC33_STEP3G_CORELOAD_ESPHOME.zip).
Factory FULL CACHE / Info GPS; inclusi anche CORE_ONLY e Racing FULL.

## RC3.3 STEP3F — flash e Manager separati

[STEP3F](GOATS_DIAG3_RC33_STEP3F_BACKEND/README.md) aggiunge STORE_ONLY
(core+flash senza Manager) e USB_ONLY (core+Manager senza telemetria flash).
Riscontro utente: GPS_ONLY stabile dopo il fix, FULL con leggero sfarfallio.
Prima prova STORE_ONLY, stessa Info GPS/LPM; nuovi contatori RAM delle scritture
W e delle prenotazioni ID. Il backend FULL conserva record, CSV e protocollo.

[YAML CORE+FLASH, prima prova](goats_42_diag3_rc33_step3f_backend.yaml) ·
[YAML CORE+USB](goats_42_diag3_rc33_step3f_backend_usb.yaml) ·
[YAML FULL](goats_42_diag3_rc33_step3f_backend_full.yaml) ·
[ZIP ESPHome](GOATS_DIAG3_RC33_STEP3F_BACKEND/download/GOATS_DIAG3_RC33_STEP3F_BACKEND_ESPHOME.zip).
Il factory incluso e' STORE_ONLY / Info GPS. Riscontri successivi: sfarfallio
anche in STORE_ONLY (REC=0/W=0) e USB_ONLY; prossimo confronto CORE_ONLY nella
stessa STEP3F. Binari/ZIP invariati; causa ancora da identificare.

## RC3.3 STEP3E — isolamento software dopo il fix

[STEP3E](GOATS_DIAG3_RC33_STEP3E_POSTFIX/README.md) confronta GPS_ONLY,
CORE_ONLY e FULL mantenendo ricezione GPS, pilotaggio LPM e schermata uguali.
Riscontro utente: lo sfarfallio inizia dopo il fix e permane in entrambe le
fasi STEP3D. Il primo profilo esclude core RC3.3, registrazione e Manager ma
mantiene il fix e i dati reali a 25 Hz; parte direttamente in Info GPS.

[YAML GPS ONLY, prima prova](goats_42_diag3_rc33_step3e_postfix.yaml) ·
[YAML CORE ONLY](goats_42_diag3_rc33_step3e_postfix_core.yaml) ·
[YAML FULL](goats_42_diag3_rc33_step3e_postfix_full.yaml) ·
[ZIP ESPHome](GOATS_DIAG3_RC33_STEP3E_POSTFIX/download/GOATS_DIAG3_RC33_STEP3E_POSTFIX_ESPHOME.zip).
Il factory incluso e' GPS ONLY; presente anche lo YAML Racing FULL. Prova
diagnostica da collaudare, non una correzione dichiarata dello sfarfallio.

## RC3.3 STEP3D — diagnosi dello sfarfallio, LPM

[STEP3D](GOATS_DIAG3_RC33_STEP3D_FLICKER/README.md) alterna automaticamente
10 s senza traffico LCD dopo un'immagine e 10 s di riscrittura della stessa
immagine. Mantiene LPM STEP3B, GPS, telemetria e Manager. Serve a distinguere
lo sfarfallio presente senza scritture da quello associato all'invio.

[YAML test A/B](goats_42_diag3_rc33_step3d_flicker.yaml) ·
[YAML Racing LPM](goats_42_diag3_rc33_step3d_flicker_racing.yaml) ·
[ZIP ESPHome](GOATS_DIAG3_RC33_STEP3D_FLICKER/download/GOATS_DIAG3_RC33_STEP3D_FLICKER_ESPHOME.zip).
Il binario factory incluso parte nel test A/B. Diagnosi da collaudare, non
correzione dichiarata. Riscontro utente: HPM STEP3C riduce la leggibilita' e
non elimina lo sfarfallio; tornando LPM i caratteri tornano OK ma il difetto resta.

## RC3.3 STEP3C HPM — prova contro lo sfarfallio

[STEP3C](GOATS_DIAG3_RC33_STEP3C_HPM/README.md) verifica il passaggio da LPM
8 Hz a HPM 51 Hz nominali dopo la segnalazione di sfarfallio sulla STEP3B.
La scansione interna cambia una sola volta all'avvio; invio Racing ogni 125ms,
GPS, layout, core, flash e Manager sono conservati. Consumo da verificare.

[YAML Racing](goats_42_diag3_rc33_step3c_hpm.yaml) ·
[YAML prova da fermo](goats_42_diag3_rc33_step3c_hpm_test.yaml) ·
[ZIP ESPHome](GOATS_DIAG3_RC33_STEP3C_HPM/download/GOATS_DIAG3_RC33_STEP3C_HPM_ESPHOME.zip).
`lcd_high_power: false` ripristina la sequenza LCD STEP3B per confronto.
Efficacia sullo sfarfallio e continuita' GPS da collaudare sulla scheda.

## RC3.3 STEP3B SMOOTH — velocita' e tempo

[STEP3B](GOATS_DIAG3_RC33_STEP3B_SMOOTH/README.md) porta LPM da 1 a 8 Hz
nominali e richiede il ciclo rapido ESPHome soltanto durante il flusso SPI,
conservando lettura GPS fra i blocchi e tutto il core/Manager STEP3.
Racing richiesta ogni 125ms, nessun cambio font/layout. Orologio di prova
nello YAML test e tempo invio UI in diagnostica.

[YAML Racing](goats_42_diag3_rc33_step3b_smooth.yaml) ·
[YAML prova da fermo](goats_42_diag3_rc33_step3b_smooth_test.yaml) ·
[ZIP ESPHome](GOATS_DIAG3_RC33_STEP3B_SMOOTH/download/GOATS_DIAG3_RC33_STEP3B_SMOOTH_ESPHOME.zip).
Compilazione e simulazioni passate; fluidita' e continuita' GPS da collaudare.

## RC3.3 STEP3A LCD — prova allineamento

La foto mostra tratti dei caratteri spostati/sdoppiati.
[STEP3A LCD](GOATS_DIAG3_RC33_STEP3A_LCD/README.md) verifica la compensazione
XDE con ordine pagine MY=1: un solo bit LCD cambia, font/core/GPS/Manager
restano STEP3. Include una pagina con pattern da 1 px per il collaudo.

[YAML Racing](goats_42_diag3_rc33_step3a_lcd.yaml) ·
[YAML pagina test](goats_42_diag3_rc33_step3a_lcd_test.yaml) ·
[ZIP ESPHome](GOATS_DIAG3_RC33_STEP3A_LCD/download/GOATS_DIAG3_RC33_STEP3A_LCD_ESPHOME.zip).
Compilazione e test software superati; efficacia sul pannello da confermare.

## DIAG3 + RC3.3 STEP3 — primo test telemetria/Manager

[STEP3](GOATS_DIAG3_RC33_STEP3/README.md) aggiunge cataloghi USB persistenti,
AUTO circuito RC3.3 e traccia GPS nella flash interna gia' riservata (nessuna SD).
Compatibile con elenco/download CSV BURST4 del Manager Windows, verificato
con il codice reale V5.4.15.20. Include comando banco per traccia libera/STOP.
Racing e flusso LCD sono STEP2A; UART/configuratore/parser restano DIAG3.

[YAML Racing](goats_42_diag3_rc33_step3.yaml) ·
[YAML diagnostica](goats_42_diag3_rc33_step3_diag.yaml) ·
[ZIP ESPHome](GOATS_DIAG3_RC33_STEP3/download/GOATS_DIAG3_RC33_STEP3_ESPHOME.zip).
Compilazione/test software superati; USB/flash/GPS da provare sulla scheda.
Capacita' di prova: circa 43 minuti totali a 25Hz, massimo 64 sessioni,
nessuna sovrascrittura automatica. Dettagli/limiti nel README del progetto.

## DIAG3 + RC3.3 STEP2A — correzione LCD

La foto dello STEP2 mostra testi frammentati e blocchi di colonne spostati.
[STEP2A](GOATS_DIAG3_RC33_STEP2A/README.md) elimina le finestre LCD parziali:
usa la finestra completa della DIAG3, con un solo flusso RAMWR suddiviso
in blocchi e poll GPS tra i blocchi. Renderer/font/core/GNSS invariati.

[YAML Racing](goats_42_diag3_rc33_step2a.yaml) ·
[YAML diagnostica](goats_42_diag3_rc33_step2a_diag.yaml) ·
[ZIP ESPHome](GOATS_DIAG3_RC33_STEP2A/download/GOATS_DIAG3_RC33_STEP2A_ESPHOME.zip).
STEP2A compilato; esito grafico e GPS da confermare sulla scheda.

## DIAG3 + RC3.3 STEP2 — schermata Racing

**DIAG3 e STEP1 confermati sulla scheda dall'utente il 26/11/2026.**
[STEP2](GOATS_DIAG3_RC33_STEP2/README.md) aggiunge la Racing RC3.3 al percorso
GPS verificato: tempo giro/settori in alto, delta/BEST a sinistra, velocita'
a destra, GPS/HDOP/circuito in basso. Nessuno splash o SD.
BOOT breve commuta DIAG3/Racing, BOOT lungo commuta LAP TIME/DELTA in RAM.
Disponibile anche uno YAML con avvio diretto in diagnostica.

[YAML Racing](goats_42_diag3_rc33_step2.yaml) ·
[YAML diagnostica](goats_42_diag3_rc33_step2_diag.yaml) ·
[ZIP sorgenti e binario USB](GOATS_DIAG3_RC33_STEP2/download/GOATS_DIAG3_RC33_STEP2_ESPHOME.zip) ·
[Anteprima software](GOATS_DIAG3_RC33_STEP2/preview/racing_lap_time.png).
STEP2 compilato e verificato via software; la foto del dispositivo mostra difetti grafici. Usare STEP2A.

## DIAG3 + RC3.3 STEP1 — primo blocco del motore

La DIAG3 e' confermata dall'utente come funzionante.
[STEP1](GOATS_DIAG3_RC33_STEP1/README.md) mantiene quel progetto e collega
i NAV-PVT al motore RC3.3, al riconoscimento circuiti e allo stato sessione/velocita'
in RAM. La pagina resta DIAG3 con velocita' 60px e contatore CORE.
Nessun nuovo avvio USB, SD, archivi o renderer Racing.

[YAML ESPHome](goats_42_diag3_rc33_step1.yaml) ·
[ZIP sorgenti e binario USB](GOATS_DIAG3_RC33_STEP1/download/GOATS_DIAG3_RC33_STEP1_ESPHOME.zip).
Compilazione e test software superati; GPS confermato sulla scheda dall’utente il 26/11/2026.


## GPS DIAG3 — satelliti, HDOP, velocita' e stabilita'

[Diagnostico standalone basato sulla DIAG2 funzionante](GOATS_V0405_GPS_DIAG3/README.md).
VISTI/USATI/HDOP e velocita' grande a 60 px sempre visibili, tipo fix, continuita', interruzioni e
passo iTOW; valori scaduti sostituiti da --. UART, configuratore e parser
identici alla DIAG2. Nessun componente Racing RC3.3 o SD introdotto.

[YAML ESPHome](goats_42_v0405_gps_diag3.yaml) ·
[ZIP sorgenti e binario USB](GOATS_V0405_GPS_DIAG3/download/GOATS_V0405_GPS_DIAG3_ESPHOME.zip).
Compilazione e test software superati; nuova versione da provare sul dispositivo.
La DIAG2 rimane conservata per confronto.


Versione **V0.40.5 BOOT FAST + FONT TEST**, per ESP32-S3 con display
riflettivo ST7306 rosso/nero/bianco. Importata dall'archivio
`GOATS_V0405_BOOT_FAST_FONT_TEST_2026_11_03.zip` fornito dall'utente.

I 14 file originali sono conservati senza modifiche nella sottocartella
[GOATS_V0405_BOOT_FAST_FONT_TEST](GOATS_V0405_BOOT_FAST_FONT_TEST/).
Le note originali descrivono anche release precedenti: per lo stato attuale
fare riferimento all'analisi dei sorgenti qui sotto.

## Diagnostico GPS DIAG2: correzione del contatore temporale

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
