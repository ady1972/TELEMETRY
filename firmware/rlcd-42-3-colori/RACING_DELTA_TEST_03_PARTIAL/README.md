> **DA NON UTILIZZARE:** test hardware negativo, indirizzamento MY errato.
> Usare la nuova TEST04 PARTIAL MY per la prova successiva.

# RACING DELTA TEST 03 PARTIAL

Variante di prova contro lo sfarfallio della TEST02. Profilo Osptek HPM32,
palette A, grassetto e cadenza richiesta 125 ms invariati. GNSS, traguardi,
cronometraggio, sessioni e CSV USB invariati.

Confronta il fotogramma composto con l'ultimo inviato. Invia solo finestre
RAM cambiate, allineate a colonne ST7306 di 3 byte (6x2 pixel fisici).
Massimo 16 righe / 2400 byte per passaggio; GPS servito fra le finestre.
Il framebuffer rimane immutabile sino al termine. Nessun clear sul pannello.
Primo disegno e ripristino dopo invalidazione riscrivono tutto.

Estrarre tutto e compilare goats_racing_delta_test_03_partial.yaml con ESPHome,
oppure caricare bin/firmware.factory.bin via USB a offset 0x0 senza erase completo.
TEST01 e TEST02 conservate. Nessun nuovo collegamento richiesto.

Prova con gli stessi cavi e alimentazione: fermo con fix per 2 minuti, poi
velocita in variazione. Controllare zona centrale segnalata, testi, rosso,
assenza di residui e pop-up. Il lampeggio post-giro resta intenzionale.
L'HDOP visualizzato resta il dato reale non filtrato. Non modifica il fix.
Il problema traguardo TAURUS non e corretto da questa variante.

Aggiornamenti parziali riducono le riscritture; l'assenza di sfarfallio deve
essere confermata sul pannello. Storage e recupero USB in STORAGE.md.

[Pacchetto completo ESPHome e binario USB](download/RACING_DELTA_TEST_03_PARTIAL_ESPHOME.zip).
