# BLACK_CONTRAST_TEST_04 — tensioni sorgente STEP3B

Estrarre tutto e compilare goats_black_contrast_test_04.yaml con ESPHome USB.
Schermata statica come test01; nessuna modifica a GPS/racing/menu/SD o invio
periodico. Unico gruppo modificato: tensioni sorgente C1/C2/C4/C5, valori
esatti della STEP3B allegata dall'utente (nero riferito perfetto).

C1: 73 3E 3C 3C -> 2C 2C 2C 2C
C2: 00 21 23 23 -> 26 26 26 26
C4: 32 5C 5A 5A -> 42 42 42 42
C5: 32 35 37 37 -> 32 32 32 32

HPM32, C0/gate, timing, B8=29 e DTFORM=01 conservati dalla stabile. Non
riprende i test02/03 negativi e non ripristina LPM8 della STEP3B. Nessun
valore elettrico inventato. Valori gia usati in STEP3B ma combinazione
HPM32 da validare sul pannello: nessun miglioramento garantito.
Confrontare con test01: centro del campo nero 11, rosso, bianco, nitidezza
e sfarfallio, stessa alimentazione/luce/angolazione. Se peggiora tornare a
test01 o stabile; non installare ancora nella Racing DELTA.

ZIP sorgente verificato SHA256 e7c4201112074082bf83f21ff613ac2e8301b518b72c96a831d23742a6c9a0db.
Factory USB incluso offset 0x0; app separata non abilita OTA.
Tutti i test nello stesso branch; stabile e allegato conservati inalterati.
