# Verifiche software

- Profilo LCD, invio SPI e cadenza: goats_spi_diag.cpp identico alla TEST01
  salvo il nome versione nel log.
- GNSS, motore racing, sessioni, archivio CSV e USB: sorgenti invariati.
- Rendering con i glifi reali generati da ESPHome: DELTA iniziale, rosso, lampeggio
  5 s/500 ms, BEST fullscreen 3 s e ritorno DELTA verificati con il passaggio bold.
- Anteprima PREVIEW_DELTA.png generata dal renderer con i glifi effettivi.
- Baseline e advance dei bitmap conservati; rinforzo del renderer +1px orizzontale.

Il test software non misura contrasto ottico, sfarfallio o latenza sul dispositivo.
Collaudo hardware ancora necessario. Nessuna modifica di registri o tensioni.

Compilazione ESPHome 2026.7.3 completata. Config hash 0xdc2b39a5.
Sorgenti C++ compilati confrontati byte per byte con quelli consegnati.
