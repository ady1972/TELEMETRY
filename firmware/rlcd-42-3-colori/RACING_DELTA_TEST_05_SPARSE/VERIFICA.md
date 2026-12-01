# Verifiche software

- ASAN/UBSAN su 2000 frame casuali, bordi, primo frame, no-op e popup.
- Ogni tile inviata dopo il primo frame deve risultare cambiata: asserzione
  prima della copia al pannello, anche fra modifiche distanti nella stessa riga.
- Due tile modificate ai lati opposti della riga: 6 byte, centro escluso.
- Sender reale simulato in MY=1: 1000 modifiche distribuite, popup e ripristino.
- Regressione indirizzi TEST03 ancora rifiutata dal modello MY=1.
- Init Osptek, grafica/bold, GNSS, traguardi, core racing e CSV invariati.

Eseguire `python RACING_DELTA_TEST_05_SPARSE/tests/run.py` con g++ installato.
Le prove software non certificano la stabilita ottica del pannello.

Compilazione ESPHome 2026.7.3 superata. Sorgenti C++ compilati confrontati
byte per byte con quelli consegnati. ZIP con CRC/SHA256 e YAML estratto verificati.
