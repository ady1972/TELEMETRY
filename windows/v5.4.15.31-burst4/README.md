# GOATS RT Manager Windows V5.4.15.31 BURST4

**[Scarica GOATS RT Manager Windows V5.4.15.31](https://raw.githubusercontent.com/ady1972/TELEMETRY/manager-v5.4.15.31/windows/GOATS-RT-Manager-Windows-V5.4.15.31.zip)** · [SHA-256](https://raw.githubusercontent.com/ady1972/TELEMETRY/manager-v5.4.15.31/windows/GOATS-RT-Manager-Windows-V5.4.15.31.zip.sha256)

## Account e aggiornamenti USB

Le funzioni ordinarie restano disponibili senza login. Per accedere a Firmware USB, entra in Account GOATS con il profilo associato al dispositivo. Se necessario, seleziona **Registra LapTimer via USB**. Gli aggiornamenti richiedono la verifica online del dispositivo e del permesso firmware.

Il nuovo flusso supporta RLCD 4.2 mono e Guition 4.3. RLCD colori/Osptek è escluso. Il pacchetto contiene RLCD RC3.9.6-PitWall e Guition 1.0.23 ID1 per uso locale. I cataloghi firmware online restano invariati.

Estrai in una cartella nuova. Per le funzioni online usa la copia preconfigurata oppure aggiungi il tuo `goats_project.json` accanto a `AVVIA_GOATS_RT_MANAGER_V5.bat`, quindi avvia il file BAT. Nessuna migrazione SQL richiesta.

Per il primo caricamento Guition consulta `documentazione/LEGGIMI_COLLAUDO.txt`. Il pacchetto di sviluppo Guition citato nelle note è separato. Collaudo su hardware da completare.

## Archivio delle versioni precedenti
Le indicazioni seguenti si riferiscono alla V5.4.15.30 e precedenti.
# GOATS Windows — Manager V5.4.15.30 BURST4

## V5.4.15.30 · Registro dei tre modelli

Installa aggiorna.sql 1.6 dopo lo schema 1.3. Usa il pacchetto con goats_project.json preconfigurato per GOATS Racing. Il pacchetto generico su GitHub richiede questo file con project (URL https://…supabase.co senza barra finale) e publishable (chiave pubblica). Il Manager controlla il permesso firmware per MAC prima del download e della scrittura, anche locale. Serve Internet per questi controlli. La registrazione resta facoltativa e i dispositivi sconosciuti sono abilitati. I vecchi Manager non applicano questa regola.

Guition 4.3 e Osptek 4.2 touch richiedono un firmware GOATS con layout riconosciuto dalla pagina Firmware USB. Dopo l’emissione sul pannello chiudi il browser, ferma la sessione e scegli Account GOATS → Registra LapTimer via USB. Scegli COM, modello, seriale completo e codice. Se il riavvio automatico non riesce usa la modalità BOOT. La procedura legge la scheda e ne chiede il riavvio. Non riscrive il firmware. Il seriale per questi modelli è sul registro, senza modifica della schermata del dispositivo. Per il monocromatico resta disponibile la procedura qui sotto.

## V5.4.15.29 · Sincronizzazione e registrazione USB

Per un RLCD già censito ma senza seriale sul display, apri MENU → INFO DISPOSITIVO sul LapTimer e lascia la pagina aperta. Chiudi il pannello web, accedi come amministratore e aggiorna l’elenco. Premi Registra LapTimer via USB e seleziona la porta. Il Manager verifica il MAC e propone il seriale già emesso. Conferma la scrittura. Il Manager rilegge l’identità prima di chiedere il codice monouso. Per un cliente futuro annulla la richiesta del codice, lasciando il dispositivo da registrare. Per associarlo al tuo account inserisci il codice e verifica lo stato Mio. Non occorre emettere un nuovo seriale.

Estrai tutto e apri AVVIA_GOATS_RT_MANAGER_V5.bat. Nel pacchetto preconfigurato apri Account GOATS e inserisci solo il tuo indirizzo email come nome utente e la password. La configurazione pubblica del progetto viene letta da goats_project.json nella cartella del Manager. La copia generica su GitHub, in assenza del file, usa i dati già memorizzati da V5.4.15.27 sullo stesso PC. Serve lo schema GOATS 1.3. La sessione resta in memoria e si chiude localmente con Esci.

L’amministratore vede anche le unità da registrare. Togli la spunta al registro amministratore per limitare la vista alle sole unità già collegate al tuo utente. La sola consultazione non richiede una porta USB. Crea account usa le impostazioni del progetto Supabase per iscrizione e conferma email. Distribuisci lo ZIP preconfigurato ai clienti. Il file di configurazione contiene solo project e publishable. Prima della consegna sincronizza il seriale con il pannello 1.5. Lascia il dispositivo da registrare. Il proprietario accede, collega il LapTimer acceso in modalità normale, chiude altri programmi che usano la porta e preme Registra LapTimer via USB. Conferma il seriale con il codice monouso. La funzione goats_claim associa l’account secondo auth.uid(). Il controllo USB non è un’attestazione crittografica. Gli altri utenti vedono solo le proprie unità tramite le regole RLS. Nessun accesso obbligatorio per usare il resto del Manager.

Con il dispositivo RLCD 4.2 monocromatico rilevato in Firmware USB, scegli Firmware PitWall e poi Catalogo locale · RC3.9.6-PitWall. In alternativa usa Apri file firmware locale e seleziona firmware/GOATS-RLCD_MONO_42-RC3.9.6-PitWall.json. Il binario è incluso con SHA-256 fissato nel Manager. Il catalogo online signed-v4 richiede una pubblicazione firmata separata. Dopo il riavvio sincronizza il seriale con il pannello 1.5, lasciando aperto Info dispositivo. Collaudo hardware ancora necessario. Le note seguenti si riferiscono alle versioni precedenti.

## V5.4.15.26 · Nuova chiave dei cataloghi online

Questa versione usa la nuova chiave pubblica Ed25519 per Guition,
RLCD monocromatico standard/PitWall e Osptek. Il download online cerca
i cataloghi in `signed-v4` sul ramo `rc3-usb-packages`. I cataloghi
precedenti restano disponibili ai Manager già distribuiti.

Per firmare i pacchetti sul PC che custodisce la chiave privata, dalla
radice di TELEMETRY eseguire in PowerShell:

```powershell
python tools/rotate_firmware_catalog.py "$env:LOCALAPPDATA\GOATS\firma\goats-firmware-ed25519-v2.raw" "..\TELEMETRY-pacchetti" "..\GOATS-cataloghi-firmati-v4.zip"
```

La procedura verifica i binari precedenti rispetto ai manifesti e alle
firme già distribuite e aggiunge il pacchetto Osptek V0.0.11. Lo ZIP contiene
i pacchetti rifirmati e gli indici più recenti dei quattro canali.
Per pubblicare, consegnare solo lo ZIP e conservare la chiave sul PC.
Fino alla pubblicazione su GitHub si può usare il pacchetto Osptek
incluso tramite **Apri file firmware locale**.



## Aggiornamento Osptek RLCD 4,2″ touch

Il Manager rileva l’Osptek con layout flash da 8 MB e firmware Osptek
compatibile a partire dalla V0.0.4. Il riconoscimento usa le partizioni
e l’identità applicativa. Se ci sono più lap timer, selezionare la COM
dell’unità da aggiornare.

1. Collegare la porta USB nativa e scegliere **Entra in BOOT e rileva**.
2. Scegliere **Apri file firmware locale** e selezionare
   `firmware/GOATS-OSPTEK_TOUCH_42-0.0.11.json`. Il BIN applicativo
   corrispondente è nella stessa cartella.
3. Scegliere **Aggiorna firmware via USB**, attendere la verifica e poi
   riavviare il lap timer.

La V0.0.11 inclusa viene verificata con lo SHA-256 integrato nel
Manager. Per **Scarica firmware da GitHub** serve il catalogo Ed25519
pubblicato in `signed-v4/OSPTEK_TOUCH_42/standard/` sul ramo
`rc3-usb-packages`. Per prepararlo, usare il BIN applicativo con lo
strumento `tools/sign_firmware_catalog.py` dalla radice della repo:

```text
python tools/sign_firmware_catalog.py OSPTEK_TOUCH_42 0.0.11 windows/v5.4.15.26-burst4/firmware/GOATS-OSPTEK_TOUCH_42-0.0.11.bin CHIAVE_PRIVATA CHECKOUT_PACCHETTI
```

La chiave privata deve restare fuori dal repository.



I download dalla microSD via USB seriale vengono importati nell’archivio
sessioni attivo, nella sottocartella `session_files`. L’elenco Sessioni si
aggiorna al termine del trasferimento. La destinazione segue la cartella
selezionata e applicata in Impostazioni.

Per i nuovi firmware compatibili basta pubblicare il pacchetto nel catalogo
firmato del modello e della variante. Il Manager scarica la versione
corrente da GitHub e, quando disponibile, legge la versione dal firmware
installato per confrontarla con quella scaricata.

Progetto completo derivato dalla [V5.4.15.10](../v5.4.15.10-burst4/README.md).
Le versioni precedenti sono conservate nelle rispettive cartelle.

## Animazione dei giri

In **Analisi**, accanto ad **ANIMA GIRI**, il selettore Velocità offre **0,5x,
1x, 2x, 5x e 10x**. Le stesse opzioni sono disponibili nella mappa a schermo
intero, che riprende la velocità scelta nella pagina Analisi.

Si può cambiare velocità durante la riproduzione mantenendo il punto raggiunto.
Nel fullscreen **S** passa ciclicamente alla velocità successiva; dopo 10x torna
a 0,5x. Play/Pausa, Reset e le altre scorciatoie mantengono il funzionamento.
La velocità iniziale rimane 1x.

## Sessioni e circuiti con Android

Con Android **V0.2.3**, selezionare su entrambi i dispositivi la stessa cartella
cloud. Sul PC: **Importa Sessioni → Cloud Sync → SINCRONIZZA ORA**.
L'opzione automatica controlla la cartella ogni 15 secondi mentre il Manager è
aperto. Usare una cartella locale gestita dal client cloud; non condividere il
file SQLite. Nel telefono è richiesto un provider con accesso alle cartelle.

I file originali delle sessioni sono deduplicati per SHA-256; i circuiti usano
revisioni JSON nella sottocartella `circuiti/`. Le modifiche concorrenti sono
conservate come varianti. Note, database, impostazioni e credenziali rimangono
locali. Le eliminazioni delle sessioni dal Manager rimuovono i relativi file
e vengono ricevute anche dal Mobile V0.2.3 al sync successivo. Vedere la
[guida operativa](../../docs/CLOUD_SYNC_MOBILE_WINDOWS.md).

## Importazione, avvio e cancellazione dei file

- Ogni importazione copia gli originali in `session_files/` nell'archivio sessioni
  configurato. Il database punta alla copia gestita, disponibile anche dopo aver
  scollegato la microSD. Con Cloud Sync configurato, i file vengono pubblicati
  dopo l'importazione anche se il controllo periodico è disattivato.
- Ad ogni apertura il Manager controlla la cartella condivisa, importa i nuovi
  file nel proprio database e mantiene gli ID e le note delle sessioni già note.
  L'opzione ogni 15 secondi serve per ricevere altri aggiornamenti mentre è aperto.
- Le sessioni storiche vengono collegate a copie gestite quando gli originali
  indicati nel database sono ancora disponibili. Le sorgenti mancanti sono
  segnalate; le sessioni nel database non vengono cancellate né ricostruite.
- **Elimina** chiede conferma e rimuove le voci dal database e i file con lo stesso
  contenuto nell'archivio e nella cartella condivisa. Se un file contiene più
  sessioni, la conferma indica che saranno eliminate tutte quelle del file.
  Non vengono rimossi sorgenti esterni a queste cartelle o file sulla microSD.
- Una ricevuta in `sessioni_eliminate/` evita che un telefono offline ripubblichi
  la vecchia copia. Android V0.2.3 rimuove le sessioni e le sue copie al sync.
  Usare entrambe le nuove versioni: la V0.2.2 non gestisce queste ricevute.
  I circuiti mantengono la gestione dei conflitti e non propagano eliminazioni.
- Errori cloud o file bloccati vengono segnalati; il sync successivo ritenta le
  rimozioni. Non cancellare `sessioni_eliminate/`: contiene lo storico necessario
  a impedire la ricomparsa di file eliminati. Non è implementato il ripristino
  automatico di sessioni cancellate.

## Configurazione GNSS diretta USB-UART

Collegare direttamente il ricevitore MG-902/u-blox M9N tramite USB-UART.
In **GNSS**, scegliere la COM e il baud attuale; leggere la configurazione,
selezionare GPS, Galileo, GLONASS, BeiDou, SBAS e/o QZSS e il protocollo di uscita:

| Uscita UART1 | Messaggi essenziali automatici |
|---|---|
| UBX | NAV-PVT + NAV-DOP a ogni soluzione; NAV-SAT circa 1 Hz |
| NMEA | GGA + RMC |
| UBX + NMEA | NAV-PVT + NAV-DOP; NAV-SAT circa 1 Hz; GGA + RMC |

**NAV-SAT** rende disponibili i dettagli dei satelliti e **NAV-DOP** l'HDOP,
consumati dai firmware Guition/RLCD attuali. Le RC2 sono in ricezione passiva:
leggono questi messaggi ma non li abilitano all'avvio. La routine di setup nel
file header Guition contiene il profilo 25/25/1 Hz, ma non è richiamata dalla RC2.
Per verificare i riferimenti vedere `documentazione/GNSS.md`.

Il Manager legge la frequenza di navigazione prima di applicare il profilo:
a 25 Hz imposta NAV-SAT ogni 25 soluzioni; a 10 Hz ogni 10. Con frequenze
frazionarie arrotonda il divisore verso l'alto. Se la navigazione è più lenta di
1 Hz, NAV-SAT segue quella cadenza. Il log di lettura mostra stato, Hz e divisore.
Cambiare frequenza dal Manager ricalcola il divisore di NAV-SAT se era già attivo;
non lo attiva quando è disabilitato e non abilita UBX in un'uscita NMEA-only.
Il profilo UBX attiva invece automaticamente PVT, DOP e SAT.

Almeno una costellazione principale è richiesta; SBAS/QZSS richiedono GPS in
questo profilo. **APPLICA COSTELLAZIONI E PROTOCOLLO**, **IMPOSTA E SALVA
FREQUENZA** e **IMPOSTA E SALVA BAUD UART1** salvano automaticamente i parametri
in **RAM, BBR e FLASH**. La precedente casella opzionale non è più presente.
Il Manager verifica i valori nei tre livelli, inclusa la flash: NAK, timeout,
valori mancanti o diversi generano un errore e non un messaggio di successo.
Non ripiega silenziosamente su un salvataggio soltanto in RAM.

**LEGGI CONFIGURAZIONE GNSS** legge anche `CFG-RATE-MEAS` e `CFG-RATE-NAV`,
aggiorna la selezione della frequenza e riporta anche nel log intervallo misure, divisore NAV e
Hz di navigazione configurati, insieme al baud UART1. Esempi: 40 ms e divisore 1 = 25 Hz; 40 ms e
divisore 2 = 12,5 Hz. Sono valori di configurazione nominali, non una misura del
numero di messaggi ricevuti al secondo. Periodi/divisori non presenti tra i
preset rimangono rappresentati senza arrotondamenti.

Impostando un preset di frequenza si salvano insieme intervallo misure e
divisore 1. Applicare il solo profilo costellazioni/protocollo non cambia
frequenza o baud. Leggere la configurazione non scrive la flash. È possibile
salvare il baud attuale anche senza cambiarlo; cambiandolo il Manager ricollega
la seriale al nuovo valore e verifica i parametri salvati. Nessun reset viene
inviato automaticamente.

Il profilo disabilita NAV-STATUS e i messaggi NMEA standard elencati nel
modulo; eventuali ulteriori messaggi UBX già abilitati restano invariati.
NMEA da solo non è compatibile con il firmware GOATS che legge NAV-PVT.
Questa funzione non passa attraverso la USB del laptimer e non modifica firmware,
pin o protocolli di trasferimento GOATS. La configurazione della V5.4.15.11 deve
ancora essere verificata spegnendo e riaccendendo il ricevitore reale.
Dettagli in [documentazione/GNSS.md](documentazione/GNSS.md).

## Funzionalità conservate e avvio

Sessioni GRT8/GSA2/GSA3/CSV/JSON, archivio SQLite, editor circuiti, note,
confronto multi-sessione, replay, export JSON/CSV/GPX, AssistNow e USB/BURST4.
La mappa fullscreen conserva le caselle indipendenti per frenata, velocità in
curva e grafico velocità; il riquadro descrittivo sulla mappa resta rimosso.

Installare Python 3.10–3.14 (consigliato 3.13) ed eseguire
`AVVIA_GOATS_RT_MANAGER_V5.bat`. Entrypoint `goats_rt_manager_v5_4_15_30.py`.
Dipendenze in `requirements.txt`. L'aggiornamento firmware usa esptool 4.14.0.
Il bootstrap usa `%LOCALAPPDATA%/GOATS_RT_Manager`.
Nelle Impostazioni selezionare gli archivi esistenti se collocati altrove;
le credenziali e i dati non sono inclusi nel pacchetto.

I `.txt` descrittivi sono raccolti in `documentazione/`. Nella radice restano
`requirements.txt` e `SHA256SUMS.txt` (file funzionali). I manuali storici
inclusi descrivono le rispettive versioni. Verifica: `sha256sum -c SHA256SUMS.txt`.
Test software in `tests/cloud_gnss/` e `tests/windows_fullscreen/`.

Le note aggiunte nel database non vengono sincronizzate. I file sessione originali
conservano tutti i campi già presenti all’origine, incluse eventuali note in un
JSON esportato e poi importato come file.

## V5.4.15.26 — Firmware USB

La pagina **Firmware USB** rileva Guition 4.3 e RLCD 4.2 monocromatico in modalità BOOT.
Il numero di versione compare prima della conferma. Si può anche aprire
da disco un pacchetto compatibile.

Dopo una scrittura verificata il Manager chiede automaticamente al laptimer
di riavviarsi. Il tasto BOOT deve essere rilasciato durante il riavvio.
Consultare la [procedura RC3](../../docs/RC3_USB.md).

**Entra in BOOT e rileva** può riavviare il laptimer in modalità BOOT sulla
sua porta USB Serial/JTAG nativa dopo conferma. Sulle altre porte, entrare
in modalità BOOT con i pulsanti e usare lo stesso comando.

Dopo aver scelto il pacchetto, la pagina mostra il changelog del modello e
della versione selezionati. Se il firmware installato coincide con il pacchetto,
il Manager disabilita l'aggiornamento. Il controllo si ripete prima di scrivere.

La pagina evidenzia in rosso l'aggiornamento non necessario e in verde la
versione più recente confermata. **Riavvia laptimer** esce dalla modalità BOOT.


## Aggiornamenti USB da GitHub

Dopo **Entra in BOOT e rileva**, scegliere **Scarica firmware da GitHub**.
Per RLCD il Manager propone **Firmware standard** o **Firmware PitWall**
in base alla versione dichiarata dal laptimer. La variante è selezionabile
prima del download. Guition ha il canale standard.

Ogni catalogo viene verificato tramite una firma Ed25519. Il Manager verifica
anche modello, partizioni, slot e SHA-256 prima della scrittura. Il flash
richiede conferma e il riavvio è richiesto dopo la verifica della scrittura. Le versioni possono includere un terzo
numero, ad esempio RC3.9.1-PitWall.

Il catalogo dei pacchetti è nel ramo `rc3-usb-packages`, sotto
`signed-v4/<modello>/<variante>/`. Per pubblicare un aggiornamento, dalla
radice del repository eseguire:

```text
python tools/sign_firmware_catalog.py MODELLO VERSIONE APP.bin CHIAVE_PRIVATA CHECKOUT_PACCHETTI
```

Pubblicare in un unico commit sul ramo di distribuzione BIN, manifesti,
firma, ZIP e catalogo generati. Usare un numero di versione nuovo per ogni
build, con suffisso `-PitWall` per quella variante. La chiave privata raw
Ed25519 rimane fuori dal repository. La chiave pubblica è nel Manager.
