# BLACK_CONTRAST_TEST_07 — confronto completo STEP3B/Osptek

Estrarre tutto. Compilare prima goats_black_contrast_test_07_osptek.yaml,
poi goats_black_contrast_test_07_step3b.yaml, con ESPHome USB.
Immagine identica, palette A e staticita identiche; nessun invio periodico.
Non cambiare luce, angolazione, alimentazione o cablaggio fra le prove.
Fotografare il riquadro nero e annotare nero/rosso/bianco e sfarfallio.
Il nome del profilo e nello YAML, non sul display per mantenere la scena identica.

OSPTEK: sequenza di inizializzazione integrale della STEP3N/test01, HPM32.
STEP3B: sequenza integrale originale STEP3B SMOOTH, LPM8, fast_display true,
lcd_data_swap true. Nessuna combinazione ibrida di registri. Entrambi
DTFORM01 e palette A: nero11, bianco10, rosso01. Metodo controller completo
verificato contro le sequenze sorgenti, comprese attese e comandi di potenza.

A differenza del test04, vengono ripristinati anche C0, B3/B4, B8, OSCSET
(o sua assenza), frequenza/modalita, attese e comandi finali dell'intero profilo.
Tutto il resto del programma resta il diagnostico01: non e un ripristino
dell'intera applicazione STEP3B, solo del pilotaggio display completo.
GPS, core/racing/menu/SD, packing, SPI4MHz e scena statica invariati.

La STEP3B sfarfallava nei test precedenti: questa prova puo riprodurlo.
Serve a confermare il nero con lo stesso contenuto; non e una nuova stabile.
Se torna lo sfarfallio, ripristinare il profilo Osptek o la Racing stabile.
Racing DELTA inalterata. Tutti i test nello stesso branch.

Binari distinti in bin/osptek/ e bin/step3b/: factory USB offset0x0, app
separata non abilita OTA. Nessuna cancellazione automatica della flash.
Valutazione ottica necessaria; nessuna profondita del nero garantita.
