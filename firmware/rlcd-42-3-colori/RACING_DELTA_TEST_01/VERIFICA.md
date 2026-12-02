# Verifiche RACING DELTA TEST 01

`tests/racing_delta_test_01/run.py` compila parser GNSS, core, store e runtime
di produzione con AddressSanitizer/UndefinedBehaviorSanitizer e SDK simulato.
La simulazione vieta accessi flash/NVS all'interno del callback PVT.

- Due sessioni consecutive da campioni UBX NAV-PVT reali sintetici, catalogo
  AUTO, linee S1/S2, passaggi traguardo e chiusura dopo 60 s da fermo.
- Ripartenza senza reboot; CSV coerenti con giri da 48000 ms, settori
  4000/24000/20000 ms, vmax 60 km/h e delta del riferimento.
- Nessun record POINT nei nuovi file. Riavvio con ricostruzione dei CSV,
  LAP_A senza LAP_B ignorato, vecchie tracce ancora esportabili.
- Escaping CSV di virgole/virgolette e delta negativo. Append di 20000 giri
  sintetici, wrapping della coda e lettura streaming. Memoria piena senza
  erase, con cronometraggio successivo ancora operativo.
- Downloader PC incluso eseguito contro l'implementazione reale del protocollo
  USB nel simulatore: elenco, file, lunghezza e CRC verificati, CSV aperti
  con il parser standard Python. Non è una prova elettrica del collegamento USB.

`ui.py` usa i glyph reali generati da ESPHome e il renderer della stabile:
DELTA, rosso, tempo corrente, lampeggio 5 s/500 ms, NEW BEST LAP fullscreen
3 s, fine dell'overlay e ritorno DELTA; LAP TIME ancora disponibile nel codice.
L'anteprima `PREVIEW_DELTA.png` è un rendering software, non una foto del pannello.

Il confronto dei sorgenti e il controllo della build verificano profilo
Osptek, funzioni SPI/packing e refresh conservati; input BOOT escluso dal
loop. Partizioni identiche alla STEP3N, nessun secondo lettore GNSS o
inizializzazione SD/MSC. La build ESPHome principale è verificata separatamente.

Limiti: test di sessioni/GPS sintetici e stress dell'archivio non sostituiscono
una prova prolungata sul dispositivo. Assenza di sfarfallio, latenza reale di
flash/USB e precisione in pista richiedono riscontro hardware. Non si dichiara
la variante già collaudata sul kart.

Build finale: ESPHome 2026.7.3 / Arduino 3.3.10 / IDF 5.5.5. App 618815 byte,
RAM statica 151943 byte, config hash 0x6911b5e6. Factory e app generate.

## Revisione TEST01 BOLD

Driver LCD/refresh identico salvo nome versione nel log; GNSS, racing e
storage invariati. Solo glifi, passaggio bold e identificativi modificati.

Compilazione TEST01 BOLD con ESPHome 2026.7.3 superata. Renderer/glifi reali,
DELTA, blink e BEST LAP verificati. Sorgenti compilati confrontati byte per byte.

## TEST01 BOLD 4PX — 02/12/2026

- Pixel del renderer reale controllati lungo l'intera estensione dei divisori:
  singoli tratti 4px, incroci pieni, assenza dei vecchi bordi affiancati.
- Fondi rossi arrivano alla nuova griglia senza sovrascriverne le linee.
- Anteprima DELTA con glifi ESPHome reali ispezionata; testi nei riquadri.
- DELTA, blink 5s/500ms, BEST LAP 3s e ritorno DELTA verificati in software.
- Sender/controller e GNSS/core/storage identici salvo nome revisione nel log.
- Compilazione ESPHome 2026.7.3 superata, config hash 0x610c205a.
- ZIP precedenti originali e BOLD congelati e SHA256 verificati.

La stabilita del test statico e stata confermata dall'utente; la nuova griglia
racing deve essere verificata sul pannello prima di dichiarare risolto lo sfarfallio.

Compilazione TEST01 BOLD con ESPHome 2026.7.3 superata. Renderer/glifi reali,
DELTA, blink e BEST LAP verificati. Sorgenti compilati confrontati byte per byte.
