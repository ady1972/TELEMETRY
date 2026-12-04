# RACING DELTA V006 LCD TEST 01

Variante separata della TEST01 BOLD 4PX. Riprende integralmente la sequenza
LCD della GOATS_OSPTEK_V006 touch: registri e attese, LPM8, DTFORM11, B8=09.
Nessun valore di tensione inventato. Profilo originale e provenienza nel
V006_LCD_PROFILE.json. Non aggiunge touch, GPIO42, I2C, microSD o menu.

Mantiene GNSS DIAG3 25Hz RX1/TX2, racing/sessioni/CSV USB, font bold e griglia
singola 4px della TEST01. SPI4MHz e sender full-frame originale a intervallo
richiesto 125ms invariati. Il reset LCD di boot rimane quello del non touch.
La V006 touch usa invece aggiornamenti parziali ogni 100ms: non vengono
importati in questa prova, per isolare il pilotaggio LCD.

La V006 imposta DTFORM11 (XDE off). Il buffer e compensato con x^1 nella
coppia di pixel, perche il sender completo con MY=1 inverte gia le righe.
Equivale sul pannello al wire_x=399-x della V006 con invio riga per riga;
copiarlo letteralmente con il sender completo specchierebbe la schermata.
Palette invariata: nero11, bianco10, rosso01.

Estrarre tutto e compilare goats_racing_delta_v006_lcd_test_01.yaml con ESPHome,
oppure caricare bin/firmware.factory.bin via USB a offset0x0 senza erase completo.
[Pacchetto completo](download/RACING_DELTA_V006_LCD_TEST_01_ESPHOME.zip).
Nessun nuovo collegamento: usare il cablaggio non touch esistente.

Verificare subito: DELTA in alto a sinistra, S1/S2/S3 in ordine, velocita a
destra; caratteri senza righe scambiate, bianco/nero/rosso corretti. Poi
osservare le linee prima e dopo fix, fermo per almeno due minuti, e velocita
variabile. Conferma hardware necessaria: nessuna eliminazione dello sfarfallio
dichiarata. La TEST01 su main rimane invariata e disponibile per ripristino.
Per il recupero dei CSV vedere STORAGE.md e tools/scarica_csv.py.
