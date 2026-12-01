# Verifiche software

- ASAN/UBSAN su planner e sender MY=1: ricostruzione RAM, popup, no-op e ripristino.
- Scheduler A/B reale: cadenza LIVE, nessuna composizione con frame in volo,
  15 secondi senza nuovi frame dopo completamento A, ripresa e rollover millis.
- Sender SPI e init LCD identici alla TEST05.
- GNSS, motore racing, sessioni, font/bold e CSV USB invariati.

Il test sospende la presentazione, non l'acquisizione. Osservare A e B sul
pannello dopo il fix. Nessuna eliminazione dello sfarfallio dichiarata.

Compilazione ESPHome 2026.7.3 superata. Sorgenti C++ compilati confrontati
byte per byte con quelli consegnati. ZIP con CRC/SHA256 e YAML estratto verificati.
