# RACING DELTA TEST 06 FREEZE AB

Diagnostico automatico sulla schermata racing reale, dopo esito negativo
TEST05. Non e una nuova correzione dichiarata risolutiva.

- B: LIVE 15s: aggiornamenti normali TEST05.
- A: FERMO 15s: invio iniziale dell'immagine con etichetta A, poi nessun comando
  o dato SPI al display per 15 secondi completi. Immagine e valori congelati.
- Ripete B/A senza tasti. Ignorare la breve transizione fra le fasi.

Durante A GPS, motore racing, sessioni e USB continuano normalmente: il test
ferma solo la presentazione. Il cronometro visibile e congelato, quello interno
prosegue. Da usare fermo per la diagnosi, non per il test di cronometraggio in pista.
Il lampeggio e i popup non vengono presentati durante A.

Osservare la stessa zona dopo il fix. Indicare se sfarfalla in A, in B o in entrambi.
Se persiste in A, le nuove scritture SPI non sono necessarie a produrre il difetto:
restano da verificare scansione/pilotaggio interno e alimentazione/cablaggio.
Se compare solo in B, concentrare l'indagine sugli aggiornamenti/attivita correlata.
Il test non identifica da solo il componente elettrico responsabile.

Osptek HPM32, palette A, bold, GNSS e logiche racing invariati. Nessun nuovo cavo.
Estrarre tutto e compilare goats_racing_delta_test_06_freeze_ab.yaml con ESPHome,
oppure usare bin/firmware.factory.bin via USB a offset0x0 senza erase completo.
[Pacchetto completo](download/RACING_DELTA_TEST_06_FREEZE_AB_ESPHOME.zip).
Ricaricare TEST04/05 per ripristinare la presentazione racing continua.
