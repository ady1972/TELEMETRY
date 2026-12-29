# GOATS RT - Telemetria Kart

Sistema di telemetria e cronometraggio GPS per kart.

## Ultimi firmware — Sorgenti e download

Ultime versioni presenti nel repository per ciascun dispositivo.
Il link **Scarica ESPHome (ZIP)** avvia il download diretto del progetto completo
(YAML, componenti e risorse) da estrarre nel workspace ESPHome. I binari
applicativi e gli ZIP per il Manager sono indicati separatamente.

| Dispositivo / componente | Ultima versione | ESPHome / sorgenti e istruzioni | Binari / Manager | Stato |
| --- | --- | --- | --- | --- |
| Guition 4.3 | RC3.4.1 PitWall USB UI1 | [Scarica ESPHome (ZIP)](https://raw.githubusercontent.com/ady1972/TELEMETRY/main/firmware/guition-43/goats_guition_43_rc3_4_1_pitwall/download/GOATS_GUITION_43_RC3_4_1_PITWALL_UI1_ESPHOME.zip) · [File del firmware](firmware/guition-43/goats_guition_43_rc3_4_1_pitwall/) · [Note](firmware/guition-43/README.md) | [BIN applicativo](https://raw.githubusercontent.com/ady1972/TELEMETRY/main/firmware/guition-43/usb/GOATS-GUITION_43-RC3.4.1-UI1.bin) · [Manifesto SHA-256](firmware/guition-43/usb/GOATS-GUITION_43-RC3.4.1-UI1.json) | Versione ufficiale con interfaccia Racing aggiornata. Collaudo display da completare. |
| RLCD 4.2 monocromatico | RC3.9.9-PitWall · cron-C | [Scarica ESPHome (ZIP)](https://raw.githubusercontent.com/ady1972/TELEMETRY/main/firmware/rlcd-42/GOATS_RLCD_RC3_9_6_PITWALL_CRON_C/download/GOATS-RLCD-42-cron-C-sorgenti.zip) · [Istruzioni](firmware/rlcd-42/GOATS_RLCD_RC3_9_6_PITWALL_CRON_C/LEGGIMI.md) | [BIN applicativo](https://raw.githubusercontent.com/ady1972/TELEMETRY/main/firmware/rlcd-42/GOATS_RLCD_RC3_9_6_PITWALL_CRON_C/download/GOATS-RLCD-42-cron-C.app.bin) · [ZIP Manager signed-v4](https://raw.githubusercontent.com/ady1972/TELEMETRY/rc3-usb-packages/signed-v4/RLCD_MONO_42/pitwall/GOATS-RLCD_MONO_42-RC3.9.9-PitWall.zip) · [SHA-256](firmware/rlcd-42/GOATS_RLCD_RC3_9_6_PITWALL_CRON_C/download/SHA256SUMS.txt) | Cronometraggio C per giri e settori con ripiego B. Indicazioni KEY e BOOT al bordo inferiore. Collaudo in pista da completare. |
| Osptek RLCD 4.2 touch — PINOUT_V2 | V1.0.0 | [Scarica ESPHome (ZIP)](https://raw.githubusercontent.com/ady1972/TELEMETRY/main/firmware/osptek-rlcd-42-touch/GOATS_OSPTEK_V100/download/GOATS_OSPTEK_V100_ESPHOME.zip) · [File del firmware](firmware/osptek-rlcd-42-touch/GOATS_OSPTEK_V100/) · [Istruzioni e cablaggio](firmware/osptek-rlcd-42-touch/README.md) | [BIN factory](https://raw.githubusercontent.com/ady1972/TELEMETRY/main/firmware/osptek-rlcd-42-touch/GOATS_OSPTEK_V100/download/GOATS_OSPTEK_V100.factory.bin) · [ZIP Manager signed-v4](https://raw.githubusercontent.com/ady1972/TELEMETRY/rc3-usb-packages/signed-v4/OSPTEK_TOUCH_42/pinout-v2/GOATS-OSPTEK_TOUCH_42-1.0.0.zip) · [SHA-256](firmware/osptek-rlcd-42-touch/GOATS_OSPTEK_V100/download/SHA256SUMS.txt) | Nuovo cablaggio PINOUT_V2; compilazione e download Manager verificati, collaudo hardware da eseguire. |
| RLCD 4.2 a tre colori | RACING DELTA TEST 02 OSPTEK BOLD | [Scarica ESPHome (ZIP)](https://raw.githubusercontent.com/ady1972/TELEMETRY/main/firmware/rlcd-42-3-colori/RACING_DELTA_TEST_02_OSPTEK_BOLD/download/RACING_DELTA_TEST_02_OSPTEK_BOLD_ESPHOME.zip) · [File del firmware](firmware/rlcd-42-3-colori/RACING_DELTA_TEST_02_OSPTEK_BOLD/) · [Istruzioni](firmware/rlcd-42-3-colori/RACING_DELTA_TEST_02_OSPTEK_BOLD/README.md) | Binari USB inclusi nello ZIP ESPHome | Variante sperimentale; leggibilità e stabilità da validare sul dispositivo. |
| 5 pollici transflettivo | GPS DIAG3 / V0.1.0 | [Scarica ESPHome (ZIP)](https://raw.githubusercontent.com/ady1972/TELEMETRY/main/firmware/5%20pollici%20transflettivo/GOATS_5_GPS_DIAG3/download/GOATS_5_GPS_DIAG3_ESPHOME.zip) · [File del firmware](firmware/5%20pollici%20transflettivo/GOATS_5_GPS_DIAG3/) · [Istruzioni](firmware/5%20pollici%20transflettivo/GOATS_5_GPS_DIAG3/README.md) | BIN factory incluso nello ZIP ESPHome · [SHA-256](firmware/5%20pollici%20transflettivo/GOATS_5_GPS_DIAG3/download/SHA256SUMS.txt) | Diagnostico GPS, senza cronometraggio o sessioni; collaudo GNSS e display da eseguire. |
| Manager Windows | V5.4.15.39 | [Progetto Windows](windows/v5.4.15.39-burst4/) · [Note di rilascio](windows/v5.4.15.39-burst4/README.md) | [Scarica ZIP](https://raw.githubusercontent.com/ady1972/TELEMETRY/main/windows/GOATS-RT-Manager-Windows-V5.4.15.39.zip) · [SHA-256](windows/GOATS-RT-Manager-Windows-V5.4.15.39.zip.sha256) | Pacchetto ufficiale. |

Per ESPHome scaricare ed estrarre **tutto lo ZIP**, tenendo lo YAML e la
relativa cartella di supporto affiancati. Aprire lo YAML in ESPHome Builder
e scegliere **Installa** per compilare e installare via USB.
Per Osptek V1.0.0 seguire il cablaggio **PINOUT_V2**; le versioni per il
cablaggio precedente sono descritte nell'indice del dispositivo.
Le sezioni dedicate alle release precedenti più sotto restano come storico.

**[Guida PDF · Firma e pubblicazione di un nuovo firmware USB](Firma-firmware-GOATS.pdf)** · Procedura PowerShell per il catalogo `signed-v4`, con esempio Guition 4.3 ID1.

## Sviluppo del cronometraggio GNSS

| Metodo | Come assegna il tempo al passaggio |
| --- | --- |
| **A** | Usa il clock monotono locale dell’ESP32 al rilevamento o alla conferma dell’attraversamento. Dipende da quando il firmware elabora il campione. |
| **B** | Usa l’iTOW di UBX NAV-PVT del campione di attraversamento. Il passaggio è datato all’epoca GNSS del campione, con una cadenza nominale di 40 ms a 25 Hz. |
| **C** | Stima l’iTOW all’intersezione con la linea tra due campioni GNSS validi, nella stessa sequenza e distanti al massimo 80 ms. L’interpolazione in doppia precisione conserva la frazione di millisecondo fino alla conversione per display e archivio. |

Nel prototipo Guition Precision Pista R1, A era il tempo ufficiale e B e C
servivano al confronto nei log. [Note del prototipo Guition](https://github.com/ady1972/TELEMETRY/tree/ffad9e1d3ad951ee16346a9bad1d96bd33a1793c/firmware/guition-43/sperimentale/precision-pista-r1)

In **RC3.9.9-PitWall · cron-C**, C è la base ufficiale per giri e settori.
Se manca un passaggio C valido, l’intero giro usa B quando tutti i riferimenti
B sono disponibili. Altrimenti il giro è invalido. Il delta live confronta
giro corrente e riferimento sulla stessa base temporale.


## Manager Windows ufficiale

**[Scarica GOATS RT Manager Windows V5.4.15.39](https://raw.githubusercontent.com/ady1972/TELEMETRY/main/windows/GOATS-RT-Manager-Windows-V5.4.15.39.zip)** · [SHA-256](https://raw.githubusercontent.com/ady1972/TELEMETRY/main/windows/GOATS-RT-Manager-Windows-V5.4.15.39.zip.sha256) · [Note di rilascio](https://github.com/ady1972/TELEMETRY/blob/main/windows/v5.4.15.39-burst4/README.md)

Estrai lo ZIP e avvia `AVVIA_GOATS_RT_MANAGER_V5.bat`. Lo ZIP include già [goats_project.json](https://raw.githubusercontent.com/ady1972/TELEMETRY/main/goats_project.json) per Account GOATS e aggiornamenti firmware.

## Registro GOATS e aggiornamenti USB

[Manager Windows V5.4.15.35](windows/v5.4.15.35-burst4/README.md) · [Firmware RLCD RC3.9.6-PitWall](firmware/rlcd-42/GOATS_RLCD_RC3_9_6_PITWALL/LEGGIMI.md) · [Registro 1.6, installazione e cronologia](registry/README.md)

Per distribuire il Manager configurato usa la procedura del registro. Il pacchetto generico non include la configurazione Supabase. RC3.9.6-PitWall è disponibile localmente nel Manager. La pubblicazione online richiede ancora la firma signed-v4.

## RLCD monocromatico — Canale di collaudo USB

Il [Manager Windows V5.4.15.20](https://raw.githubusercontent.com/ady1972/TELEMETRY/rc3-usb-packages/GOATS-RT-Manager-Windows-V5.4.15.20.zip)
scarica il firmware dal catalogo firmato RLCD, a partire da
[RC3.3](firmware/rlcd-42/README.md), e avvia il riavvio dopo la verifica della scrittura.

## RC3.2 RLCD monocromatico — Collaudo USB

- [Firmware RLCD RC3.2](firmware/rlcd-42/README.md)
- [GOATS RT Manager Windows V5.4.15.19](https://raw.githubusercontent.com/ady1972/TELEMETRY/rc3-usb-packages/GOATS-RT-Manager-Windows-V5.4.15.19.zip)

## RC3.2 GUITION — Collaudo USB

Il [Manager Windows V5.4.15.19](windows/old%20versions/v5.4.15.19-burst4/) scarica RC3.2
per il GUITION 4.3. [Dettagli e firmware](firmware/guition-43/README.md).

## RC3.1 — Versione precedente

RC3.1 ripristina il riconoscimento del traguardo sul Guition quando il riepilogo
dopo il salvataggio si chiude da solo. Entrambi i firmware si aggiornano via USB
dal Manager. Le build e i test software sono passati. Il collaudo sui dispositivi
resta da fare. [Guida USB e risultati delle prove](docs/RC3_USB.md).

## Applicazioni

I progetti completi sono organizzati per piattaforma e versione:

- [GOATS Mobile — Android V0.2.3](mobile/v0.2.3/README.md): sessioni e circuiti
  nella stessa cartella cloud del PC.
- GOATS Windows include aggiornamento firmware USB, sincronizzazione delle
  sessioni, configurazione GNSS e replay fino a 10x.
  [Manager V5.4.15.37](windows/v5.4.15.37-burst4/README.md).

[Guida alla cartella cloud comune](docs/CLOUD_SYNC_MOBILE_WINDOWS.md).

Gli indici [mobile/](mobile/README.md) e [windows/](windows/README.md)
raccolgono le versioni disponibili, ciascuna con sorgenti e dipendenze propri.

## Hardware
- Guition 4.3" ESP32-S3
- RLCD 4.2" ESP32-S3
- RLCD 4.2" ST7306 a tre colori: rosso, nero e bianco
- Display transflettivo 5" RGB 800x480, ESP32-S3, non touch
- Ricevitore GNSS MG-902 / u-blox M9N
- Acquisizione GPS UBX a 25 Hz

## Firmware

Per versioni correnti, sorgenti e download consultare la
[tabella all'inizio della pagina](#ultimi-firmware--sorgenti-e-download).
Gli indici dei dispositivi raccolgono anche le versioni precedenti:

- [Guition 4.3](firmware/guition-43/README.md)
- [RLCD 4.2 monocromatico](firmware/rlcd-42/README.md)
- [Osptek RLCD 4.2 touch](firmware/osptek-rlcd-42-touch/README.md)
- [RLCD 4.2 a tre colori](firmware/rlcd-42-3-colori/README.md)
- [5 pollici transflettivo](firmware/5%20pollici%20transflettivo/README.md)


RC1 recepisce l’allineamento di tempi e funzionamento riferito dall’utente
nell’ultimo test comparativo, comunicato il 13/11/2026; le anomalie di data/ora restano
da collaudare in RC2.

## Workspace ESPHome Builder

Gli ingressi dei progetti nuovi seguono il layout del Guition 4.3: YAML nella
radice del workspace, componenti e risorse in una cartella dedicata per versione.
Copiare da `firmware/rlcd-42-3-colori` e `firmware/5 pollici transflettivo`
gli YAML e le rispettive cartelle `GOATS_*` nello stesso workspace:

```text
workspace/
  goats_42_color_v0405_boot_fast_font_test.yaml
  GOATS_V0405_BOOT_FAST_FONT_TEST/
  goats_42_color_v0406_test26.yaml
  GOATS_V0406_TEST26/
  goats_5_transflettivo.yaml
  goats_5_transflettivo_display_test.yaml
  GOATS_5_TRANSFLETTIVO_V010/
```

La variante display 5 pollici include anche lo YAML base: tenerli entrambi
nel workspace. I sorgenti, il pinout e le logiche dei firmware restano invariati.

## Roadmap

Le tre correzioni di [ROADMAP.md](ROADMAP.md) sono implementate in RC2:
orario Europe/Rome, nomi `TA06NO01.CSV` e data effettiva nei dettagli.
Prove hardware previste dall'utente nella settimana 16–22 novembre 2026.

Per il piano di collaudo dell'aggiornamento USB e della ripartenza sullo stesso
circuito consultare la [guida RC3.1](docs/RC3_USB.md).

## RC2.1 — candidato da collaudare

Le configurazioni RC2 identificano ora la revisione RC2.1: aggiungono
**Modalità schermata → DELTA / LAP TIME**, con scambio dei due valori e delle
etichette nella schermata racing e preferenza salvata ai successivi avvii.
Includono la correzione della ripartenza RLCD e del filtro delta Guition,
oltre alla diagnostica della lentezza di salvataggio ancora da misurare.
Dettagli e piano di prova: [Modalità schermata](docs/MODALITA_SCHERMATA.md).
Nessun collaudo hardware o flash eseguito in questa preparazione.

## RC2.2 — riepilogo dei giri

RLCD e Guition mostrano tempo, velocità massima e media per ogni giro,
con BEST evidenziato. Su Guition i settori non compaiono più nel riepilogo.
Su RLCD la massima dei nuovi giri è conservata dopo il riavvio; i vecchi
archivi senza questo dato mostrano --. Dettagli e prove:
[Riepilogo sessioni RC2.2](docs/RIEPILOGO_SESSIONI_RC2.md).

## Sviluppo
- ESPHome
- Codex per analisi e modifiche ai sorgenti
- GitHub per versionamento e backup

## Regole
- Preservare sempre le versioni stabili.
- Non modificare i parametri GNSS senza autorizzazione.
- Compilare e testare ogni nuova versione.
