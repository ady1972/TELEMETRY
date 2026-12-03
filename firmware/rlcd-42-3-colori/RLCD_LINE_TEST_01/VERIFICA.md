# Verifiche software

- Geometria verticale/orizzontale 1/2/3/4 pixel verificata sul renderer con
  glifi ESPHome reali, nero e rosso, incluse le posizioni adiacenti bianche.
- PREVIEW_LINE_TEST.png generata dal renderer e ispezionata.
- Gate di presentazione estratto dal loop reale: singola immagine iniziale,
  13 blocchi full-frame, nessun nuovo disegno/invio nei 120s simulati successivi.
- Init Osptek, sender full-frame, font/bold, GNSS e core invariati rispetto TEST01.
- Test gate ripetibile: python RLCD_LINE_TEST_01/tests/run.py (richiede g++).

Nessuna stabilita ottica certificata: osservazione a occhio sul pannello richiesta.

Compilazione ESPHome 2026.7.3 superata. Sorgenti compilati confrontati
byte per byte; integrita ZIP/SHA256 e configurazione ESPHome estratta verificate.
