# Verifiche PRECISION PISTA R1

- Base fisica RC3.4.1 DIAG3. Integrazione del rilevatore offline verificato.
  Confronto sorgenti per configurazione hardware e identità, formule originali
  del delta live, logica dei colori dei settori e formati Manager.
- 12 casi limite sul motore della build. Passaggio in entrambe le direzioni,
  campioni consecutivi sulla linea, rimbalzo, partenza sulla linea, estremità
  e prolungamento, perdita fix, gap e contatto prolungato.
- Replay TA28 di 8.512 campioni nel test host. I sei risultati A, B e C
  coincidono con il motore precedente. Per A si usa un clock locale simulato.
- Suite DIAG1/DIAG3. Confronto con la baseline su 20.000 campioni, overflow,
  rotazione a 32 MiB e riconoscimento di record mancanti o corrotti.

Il collaudo sul Guition reale con GNSS e microSD, e il confronto con un
riferimento fisico per l'accuratezza di B e C, restano da eseguire.

La suite standard si esegue dalla directory del progetto con
`python tests/run.py /percorso/GOATS_GUITION_RC341_DIAG1_DIAGNOSTICA_ESPHOME.zip`.
Per i due test aggiuntivi compilare con C++17 includendo il progetto e
`tests/stubs`. `verifica_ta28.cpp` richiede il file TA28.ubx del pacchetto
di verifica dell'attraversamento.

## Build verificata

Compilazione con ESPHome 2026.7.3 ed ESP-IDF 5.5.5 riuscita. Verificati
impronta dei sorgenti, dicitura a schermo, checksum, immagine ESP32-S3
e applicazione a 0x10000 nella factory. Permangono gli avvisi ereditati
da DIAG3 su enum LVGL, possibile dangling pointer in PitWall e opzione
PlatformIO per il flash mode ignorata dalla toolchain nativa.
