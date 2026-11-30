# BLACK_CONTRAST_TEST_03

Estrarre tutto, compilare goats_black_contrast_test_03.yaml in ESPHome USB.
Base test01, non test02: DTFORM resta 01, caratteri allineati. Unico registro
modificato B8 Panel Setting 29 -> 09, valore presente nella STEP3B con nero
riferito piu vivo. HPM32 e tensioni stabili STEP3N invariati. Schermata statica
identica salvo numero test, nessun aggiornamento periodico.

Confrontare con test01 nello stesso ambiente: nero del campo uniforme 11,
rosso/bianco, testo e ritorno eventuale di sfarfallio. Lo scopo e isolare
il gruppo Panel Setting, non garantire un aumento del nero. Nessun valore
arbitrario di tensione, nessuna modifica GPS/racing/SD/menu/joystick.
Tutti i test restano nello stesso branch. Test02 scartato: DTFORM11 ha
peggiorato il nero e disallineato i caratteri. Codice 00 piu chiaro di 11.

Factory USB incluso offset 0x0; app separata non abilita OTA. Build e test
software distinti da validazione visiva. Se torna lo sfarfallio ripristinare
test01 o stabile STEP3N. Racing DELTA predefinita ancora sospesa.
