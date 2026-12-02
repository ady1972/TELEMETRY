# RLCD LINE TEST 01 — immagine statica

Confronto linee verticali e orizzontali da 1, 2, 3 e 4 pixel, nere e rosse,
con profilo Osptek HPM32/palette A della TEST01 BOLD. Sei posizioni per ogni
spessore verticale (allineamenti diversi nel blocco fisico da 6 pixel).
Le etichette sono in grassetto; gli spessori delle linee sono esatti, senza bold.

Il firmware disegna una volta, completa l'invio full-frame originale TEST01,
poi non ridisegna e non invia altri comandi/dati SPI al display fino al reboot.
GPS, core e USB continuano. Il test non presenta dati GPS in tempo reale:
la scritta GPS ATTIVO indica acquisizione abilitata, non conferma di fix.
Nessun pulsante, microSD o nuovo collegamento richiesto.

Estrarre tutto e compilare goats_rlcd_line_test_01.yaml in ESPHome oppure
caricare bin/firmware.factory.bin via USB a offset0x0 senza erase completo.
[Pacchetto completo](download/RLCD_LINE_TEST_01_ESPHOME.zip).

Osservare direttamente il pannello per 1-2 minuti, nelle stesse condizioni
precedenti. Annotare quali spessori verticali sfarfallano, se tutte o solo
alcune delle sei linee per gruppo e se accade anche alle orizzontali.
Confrontare nero e rosso. Eventuali righe nel video possono essere aliasing
della fotocamera: il risultato principale e l'osservazione a occhio.

Riportare, per esempio: V nere 1/2px instabili, 3/4px ferme; orizzontali ferme.
Non modifica la racing su main e non certifica la causa dello sfarfallio.
Per tornare alla racing ricaricare il pacchetto TEST01 BOLD.
