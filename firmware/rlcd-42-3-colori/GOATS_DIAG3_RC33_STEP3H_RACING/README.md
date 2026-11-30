# RC3.3 STEP3H — delta rossi e cronometro corrente

Versione Racing basata sulla STEP3G FULL, con gestione GNSS DIAG3 e logiche
RC3.3. La STEP3B SMOOTH originale è conservata come
[base di riferimento su GitHub](https://github.com/ady1972/TELEMETRY/releases/tag/rlcd-rc33-step3b-smooth-base).

## Installazione ESPHome

Estrarre **tutto** lo ZIP. Tenere gli YAML accanto alla cartella
`GOATS_DIAG3_RC33_STEP3H_RACING/`, poi compilare e installare via USB
**`goats_42_diag3_rc33_step3h_racing.yaml`**. Parte nella schermata Racing
LAP TIME, con core, riconoscimento AUTO, telemetria flash e Manager USB attivi.
Lo YAML `_diag.yaml` parte invece in Info GPS; gli altri parametri coincidono.
Non è sufficiente aggiungere un campo al vecchio YAML: servono i nuovi componenti.

Nel pacchetto, `bin/firmware.factory.bin` è l'immagine completa del principale
Racing, offset `0x0` se richiesto. `firmware.ota.bin` contiene soltanto l'app;
non abilita un servizio OTA. Il binario incluso è compilato con ESPHome 2026.7.3.

## Modifiche visibili

- Delta negativi: sfondo **rosso** e testo bianco al posto dello sfondo nero,
  nel riquadro live, nel DELTA principale, nei settori e nel popup post-giro.
  Delta positivi, zero e dati assenti conservano la resa precedente.
- Il LAP TIME usa il contatore monotono di visualizzazione già disponibile
  nel core, azzerato all'inizio di ogni giro. Non viene più sostituito dal
  tempo del giro precedente, né nascosto dal lampeggio del delta post-giro.
- Il lampeggio del delta dell'ultimo giro, il popup e l'avviso NEW BEST LAP
  restano disponibili. NEW BEST LAP continua a coprire la schermata per tre
  secondi: è un avviso intenzionale; il cronometro continua sotto l'avviso.

Il precedente renderer tratteneva LAST LAP fino a cinque secondi dopo ogni
traguardo e lo alternava a una fase vuota. Questa causa di discontinuità è
riprodotta nel test di regressione e rimossa nel nuovo renderer. Non è una
misura della fluidità effettiva del pannello: serve ancora la prova in pista.

Rilevamento dei passaggi, tempi registrati e settori mantengono la base
temporale GNSS. Il contatore monotono riguarda soltanto il tempo corrente
mostrato; il suo azzeramento segue il rilevamento del passaggio ricevuto.
Non cambia la precisione dei tempi salvati.

## Collegamenti e funzioni conservati

ESP32-S3 DevKitC-1, flash 16 MB; GPS TX → GPIO1, GPS RX ← GPIO2,
UART iniziale 38400 e configurazione in RAM a 230400, UBX NAV-PVT a 25 Hz,
buffer RX 16 kB. Un solo lettore GNSS. Display ST7306: CS10, DC9, RST8,
MOSI11, CLK12, SPI 4 MHz. TE resta scollegato e non usato.

Layout e font RC3.3, LPM nominale 8 Hz e richiesta Racing ogni 125 ms sono
conservati. Nessuna SD, Wi-Fi, misura ADC o modifica del cablaggio.
La cache esatta dei coseni STEP3G e la strumentazione rimangono attive.

BOOT breve alterna Racing e Info GPS; BOOT lungo conserva REC/STOP.
Non premere BOOT durante il reset. Comandi/circuiti/sessioni del Manager:
[istruzioni STEP3](ISTRUZIONI_MANAGER_STEP3.md). Archivio interno da 2 MB,
circa 43 minuti complessivi a 25 Hz; nessuna modifica al protocollo o al CSV.

## Prova hardware ancora necessaria

Dopo il fix, verificare velocità, AUTO del circuito e passaggio dal primo
al secondo giro. Durante il lampeggio del delta, il LAP TIME deve continuare
ad avanzare. Controllare rosso sui delta negativi, positivo senza fondo rosso,
REC/STOP e scaricamento dei dati dal Manager.

**Sfarfallio noto e lasciato in sospeso su richiesta dell'utente.** Questa
versione non cambia il pilotaggio LCD per tentare di risolverlo e non viene
dichiarata collaudata sull'hardware. Risultati software in [VERIFICA.md](VERIFICA.md).
