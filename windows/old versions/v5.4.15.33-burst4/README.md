# GOATS RT Manager Windows V5.4.15.33 BURST4

[Scarica il pacchetto completo](https://raw.githubusercontent.com/ady1972/TELEMETRY/main/windows/GOATS-RT-Manager-Windows-V5.4.15.33.zip) · [SHA-256](https://raw.githubusercontent.com/ady1972/TELEMETRY/main/windows/GOATS-RT-Manager-Windows-V5.4.15.33.zip.sha256)

Nella sezione **Account GOATS** l'elenco firmware è integrato nella pagina, con il menu a tendina **Modello LapTimer**: Tutti i modelli, Guition 4.3, RLCD 4.2 monocromatico e Osptek RLCD 4.2 touch a colori. La tabella mostra versione, variante, data UTC, tipo di pacchetto e un breve changelog. Seleziona una riga per leggere le note complete sotto la tabella. Sono documentate le novità di 28 delle 31 versioni incluse; per le altre compare **Note di rilascio non disponibili**.

Il filtro agisce sull'elenco già caricato, conserva le date e rimane selezionato dopo l'aggiornamento. L'opzione Tutti i modelli ripristina l'elenco completo. La versione del Manager resta **V5.4.15.33**, come richiesto dall'utente per questa revisione dell'interfaccia.

La data indica l'ultima pubblicazione del binario nel suo percorso di distribuzione GitHub, ricavata dalla cronologia del file; non è dedotta dal nome o dalla data di compilazione. Le ripubblicazioni possono quindi avere una data successiva alla prima versione storica. I dati mancanti sono indicati come **Non disponibile**.

L'aggiornamento dell'elenco parte alla prima apertura della pagina Account e può essere richiesto con **Aggiorna elenco firmware**. Avviene in background. Sono consultati i pacchetti firmware del ramo `rc3-usb-packages`, i binari applicativi e completi presenti in `main` e quelli inclusi nei Manager precedenti. Le date già verificate vengono riutilizzate finché il binario resta identico. Il pacchetto include un elenco iniziale di 31 versioni verificate; in assenza di rete resta consultabile l'ultima copia salvata, con un messaggio esplicito. La finestra permette di ordinare le colonne.

L’elenco consulta dati pubblici: non invia account, password, token o dati dei dispositivi. L'elenco non effettua download o installazioni e comprende anche firmware che il Manager corrente non può installare. Le verifiche di proprietà, compatibilità, firma e integrità del flusso Firmware USB della V5.4.15.32 restano operative.

Estrai in una cartella nuova e avvia `AVVIA_GOATS_RT_MANAGER_V5.bat`. Per il login conserva il tuo `goats_project.json` con la configurazione pubblica del progetto. Le altre funzioni della [V5.4.15.32](../v5.4.15.32-burst4/README.md) sono conservate. Nessuna modifica firmware, GNSS, SQL o protocolli. Le note descrittive TXT sono in `documentazione/`.

Verifica software: 61 test eseguiti, uno saltato perché la fixture factory originale non è inclusa nella distribuzione; controllo online di 31 versioni e date, sintassi Python e inventario SHA-256. Nessuna prova hardware necessaria per l'elenco informativo; l'aggiornamento USB mantiene i limiti di collaudo già documentati.
