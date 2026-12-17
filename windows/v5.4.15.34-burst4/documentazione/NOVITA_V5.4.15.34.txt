# GOATS RT Manager Windows V5.4.15.34 BURST4

Estrai tutto in una cartella nuova. Se usi goats_project.json copia dalla cartella precedente solo questo file di configurazione. Avvia AVVIA_GOATS_RT_MANAGER_V5.bat. Al primo avvio serve Internet per installare le dipendenze, incluso pywin32.

## Account GOATS

Su un PC personale attiva “Ricorda accesso su questo PC Windows” prima di accedere. Dopo un accesso riuscito email e password vengono protette da Gestione credenziali Windows per l’utente corrente e il progetto configurato. Chiudi il programma normalmente. Al riavvio il Manager riprova l’accesso automaticamente. Esci rimuove le credenziali. La sessione continua a scadere dopo 55 minuti. Puoi anche eliminare la voce GOATS-RT-Manager dalle credenziali generiche di Windows.

## Firmware visibili

All’avvio l’elenco si aggiorna in background da TELEMETRY, anche senza accesso. Per riprovare usa Account GOATS → Aggiorna elenco firmware. In assenza di rete viene conservata l’ultima selezione valida o la copia iniziale di 14 voci.

La pagina GOATS-Firmware.html in ady1972/REGISTRAZIONE-TELEMETRY legge i due rami e il file firmware_visible.json. Apri il file HTML scaricato in Edge o Chrome aggiornato. Salva su GitHub aggiorna il ramo main di TELEMETRY con il token fine-grained personale limitato a quel repository (Contents in lettura e scrittura). Il token non serve al Manager. Evita di condividere il token o di salvarlo in file.

La chiave _hiddenSigned ricorda le esclusioni esplicite. I nuovi pacchetti signed-v4 con binario e catalogo individuale valido vengono mostrati automaticamente anche prima del successivo salvataggio. I filtri riguardano l’elenco informativo. I controlli per installazione e download USB restano indipendenti. La patch sperimentale V5.4.15.33 non supporta la nuova chiave, quindi aggiorna i client prima del primo salvataggio.
