# GOATS GUITION 4.3 — PRECISION PISTA R1

Variante sperimentale di RC3.4.1 PRECISION DIAG3. Il GNSS fisico alimenta
il firmware via UBX NAV-PVT a 25 Hz, 230400 baud e con buffer UART RX da
16.384 byte. Il firmware conserva i comandi e il layout Guition della base.

## Cronometraggio e delta

| Metodo | Riferimento | Uso in R1 |
|---|---|---|
| A | Clock locale al riconoscimento del passaggio | Ufficiale per display, best lap, settori e sessioni |
| B | iTOW del campione GNSS | Confronto diagnostico |
| C | Istante interpolato tra i due campioni GNSS ai lati della linea | Confronto diagnostico |

Il delta live resta riferito al best lap. I delta dei settori e i colori
mantengono le stesse regole di DIAG3. Nei nuovi passaggi confermati dopo
un campione esattamente sulla linea, A usa l'istante di conferma e B e C
usano l'iTOW del primo contatto. Il riconoscimento richiede che il veicolo
esca dal lato opposto. Un contatto seguito da ritorno dallo stesso lato
non crea un giro o un settore. Per C la coppia deve essere utilizzabile
e distare al massimo 80 ms. I risultati non validi restano riconoscibili
nel log, con B disponibile separatamente quando calcolabile.

Il CSV ordinario conserva il formato Manager. Il logger DIAG3 scrive
A/B/C, campioni ai passaggi, qualità e validità su microSD. Protegge
gli attraversamenti quando la coda si riempie, distingue le riduzioni
intenzionali del dettaglio dalle perdite e ruota a 32 MiB per file.

## Verifiche e risultati

- ESPHome 2026.7.3 ed ESP-IDF 5.5.5. Compilazione riuscita. Verificati
  fingerprint, immagine ESP32-S3, offset dell'app nella factory e SHA256.
- Suite host e 12 casi limite sulla linea superati. Il replay offline
  TA28 di 8.512 campioni restituisce gli stessi sei risultati A, B e C
  prima e dopo la correzione.
- Nei sei replay preparatori TA28, tre con diagnostica BIN e tre RAM,
  B e C hanno restituito gli stessi risultati sugli stessi passaggi. A ha
  avuto un'escursione massima di 172 ms nelle prove BIN e di 140 ms in RAM.
  Le mediane dell'escursione per giro sono 68,5 ms in BIN e 66 ms in RAM.
  Il CSV ordinario scriveva sulla microSD in entrambe le configurazioni.
  [Risultati aggregati TA28](verifiche/TA28-BIN-RAM.csv)
- Nella prova analitica con velocità costante l'errore assoluto medio
  sul giro è stato 13,50 ms per B e prossimo a zero per C. Con accelerazione
  C è rimasto a circa 0,06 ms di errore medio. Con rumore indipendente
  sintetico da 0,75 m, l'errore medio è stato 34,76 ms per B e 26,49 ms
  per C, che in alcuni singoli casi è risultato peggiore. I 160 replay
  con campioni esattamente sulle linee hanno ora prodotto tempi validi
  per tutti i giri e settori.
  [Risultati sintetici aggregati](verifiche/attraversamenti-sintetici.csv)

Il collaudo di R1 sul Guition reale è ancora aperto. Le prove TA28
dimostrano ripetibilità a parità di dati. L'accuratezza assoluta in pista
richiede un riferimento indipendente sulla stessa linea. I dati pubblicati
qui contengono solo tempi e riepiloghi, senza coordinate o tracce GNSS.

## Uso e riferimenti

Sul Guition già configurato installare il BIN applicativo. A fine turno
terminare la sessione e usare **USB SD** per copiare il CSV e i nuovi
D*.BIN. Il decoder genera il CSV comparativo per giri e settori.

- [Installazione, logger e compilazione](goats_guition_43_rc3_4_1_precision_pista/README.md)
- [Rapporto delle verifiche e avvisi di compilazione](goats_guition_43_rc3_4_1_precision_pista/VALIDAZIONE.md)
- [Formato diagnostico](goats_guition_43_rc3_4_1_precision_pista/FORMATO_DIAG3.md)
