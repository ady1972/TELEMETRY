# BLACK_CONTRAST_TEST_02

Compilare goats_black_contrast_test_02.yaml con ESPHome USB, dopo aver estratto
tutto. Unica modifica funzionale rispetto a 01: DTFORM (3Ah) 01 -> 11, valore
del driver originale Osptek. Tensioni, HPM32, inversione e GPS invariati.
Schermata statica identica, salvo numero test. Non cambia il nero da 11 a 00:
l'utente riferisce 00 piu chiaro e Osptek ancora piu nero a parita condizioni.

Il ripristino XDE originale puo alterare allineamento/ordine dei pixel: osservare
soprattutto centro del riquadro nero uniforme, rosso e bianco, poi nitidezza
delle scritte e sfarfallio. Non e un aumento di tensione ne una correzione
gia validata. Tornare a test01 o STEP3N se peggiora. Nessuna modifica alla
Racing stabile, menu, joystick o SD. Tutti i test nello stesso branch.
Factory incluso USB offset 0x0; app separata non abilita OTA.
Racing DELTA predefinita ancora sospesa fino a validazione visiva.
