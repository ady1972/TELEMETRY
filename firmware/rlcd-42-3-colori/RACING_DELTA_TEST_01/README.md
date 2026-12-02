# RACING DELTA TEST 01 BOLD 4PX

**Base funzionante di riferimento con profilo Osptek stabile e basso contrasto noto**,
su indicazione dell’utente del 1 dicembre 2026.
Funzioni presenti, integrazioni mancanti e collaudi pendenti in [STATO.md](STATO.md).

Variante separata della STEP3N stabile, conservata inalterata. I test di
contrasto sono sospesi: non vengono recuperati B8/DTFORM dei test negativi.
Inizializzazione Osptek HPM32, tensioni, SPI 4 MHz, invio Racing ogni 125 ms
e gestione del framebuffer restano quelli della stabile.

## Installazione e uso senza pulsanti

Estrarre tutto lo ZIP, tenendo lo YAML accanto alla cartella
`RACING_DELTA_TEST_01/`. Compilare e installare via USB ESPHome
**`goats_racing_delta_test_01.yaml`**. `bin/firmware.factory.bin` è la factory
USB completa, offset `0x0` se richiesto; `firmware.ota.bin` è solo app.
Non è attivato alcun servizio Wi-Fi/OTA.

Parte in **DELTA**, che resta selezionata durante le sessioni e dopo gli
avvisi. La grafica RC3.3 e i delta negativi rossi sono conservati. LAP TIME
rimane nel codice, senza selezione da joystick in questa variante.
Polling BOOT/menu sospeso; non servono tasti né microSD durante il test.
I relativi metodi restano presenti per utilizzi futuri.

- Fine giro: avviso DELTA originale, durata **5 secondi**, alternanza ogni
  **500 ms**; il tempo corrente piccolo continua ad avanzare.
- NEW BEST LAP: avviso originale a schermo intero per **3 secondi**, con
  lampeggio del testo ogni 500 ms, poi ritorno automatico a DELTA. Ha priorità
  sul normale avviso post-giro. Non contiene attese o sospensioni GPS.
- AUTO SESSION sempre ON: AUTO riconosce il circuito; la sessione parte al
  primo attraversamento valido del traguardo, non al solo fix. Dopo **60 s
  senza movimento >=3 km/h** viene chiusa e riarmata automaticamente.
  Un successivo passaggio valido può avviare un'altra sessione senza reboot.

Serve un catalogo circuiti valido già presente o caricato via Manager USB.
Il GPS rimane DIAG3 a 25 Hz, RX1/TX2, bootstrap 38400 -> 230400, buffer 16 kB.
Non cambia la precisione del rilevamento giri/settori. Il matching interno
del laptimer conserva in RAM i riferimenti necessari al delta; **non vengono
salvati punti GPS o tracce nei nuovi file**.

## CSV essenziale e flash

Una riga per giro completato:

`session_date,session_time,track,lap,lap_ms,s1_ms,s2_ms,s3_ms,delta_s,best_lap_ms,max_speed_kmh`

Data/ora sono quelle di inizio sessione, nel fuso Europe/Rome già usato dal
firmware; vuote se il dato GNSS non era valido, senza inventare un orario.
Tempi in millisecondi, delta in secondi, velocità massima in km/h. S2/S3 a
zero indicano settori non disponibili nel circuito/giro; il primo giro senza
un riferimento ha delta vuoto. Nomi circuito con virgole/virgolette gestiti
con escaping CSV. Velocità massima calcolata sui campioni del singolo giro.

Per preservare partizioni e dati precedenti viene mantenuto il **filesystem
di archivio append-only del progetto**, con indice e file CSV logici esportati
via USB. **Non viene montato LittleFS/FAT né eseguita una formattazione.**
La rappresentazione persistente è un journal con CRC; i byte CSV vengono
generati in streaming alla lettura. Dettagli in [STORAGE.md](STORAGE.md).

Ogni giro accoda 64 byte in RAM; la scrittura avviene nel tick esterno al
callback PVT, in blocchi limitati. Nessuna scrittura della traccia a 25 Hz.
Partizione `goatsfs` da 2 MiB, app0/app1 e tabella partizioni invariati.
In memoria vuota: circa 32 mila giri complessivi; limite indice **64 sessioni**,
comprese quelle cancellate logicamente. File vecchi e spazio già occupato
riducono la capacità. Spazio esaurito o errore flash fermano il salvataggio,
**non il cronometraggio**. Nessuna cancellazione automatica dei dati.

## Recupero USB da PC

Fermare il dispositivo, attendere la chiusura AUTO di 60 s e chiudere eventuali
programmi che occupano la porta seriale. Dalla cartella del pacchetto:

```console
python -m pip install -r RACING_DELTA_TEST_01/tools/requirements.txt
python RACING_DELTA_TEST_01/tools/scarica_csv.py --porta COM5 --cartella CSV_DELTA
```

Sostituire COM5 con la porta corretta; su Linux ad esempio `/dev/ttyACM0`.
Lo strumento usa il protocollo USB Serial/JTAG esistente, elenca e scarica i
file controllando lunghezza e CRC; non cancella dati né sovrascrive file locali
diversi. Sessioni prive di giri completi sono esportabili col solo header.

Il Manager conserva il protocollo di circuiti e trasferimento. **Il nuovo CSV
riepilogativo non è una traccia GPS**: il suo importatore cartografico potrebbe
non riconoscerlo. Per questo test usare il downloader incluso e aprire i CSV
con Excel/LibreOffice o un lettore CSV. I vecchi CSV di traccia restano leggibili
ed esportabili dalla nuova variante.

## Verifica in pista ancora necessaria

Controllare prima/dopo fix: DELTA, rosso, fluidità e sfarfallio; poi almeno due
sessioni consecutive, chiusura AUTO, nuovo avvio, blink/BEST LAP e ritorno DELTA.
Scaricare i file e confrontare tempi/settori con i valori mostrati. Build e
test software superati separatamente dal collaudo hardware, che non è stato
eseguito dall'agente. La stabilità della STEP3N non certifica automaticamente
questa variante. Risultati e limiti in [VERIFICA.md](VERIFICA.md).

## Revisione BOLD — 01/12/2026

Su richiesta, la cartella TEST01 usa ora i caratteri rinforzati della TEST02:
passaggio orizzontale +1 pixel nel framebuffer, incluse cifre e scritte verticali.
Baseline, advance e ancoraggi conservati; scelta del font tiene conto del pixel.
GNSS, motore racing, storage, Osptek e refresh completo della TEST01 invariati.
Nessun test parziale o diagnostico A/B incorporato. Sfarfallio lasciato in pausa.

[Nuovo pacchetto completo TEST01 BOLD](download/RACING_DELTA_TEST_01_BOLD_ESPHOME.zip).
Il vecchio ZIP RACING_DELTA_TEST_01_ESPHOME.zip rimane congelato senza grassetto
aggiuntivo; per questa revisione usare il nuovo ZIP BOLD. Il tag
`rlcd-racing-delta-test01-base` conserva anche i sorgenti originali.

## Linee singole 4px — 02/12/2026

Tutti i divisori e il bordo esterno della racing sono una griglia condivisa
con tratti pieni da 4 pixel, disegnata sopra i fondi colorati. Eliminati i
bordi affiancati delle singole celle. Anche il bordo del popup ULTIMO GIRO
usa un singolo tratto 4px. Icona batteria e caratteri bold conservati.

[Nuovo pacchetto completo BOLD 4PX](download/RACING_DELTA_TEST_01_BOLD_4PX_ESPHOME.zip).
I precedenti ZIP rimangono congelati. GNSS, racing e refresh invariati.
Il test statico delle linee e risultato stabile secondo l'utente; la nuova
racing deve ancora essere verificata sul display. Non dichiarare eliminato
lo sfarfallio nella racing prima di questa prova.
