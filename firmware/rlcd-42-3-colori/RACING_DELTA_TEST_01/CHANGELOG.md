# RACING DELTA TEST 01 — 30 novembre 2026

## TEST01 BOLD 4PX — 02/12/2026

- Tutti i divisori orizzontali/verticali e bordo esterno: singoli tratti 4px.
- Rimossi bordi delle singole celle e doppi tratti affiancati.
- Fondi rossi disegnati entro la nuova griglia; popup bordato 4px.
- Bold, GNSS, core, sessioni, CSV, profilo LCD e refresh invariati.


## TEST01 BOLD — 01/12/2026

- Caratteri rinforzati come TEST02, anche velocita, delta e testi verticali.
- Driver e refresh completo originali TEST01, GNSS e racing invariati.
- Nuovo ZIP BOLD; archivio originale preservato.

- Base separata STEP3N stabile (`12ffa14`); nessun parametro LCD/contrasto,
  frequenza di refresh o configurazione GNSS modificato.
- DELTA predefinita e persistente durante le sessioni; LAP TIME conservata.
- Verificati avvisi originali: DELTA post-giro 5 s/500 ms, NEW BEST LAP a
  schermo intero 3 s/500 ms, ritorno DELTA senza sospendere GPS o timer.
- AUTO sempre ON: primo passaggio valido, stop dopo 60 s senza movimento,
  riarmo automatico per sessioni successive. Input BOOT/menu sospeso nel loop,
  metodi conservati.
- Nuovi file CSV essenziali per giri, senza punti GPS/traccia persistenti.
  Data/ora, circuito, giro, tempo, S1/S2/S3, delta, best e vmax.
- Esteso l'archivio append-only esistente, senza formattare o cambiare gli
  slot OTA. Recupero dei file precedenti e gestione memoria piena/record interrotti.
- Incluso downloader USB da PC con controllo lunghezza/CRC, senza joystick.
- Prove software native e grafica verificata; collaudo in pista pendente.

## Stato del 1 dicembre 2026

Designata dall’utente come base funzionante con profilo Osptek stabile e
basso contrasto noto. Aggiunto STATO.md con integrazioni e collaudi ancora
pendenti. Nessuna modifica a sorgenti firmware, binari o ZIP originale.
