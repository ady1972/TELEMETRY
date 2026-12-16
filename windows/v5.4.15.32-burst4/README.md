# GOATS RT Manager Windows V5.4.15.32 BURST4

[Scarica il pacchetto completo](https://raw.githubusercontent.com/ady1972/TELEMETRY/manager-v5.4.15.32/windows/GOATS-RT-Manager-Windows-V5.4.15.32.zip) · [SHA-256](https://raw.githubusercontent.com/ady1972/TELEMETRY/manager-v5.4.15.32/windows/GOATS-RT-Manager-Windows-V5.4.15.32.zip.sha256)

Dopo il login ad **Account GOATS**, il Manager verifica in background i firmware per i dispositivi associati al proprietario e abilitati agli aggiornamenti. L'avviso indica modello di LapTimer, seriale e versione disponibile. Sono supportati RLCD monocromatico (canale PitWall) e Guition 4.3; i dispositivi di altri utenti visibili all'amministratore sono esclusi.

Il controllo usa i cataloghi Ed25519 `signed-v4` e i firmware ufficiali inclusi, verificati con SHA-256. I cataloghi attualmente pubblicati sono precedenti alle versioni con identità USB richieste dal Manager: il software lo segnala e propone i pacchetti inclusi compatibili. Nuove release online richiedono la pubblicazione firmata descritta nella [V5.4.15.26](../v5.4.15.26-burst4/README.md).

In **Firmware USB** trovi **Verifica nuovi firmware** e **Storico download e installazioni**. Le ricevute distinguono scaricato da installato e verificato; comprendono data UTC, modello, seriale, MAC, canale, versione e SHA-256. Un download da solo non nasconde gli avvisi. La conferma arriva dopo scrittura/verifica USB e controllo dell'identità al riavvio, oppure quando il confronto del binario conferma che il firmware è già presente. Errori o scritture non confermate non producono ricevute di installazione.

Lo storico è locale a questo PC, nel registro delle impostazioni utente Windows (`GOATS/FirmwareHistory`), separato per progetto GOATS, account e dispositivo; sopravvive al cambio cartella/versione del Manager. Non contiene password o token e non viene sincronizzato tra PC. La versione installata su un dispositivo mai verificato, o aggiornato con altri programmi, richiede il confronto USB; il login da solo non interroga il dispositivo. Una nuova versione torna ad essere proposta; una versione già verificata, o precedente, viene esclusa per quella specifica unità e canale.

Estrai in una cartella nuova e avvia `AVVIA_GOATS_RT_MANAGER_V5.bat`. Per il login conserva il tuo `goats_project.json` con la configurazione pubblica del progetto, come nella V5.4.15.31. Non sono necessarie modifiche SQL. Le funzioni sessioni, circuiti, cloud, analisi, GNSS e USB della V5.4.15.31 sono conservate. Le note descrittive TXT sono in `documentazione/`.

Verifica software: test delle ricevute persistenti, account/dispositivi distinti, firme, cambio account, esiti USB simulati, logout prima/dopo il permesso di scrittura e regressioni account/accesso. Il collaudo con laptimer fisico resta da eseguire.
