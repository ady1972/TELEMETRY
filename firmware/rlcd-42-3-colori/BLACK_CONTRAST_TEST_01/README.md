# BLACK_CONTRAST_TEST_01

Base Racing stabile STEP3N (12ffa14), confermata dall'utente senza sfarfallio.
Branch unico codex/rlcd-black-contrast-tests: conservare qui i successivi test
numerati. Nessuna sovrascrittura della stabile. Nessuna variante Racing DELTA
predefinita prima della validazione visiva.

Estrarre tutto e compilare goats_black_contrast_test_01.yaml con ESPHome USB.
Un'immagine dopo l'avvio, poi nessun invio periodico. Non premere tasti durante
il confronto. GPS/core/registrazione/Manager restano originali in background.
Nessuna modifica a menu/joystick/SD o logiche racing.

Test 01: ZERO modifiche ai registri del display. HPM32 Osptek, SPI 4 MHz,
tensioni/forme d'onda/gamma/inversione/framebuffer conservati. Solo la schermata
diagnostica statica sostituisce la Racing e sopprime il ridisegno periodico.

Mostra nero 11, bianco 10, rosso 01; testo nero/bianco/rosso; quattro trame
spaziali 25/50/75/100% (NON grigi nativi); quattro codici grezzi 00/01/10/11
senza conversioni. Il codice 00 non e dichiarato un secondo nero: confrontarlo
visivamente con 11 prima di ipotizzare un cambio di palette. Non abilita 4GS.

Annotare: differenza fra 00 e 11, profondita riquadro 11, testo nero vs riquadro,
rosso, bianco e qualsiasi ritorno di sfarfallio. Stessa luce e stessa angolazione
del firmware Osptek originale. Una foto con esposizione bloccata aiuta.

Factory USB incluso offset 0x0; app separata non abilita OTA. Compilazione e
verifiche software non dimostrano un aumento di contrasto: serve validazione
visiva prima del test 02 o del ritorno nella Racing con DELTA predefinita.
