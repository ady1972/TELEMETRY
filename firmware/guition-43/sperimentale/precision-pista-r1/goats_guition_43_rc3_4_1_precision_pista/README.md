# GOATS GUITION 4.3 — PRECISION PISTA R1

**Build sperimentale per la prova su pista con GNSS reale.**
Deriva da RC3.4.1 PRECISION DIAG3. Il GNSS fisico alimenta il cronometro
via UART a 25 Hz, 230400 baud e buffer RX di 16.384 byte. Il logger
diagnostico rimane quello DIAG3 e separa gli scarti intenzionali dalle
perdite della coda.

- **A** resta ufficiale per display, best lap, settori e risultati Manager.
- **B** (iTOW del campione) e **C** (stima dell'attraversamento su iTOW)
  sono registrati nel log per il confronto.
- Il delta live e i delta settore usano le stesse regole e colori di DIAG3.
  Il nuovo rilevatore può riconoscere un passaggio sulla linea che DIAG3
  non registrava. In quel caso A usa l'istante locale di conferma,
  mentre B e C usano l'iTOW del primo campione sulla linea.
- C non viene usato oltre un intervallo di 80 ms fra i campioni ai lati
  del passaggio. I record PRECISION permettono di leggere separatamente
  validità e risultati. La traccia offline ricostruita da EVENT conserva
  la coppia disponibile al momento della conferma e può differire nel
  caso particolare del campione esatto sulla linea.

## Installazione e prova

Per un Guition già configurato usare il BIN applicativo in `download/`.
Il file `*.factory.bin` è per il flash iniziale da indirizzo `0x0`.
Lo splash mostra **PRECISION PISTA R1 – NON VALIDATO PER GARA**.

Selezionare il circuito, attendere il fix e `LOG SD`. A fine turno
terminare la sessione e usare **USB SD** per copiare il CSV ordinario e
tutti i nuovi `D*.BIN` da `GOATS/DIAG`. Se disponibile, conservare anche
il log della fotocellula o del transponder. Per l'analisi è importante
riferirsi alla stessa linea e poter abbinare i giri. Il CSV ordinario
conserva il formato Manager.

```sh
python tools/decode_diag.py D000000.BIN --out risultato
```

Per una sessione ruotata, passare tutti i BIN di quello stesso avvio in
ordine crescente. I tempi registrati dal firmware si trovano in
`comparison.csv`. Il tracciato diagnostico resta descrittivamente
compatibile con `FORMATO_DIAG3.md`.

## Ricompilazione

ESPHome 2026.7.3 ed ESP-IDF 5.5.5. Tenere YAML e cartella progetto affiancati.

```sh
python goats_guition_43_rc3_4_1_precision_pista/tools/source_manifest.py
esphome compile goats_guition_43_rc3_4_1_precision_pista.yaml
```
