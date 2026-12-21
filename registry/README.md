# Registro GOATS 1.6

## Cronologia

| Commit | Versione | Modifica |
|---|---|---|
| bacabf5 | Windows 5.4.15.27 e RLCD RC3.9.6-PitWall | Account facoltativo, seriale in NVS e pacchetto firmware locale |
| 462bf05 | Windows 5.4.15.27 | Iscrizione e associazione tramite codice monouso |
| f8a215a | Windows 5.4.15.28 | Login con email e password, progetto preconfigurabile |
| 7337069 | Windows 5.4.15.29 | Sincronizzazione del seriale mancante sul monocromatico |
| f858765 | Windows 5.4.15.30 | Guition 4.3, Osptek 4.2 touch e permessi firmware |

Il firmware PitWall qui incluso è per RLCD. L’app Android separata non cambia. Per la RC3.9.6-PitWall resta in sospeso la firma del catalogo online. Seguire AGENTS.md prima di pubblicare su rc3-usb-packages.

## Installazione

1. Per un progetto Supabase vuoto esegui in ordine i tre file numerati in sql. Per passare da 1.3 a 1.6 esegui solo 03-modelli.sql. Se hai già installato 1.6 non devi ripetere la migrazione.
2. Crea e verifica il tuo utente in Supabase Authentication. Per il primo amministratore personalizza una copia privata di sql/amministratore.sql.example con l’email confermata ed eseguila nel SQL Editor. Non inserire dati reali nel repository.
3. Dalla radice del repository usa Python 3.10 o successivo ed esegui `python registry/prepara.py ../goats_project.json ../distribuzione-goats`. Usa il file di configurazione della copia preconfigurata o un JSON con project (Project URL) e publishable (Publishable key). La destinazione deve essere nuova. Conserva il pannello HTML per gli amministratori. Distribuisci ai clienti solo lo ZIP generato. I permessi dipendono dal database e dal ruolo autenticato.
4. Per le email facoltative pubblica la [funzione goats-invia](supabase/functions/goats-invia/index.ts) come Edge Function Supabase. Configura BREVO_API_KEY e GOATS_SENDER nei Secrets, con mittente verificato. Il deploy è separato dal merge Git. Usa Invia prova prima di inviare codici. Brevo conferma l’accettazione, non la consegna.

## Utilizzo e limiti

Nel pannello verifica il modello prima di emettere un seriale. Il MAC identifica la scheda. Sul monocromatico R42 usa Info dispositivo per sincronizzare il seriale. Guition G43 e Osptek T42 usano il registro senza modifiche al display. I codici emessi con Vault sono recuperabili dall’amministratore e monouso per il proprietario. Un codice precedente conservato solo come hash richiede la rigenerazione se smarrito prima dell’attivazione.

Per usare le funzioni ordinarie del Manager 5.4.15.31 puoi restare disconnesso. Per Firmware USB devi accedere con un account a cui è associato il dispositivo e avere il permesso di aggiornamento. Il nuovo flusso supporta RLCD mono e Guition 4.3. Osptek è escluso.

## Verifiche

- Da registry, con Node.js e @electric-sql/pglite 0.6.3, esegui `node test.mjs`. Autenticazione e Vault sono simulati.
- Da windows/old%20versions/v5.4.15.31-burst4 con le dipendenze installate esegui `python -m unittest test_goats_account test_goats_update_policy`.
- Verifica separatamente le porte USB sulle tre schede, la persistenza dopo riavvio, il servizio email reale e il catalogo online dopo la firma.
