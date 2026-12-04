# Verifiche software

- ASAN/UBSAN su filtro e navigazione: rimbalzi, scollegato, premuto al boot,
  ripetizione solo SU/GIU, diagonali, rollover, menu e limite velocita.
- Scanner GPIO reale estratto: pin4/5/6/15/7, menu accodato e scelta LAP/DELTA;
  compilato senza accessi UART/SPI/core per escludere effetti diretti dell'input.
- Renderer reale con glifi ESPHome: menu, GPS, circuiti vuoti/presenti, Info;
  stati GPS fresco/scaduto, anteprime ispezionate. Dati anteprime simulati.
- Controller_init_, pixel_ e sender SPI identici al test LCD V006 precedente.
- GNSS, motore racing, sessioni, USB e griglia4px invariati.
- PDF2p renderizzato, testo e leggibilita verificati.
- Test ripetibili: python RACING_DELTA_V006_JOYSTICK_TEST_01/tests/run.py (g++).

Richiesto collaudo hardware di contatti reali, direzioni, navigazione e GPS.
Il profilo LCD resta sperimentale; sfarfallio non dichiarato risolto.

Compilazione ESPHome 2026.7.3 superata, config hash 0x4834a40e.
Sorgenti compilati confrontati byte per byte; tabella partizioni identica alla
TEST01. Integrita ZIP/SHA256 e configurazione ESPHome estratta verificate.
