# RACING DELTA TEST 05 SPARSE

La TEST04 e allineata sul pannello ma resta un leggero sfarfallio centrale.
La TEST05 non unisce piu blocchi cambiati separati da blocchi invariati:
invia solo sequenze contigue di tile ST7306 da 3 byte (6x2 pixel fisici).
Questo evita di riscrivere gli spazi/linee centrali fra campi dinamici lontani.
Una tile che contiene pixel cambiati viene comunque riscritta integralmente.

Indirizzi MY=1 corretti della TEST04, Osptek HPM32, palette A, bold, cadenza
richiesta 125ms, GNSS, traguardi, cronometraggio, sessioni e CSV invariati.
Massimo 2400 byte dati per finestra; GPS servito fra le finestre. Nessun
clear sul pannello e nessun nuovo cablaggio. HDOP reale senza filtri.

Estrarre tutto e compilare goats_racing_delta_test_05_sparse.yaml con ESPHome,
oppure usare bin/firmware.factory.bin via USB a offset0x0 senza erase completo.
[Pacchetto completo](download/RACING_DELTA_TEST_05_SPARSE_ESPHOME.zip).

Controllare la stessa zona centrale fermo con fix per 2 minuti, poi al variare
della velocita. Verificare assenza di residui, allineamento e rosso. Il blink
post-giro e intenzionale. La TEST04 resta disponibile per confronto.
L'eliminazione dello sfarfallio richiede conferma sul display reale.
Non corregge il problema del traguardo TAURUS. CSV USB in STORAGE.md.
