# GOATS RLCD 4.2"

## RC3.9.8-PitWall · cron-C

Build sperimentale per RLCD 4,2″ monocromatico, basata su RC3.9.6-PitWall.
Sul display compare **RC3.9.6-PitWall-cron-C**. Nel Manager seleziona
**RC3.9.8-PitWall** tra le versioni PitWall disponibili.

La variante **C** è il cronometro ufficiale quando tutti i passaggi del giro
sono validi. Interpola in doppia precisione l’iTOW di due campioni GNSS
distanti al massimo 80 ms, usando il punto di intersezione con il segmento
del traguardo o del settore. Se manca un riferimento C, il giro e tutti i
suoi settori passano a **B**, basato sull’iTOW del campione di attraversamento.
Un giro con riferimenti B incompleti è invalido. Il delta live confronta il
giro corrente e la traccia del Best Lap sulla stessa base temporale.

Il BIN per il flash manuale include le indicazioni **KEY / BOOT** in una fascia
separata al bordo inferiore dei menu. Il pacchetto del Manager corrisponde
alla pubblicazione firmata precedente della stessa versione.

[Guida e flash manuale](GOATS_RLCD_RC3_9_6_PITWALL_CRON_C/LEGGIMI.md) ·
[BIN applicativo](GOATS_RLCD_RC3_9_6_PITWALL_CRON_C/download/GOATS-RLCD-42-cron-C.app.bin) ·
[ZIP sorgenti](GOATS_RLCD_RC3_9_6_PITWALL_CRON_C/download/GOATS-RLCD-42-cron-C-sorgenti.zip) ·
[SHA256](GOATS_RLCD_RC3_9_6_PITWALL_CRON_C/download/SHA256SUMS.txt)


## RC3.9.6-PitWall — Informazioni dispositivo e sincronizzazione USB

[Configurazione ESPHome](goats_rlcd_rc3_9_6_pitwall.yaml) · [Istruzioni](GOATS_RLCD_RC3_9_6_PITWALL/LEGGIMI.md) · [Registro 1.6](../../registry/README.md)

Il Manager include il binario applicativo locale con verifica SHA-256. Pubblicazione firmata online in attesa della chiave signed-v4. Collaudo fisico da completare.

## RC3.9.5-PitWall — Navigazione delle opzioni

In Modalità schermata, Circuiti, Sessioni, Giri e Info GPS è disponibile
**INDIETRO**. Selezionarla con KEY e confermare con BOOT. La pressione
lunga di BOOT risale allo stesso menu precedente.
[Configurazione ESPHome](goats_rlcd_rc3_9_5_pitwall.yaml) ·
[Pacchetto USB firmato per Manager con signed-v3](GOATS-RLCD_MONO_42-RC3.9.5-PitWall.zip).


## RC3.9.4-PitWall — Fino a quattro telefoni

Il menu **Bluetooth** permette di associare fino a quattro telefoni Android
e di rimuoverli singolarmente. La telemetria riceve da un telefono alla volta.
Con PitWall attivo sui telefoni prima della gara, alla perdita del collegamento
un altro telefono associato può subentrare automaticamente.

[Configurazione ESPHome](goats_rlcd_rc3_9_4_pitwall.yaml) ·
[Pacchetto USB firmato](GOATS-RLCD_MONO_42-RC3.9.4-PitWall.zip) ·
[Manager V5.4.15.23](../../windows/old%20versions/v5.4.15.23-burst4/README.md).

## RC3.8-PitWall — Layout Gara e aggiornamento USB

Delta giro a tutta larghezza, settori e distacchi in due fasce, tempi e
velocità in basso. In Qualifica, **POSIZIONE QUALIFICA**.
[Configurazione ESPHome](goats_rlcd_rc3_8_pitwall.yaml) ·
[Download USB da GitHub con Manager V5.4.15.22](../../windows/old%20versions/v5.4.15.22-burst4/README.md).

## RC3.7-PitWall — Qualifica e Gara

Layout a metà schermo, **GAP POLE** in Qualifica e distacchi davanti/dietro
in Gara. [Configurazione ESPHome](goats_rlcd_rc3_7_pitwall.yaml) ·
[Comandi e dati PitWall](GOATS_RLCD_RC3_7_PITWALL/LEGGIMI.md).

## RC3.6-PitWall — Distacchi live via BLE

Firmware per GOATS RLCD 4.2” monocromatico. **QUALIFICHE** mostra posizione e
distacco dal leader. **GARA** mostra posizione e distacchi da chi precede e da
chi segue. Il lap timer calcola delta, tempi giro e settori con la sua telemetria GNSS.
Con PitWall 0.6.8 e PitWall Pilota 1.3 sono disponibili tutti i campi BLE.

[ZIP completo per ESPHome](GOATS_RLCD_RC3_6_PITWALL/download/GOATS_RLCD_RC3_6_PITWALL_2_ESPHOME.zip) ·
[Binari e checksum](GOATS_RLCD_RC3_6_PITWALL/download/) ·
[Configurazione ESPHome](goats_rlcd_rc3_6_pitwall.yaml) ·
[Istruzioni](GOATS_RLCD_RC3_6_PITWALL/LEGGIMI.md).
Compilazione verificata. Collaudo su telefono e lap timer da eseguire.

La revisione precedente resta disponibile come
[ZIP RC3.6-PitWall](GOATS_RLCD_RC3_6_PITWALL/download/GOATS_RLCD_RC3_6_PITWALL_ESPHOME.zip).

## RC3.6 — Eliminazione di un circuito dal laptimer

In **Circuiti**, premere BOOT su un circuito e scegliere **Cancella**.
La cancellazione dal catalogo locale richiede una conferma.
[ZIP completo per ESPHome](GOATS_RLCD_RC3_6/download/GOATS_RLCD_RC3_6_ESPHOME.zip) ·
[Configurazione ESPHome](goats_rlcd_rc3_6.yaml) ·
[Istruzioni e comandi](GOATS_RLCD_RC3_6/LEGGIMI.md).

## RC3.5 — Conferma circuito

Dall’elenco **Circuiti**, BOOT apre le opzioni **Seleziona** e **Cancella**.
[ZIP completo per ESPHome](GOATS_RLCD_RC3_5/download/GOATS_RLCD_RC3_5_ESPHOME.zip) ·
[Configurazione ESPHome](goats_rlcd_rc3_5.yaml) ·
[Istruzioni e comandi](GOATS_RLCD_RC3_5/LEGGIMI.md).

## RC3.4 — Circuiti in ordine alfabetico

Unica modifica funzionale: elenco CIRCUITI ordinato alfabeticamente,
senza distinguere maiuscole e minuscole. Identificazione RC3.4 coerente
su splash, Info e intestazione del binario.

[ZIP completo per ESPHome](GOATS_RLCD_RC3_4/download/GOATS_RLCD_RC3_4_ESPHOME.zip) ·
[Configurazione ESPHome](goats_rlcd_rc3_4.yaml) ·
[Note e installazione](GOATS_RLCD_RC3_4/LEGGIMI.md).
Aprire `goats_rlcd_rc3_4.yaml` tenendo la cartella `GOATS_RLCD_RC3_4` accanto.
Compilazione e verifiche software superate; collaudo hardware da eseguire.
La pubblicazione nel catalogo firmato del Manager è ancora pendente.

## RC3.3 — Schermata di avvio

Lo splash copre la vecchia dicitura incorporata nel logo e mostra la stessa
versione della schermata Info. [Configurazione ESPHome](goats_rlcd_rc3_3.yaml) ·
[File del firmware](GOATS_RLCD_RC3_3/).

Aggiornamento USB via [Manager V5.4.15.20](../../windows/old%20versions/v5.4.15.20-burst4/README.md).
[Pacchetto RC3.3 per uso offline](https://raw.githubusercontent.com/ady1972/TELEMETRY/rc3-usb-packages/GOATS-RLCD_MONO_42-RC3.3.zip).

## RC3.2 — Candidato per il collaudo della chiusura sessione

[Configurazione ESPHome](goats_rlcd_rc3_2.yaml) · [File del firmware](GOATS_RLCD_RC3_2/).
Tenere lo YAML e la cartella affiancati in ESPHome.
Build ESPHome 2026.7.3 e test software superati. Per aggiornare via USB
usare il [Manager Windows V5.4.15.19](../../windows/old%20versions/v5.4.15.19-burst4/README.md).
[Scarica il pacchetto USB RC3.2](https://raw.githubusercontent.com/ady1972/TELEMETRY/rc3-usb-packages/GOATS-RLCD_MONO_42-RC3.2.zip).

- In Racing, premere brevemente **KEY** (tasto di navigazione) per alternare
  **DELTA / LAP TIME**. Premere brevemente **BOOT** per aprire il menu.
  In Racing, KEY lungo non esegue azioni.
  La scorciatoia vale fino al riavvio. Per impostare la modalità di avvio,
  usare **Opzioni gara → Modalità schermata**.
- Salvataggio e scarto partono dal ciclo principale dopo la conferma.
  Durante il salvataggio, la coda GPS residua viene scritta a gruppi di otto
  punti prima di chiudere il CSV. Lo scarto riutilizza i buffer dell’archivio
  invece di allocare circa 7 KB sullo stack. Il cronometro si riarma sullo stesso circuito.
- Per il collaudo, salvare manualmente una sessione con microSD, controllare
  il CSV e cronometrare un altro giro sullo stesso circuito. Ripetere per
  lo scarto e il salvataggio automatico. Se il dispositivo si riavvia, acquisire
  le ultime righe `SAVE_DIAG` e la prima riga `boot reset_reason` su UART0.

## RC3.1 — Candidato da collaudare

Per ESPHome, tenere lo YAML accanto alla cartella con i componenti e le risorse.
[Configurazione ESPHome](goats_rlcd_rc3_1.yaml) · [File del firmware](GOATS_RLCD_RC3_1/).

Per aggiornare via USB dal Manager Windows, usare il pacchetto del proprio modello.
[Scarica il pacchetto ZIP](https://raw.githubusercontent.com/ady1972/TELEMETRY/rc3-usb-packages/GOATS-RLCD_MONO_42-RC3.1.zip) · [Guida e verifiche](../../docs/RC3_USB.md).

## RC2 — Versione precedente

Ingresso ESPHome: `goats_rlcd_rc2.yaml`, affiancato alla cartella `GOATS_RLCD_RC2`.
[Correzioni, formato TA06NO01.CSV e piano di prova](GOATS_RLCD_RC2/RC2.md).
RC2 applica orario locale, nomi con giorno e data di registrazione nei dettagli.
Collaudo hardware previsto dall'utente nella settimana 16–22 novembre 2026.
Le note RC1 sotto descrivono la precedente base, conservata invariata.


Firmware ESP32-S3 con display RLCD. Motore di cronometraggio GNSS 25 Hz.

## RC1 — Versione precedente

[GOATS RLCD RC1](GOATS_RLCD_RC1/RC1.md), basata su **TEST26**.
Ingresso ESPHome: `goats_rlcd_rc1.yaml`, affiancato alla cartella
`GOATS_RLCD_RC1`. L'utente conferma tempi e funzionamento allineati
con Guition V1.0.22 nell'ultimo test comparativo, comunicato il 13/11/2026.
La versione TEST28 non è la base di questa promozione.

Orario indietro di un'ora, nomi file e data esatta di registrazione nei dettagli
restano nella [roadmap](../../ROADMAP.md).

## Versioni conservate

| Versione | Configurazione ESPHome | Stato |
| --- | --- | --- |
| TEST26 | `goats_rlcd_mg902_r12_1_sd_r14_2_test_26.yaml` | Riferimento del repository; sorgenti invariati. |
| TEST27 | `goats_rlcd_mg902_r12_1_sd_r14_2_test_27.yaml` | Sperimentale: worker CSV giri sul Core 0 e GPIO2 pull-up. Segnalati riavvii al traguardo; causa non confermata. |
| TEST28 | `goats_rlcd_mg902_r12_1_sd_r14_2_test_28.yaml` | Ripristino della logica TEST26 con GPIO2 pull-up, senza worker TEST27. Non ancora provata sul dispositivo dall’utente. |

TEST27 e TEST28 sono importate dagli ZIP forniti dall’utente, senza modifiche ai file originali. Ogni versione mantiene la propria cartella e il proprio LEGGIMI. Nessuna delle due è certificata stabile: questa importazione non include compilazione ESPHome né test hardware.

Le configurazioni nella radice di questa cartella includono il rispettivo YAML completo nella sottocartella della versione. Conservare insieme tutti i file di ciascun pacchetto.

## Verifica storica TEST28

Provare TEST28 per più giri consecutivi, verificando assenza di riavvii e presenza dei giri e della traccia salvata. Se il reset si ripete, acquisire il log seriale con motivo del reset e backtrace prima di attribuirlo alla gestione dual-core.
