# Verifiche software — TEST01 JOYSTICK

- Base: goats_racing_delta_test_01, TEST01 BOLD 4PX di main.
- controller_init_, pixel_ e racing_flush_ confrontati byte per byte con TEST01:
  Osptek HPM32/DTFORM01 e sender originali, senza profilo V006 o x^1.
- GNSS, core racing, sessioni, USB, bold e griglia4px invariati.
- ASAN/UBSAN su filtro/UI: rimbalzi, scollegato, premuto al boot, repeat,
  diagonali, rollover, DELTA/LAP TIME, menu e limite velocita.
- Scanner GPIO reale: pin4/5/6/15/7 e accodamento della navigazione.
- Schema PDF2p mantenuto con gli stessi collegamenti, identificativo TEST01.
- Test ripetibili: python RACING_DELTA_TEST_01_JOYSTICK/tests/run.py (g++).

Richiesto collaudo hardware di contatti, direzioni, navigazione e GPS.
Questa aggiunta non certifica l'eliminazione dello sfarfallio.

Compilazione ESPHome 2026.7.3 superata, config hash 0x10f9c164.
Sorgenti compilati confrontati byte per byte; tabella partizioni identica alla
TEST01. Integrita ZIP/SHA256 e configurazione ESPHome estratta verificate.
