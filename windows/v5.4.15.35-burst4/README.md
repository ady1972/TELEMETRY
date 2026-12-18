# GOATS RT Manager Windows V5.4.15.35 BURST4

Estrai tutto in una cartella nuova. La configurazione pubblica [goats_project.json](https://raw.githubusercontent.com/ady1972/TELEMETRY/main/goats_project.json), nella stessa cartella di AVVIA_GOATS_RT_MANAGER_V5.bat, è già inclusa nello ZIP. Avvia AVVIA_GOATS_RT_MANAGER_V5.bat. Al primo avvio serve Internet per installare le dipendenze, incluso pywin32.

## Account GOATS

La V5.4.15.35 corregge il formato delle credenziali inviate a Windows e ne verifica la lettura dopo il salvataggio. Per provare l’accesso automatico seleziona “Ricorda accesso su questo PC Windows”, accedi, chiudi la finestra con la X e riapri il Manager. Il pulsante “Esci” cancella le credenziali salvate.

Su un PC personale attiva “Ricorda accesso su questo PC Windows” prima di accedere. Dopo un accesso riuscito email e password vengono protette da Gestione credenziali Windows per l’utente corrente e il progetto configurato. Chiudi il programma normalmente. Al riavvio il Manager riprova l’accesso automaticamente. Esci rimuove le credenziali. La sessione continua a scadere dopo 55 minuti. Puoi anche eliminare la voce GOATS-RT-Manager dalle credenziali generiche di Windows.

## Versione firmware e downgrade via USB

In **Firmware USB** accedi con l'account proprietario, scegli la porta e premi **Leggi identità e verifica account**. Dopo il riconoscimento del LapTimer il menu **Versione da installare** elenca le release compatibili con quel modello, in ordine dalla più recente. **Rileggi versioni** aggiorna l'archivio in background.

Scegli una versione e premi **Prepara firmware selezionato**: usa il file incluso oppure scarica esattamente quella release dal suo catalogo individuale firmato, non l'ultima versione per impostazione predefinita. Il Manager verifica firma, modello, dimensione e SHA-256, quindi confronta il binario con quello installato. Le note disponibili sono mostrate prima dell'installazione.

Premi **Aggiorna firmware via USB**. Se il pacchetto è precedente, compare **CONFERMA DOWNGRADE** prima della scrittura. Il backend rilegge la versione installata e blocca un downgrade privo di consenso esplicito, anche se il dispositivo è cambiato dopo il confronto. Scrittura, verifica, riavvio e controllo dell'identità usano il flusso USB esistente; lo storico registra anche il downgrade verificato.

Il flash con account mantiene il supporto per **Guition da 1.0.23** e **RLCD monocromatico da RC3.9.6-PitWall**: le release anteriori prive dell'identità USB richiesta restano escluse. Sono proposte soltanto immagini ufficiali incluse e verificate oppure pacchetti con firma signed-v4 valida. Un aggiornamento più recente del Manager non alza automaticamente il limite minimo per le release archiviate compatibili.

Il catalogo verificato durante il collaudo software propone Guition 1.0.23–1.0.27 e RLCD RC3.9.6-PitWall/RC3.9.7-PitWall; nuove release firmate compaiono senza cambiare Manager. I filtri dell'elenco informativo restano indipendenti dalle verifiche di installazione USB.

Verifica software: 77 test eseguiti (76 superati, uno saltato perché la fixture factory originale non è distribuita). Download reale di Guition 1.0.24 e RLCD RC3.9.7-PitWall verificato con firme e checksum; downgrade senza consenso, permessi, modello errato e annullamento coperti da test simulati. Il flash fisico/downgrade su LapTimer resta da collaudare. La versione del Manager rimane V5.4.15.35.

## Firmware visibili

All’avvio l’elenco si aggiorna in background da TELEMETRY, anche senza accesso. Per riprovare usa Account GOATS → Aggiorna elenco firmware. In assenza di rete viene conservata l’ultima selezione valida o la copia iniziale di 12 voci.

La pagina GOATS-Firmware.html in ady1972/REGISTRAZIONE-TELEMETRY legge i due rami e il file firmware_visible.json. Apri il file HTML scaricato in Edge o Chrome aggiornato. Salva su GitHub aggiorna il ramo main di TELEMETRY con il token fine-grained personale limitato a quel repository (Contents in lettura e scrittura). Il token non serve al Manager. Evita di condividere il token o di salvarlo in file.

La chiave _hiddenSigned ricorda le esclusioni esplicite. I nuovi pacchetti signed-v4 con binario e catalogo individuale valido vengono mostrati automaticamente anche prima del successivo salvataggio. I filtri riguardano l’elenco informativo. I controlli per installazione e download USB restano indipendenti. La patch sperimentale V5.4.15.33 non supporta la nuova chiave, quindi aggiorna i client prima del primo salvataggio.
