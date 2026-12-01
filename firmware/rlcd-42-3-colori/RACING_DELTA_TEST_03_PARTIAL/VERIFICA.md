# Verifiche software

- Pianificatore finestre testato con AddressSanitizer e UndefinedBehaviorSanitizer:
  primo frame, frame identico, bordi, singoli blocchi, popup completo,
  invalidazione e 2000 fotogrammi casuali. Ricostruzione RAM esatta.
- Esempio locale sintetico: 150 byte inviati contro 30000 (non misura sul dispositivo).
- Massimo 2400 byte dati per finestra; scansione e invio senza allocazioni heap.
- Sequenza controller_init_ identica alla TEST02.
- Font/bold, GNSS, motore racing, sessioni, archivio e USB identici alla TEST02.
- Il solo altro cambiamento nel componente e il nome della versione.

Eseguire `python RACING_DELTA_TEST_03_PARTIAL/tests/run.py` con g++ installato.
Il test simula la RAM; non dimostra l'assenza di sfarfallio sul pannello.
Validare in hardware anche rosso, popup e assenza di residui/colonne spostate.

- Test del metodo racing_flush_ reale contro un simulatore RAMWR SPI: indirizzi,
  payload e ricostruzione verificati per singoli blocchi, popup e ripristino.
- Renderer con glifi ESPHome reali: DELTA, bold, blink e BEST LAP verificati.

Compilazione ESPHome 2026.7.3 superata, config hash 0xbd537db5.
Sorgenti C++ compilati confrontati byte per byte con quelli consegnati.
