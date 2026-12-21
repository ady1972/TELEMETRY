
# GOATS RT - Istruzioni per Codex

## Obiettivo
Sviluppare firmware di telemetria kart per ESP32-S3,
con cronometraggio GNSS a 25 Hz.

## Piattaforme
- Guition 4.3": display 480x272, ESP32-S3.
- RLCD 4.2": display SPI, ESP32-S3.
- GNSS MG-902 con u-blox M9N.

## Firmware di riferimento
- Guition V1.0.15: riferimento stabile.
- Guition V1.0.22 RC2: correzioni data/ora, da collaudare; RC1 conservata.
- RLCD RC2: correzioni data/ora, base RC1 TEST26, da collaudare.
- RLCD TEST26: riferimento per cronometraggio e settori, conservato invariato.
- Allineamento tempi/funzionamento TEST26 e Guition V1.0.22 confermato
  dall’utente il 13/11/2026. Correzioni data/ora RC2 e prove pendenti in ROADMAP.md.

## Vincoli GNSS
Non modificare senza autorizzazione:
- Protocollo UBX NAV-PVT.
- Frequenza 25 Hz.
- Baud rate 230400.
- Configurazione UART e pin hardware.
- Costellazioni e configurazione del ricevitore.
- Acquisizione e gestione temporale GNSS.

## Grafica
- Conservare il layout originale di ogni dispositivo.
- Non modificare font, colori e posizionamento
  senza richiesta.
- Mantenere coerenti splash screen, schermata Info
  e versione firmware.

## Sessioni e microSD
- Preservare la registrazione dei punti GPS a 25 Hz.
- Non modificare il formato CSV senza richiesta.
- Evitare operazioni SD bloccanti durante il cronometraggio.
- Non modificare il protocollo di trasferimento USB
  senza autorizzazione.

## Wi-Fi e OTA
- Non introdurre Wi-Fi o OTA nei firmware
  senza richiesta esplicita.

## Gestione versioni
- Non sovrascrivere le versioni stabili.
- Utilizzare branch separati per le modifiche.
- Documentare le modifiche effettuate.
- Aggiornare coerentemente tutti i riferimenti
  alla versione firmware.
- Per ogni nuova versione firmware destinata al Manager, pubblicare il
  pacchetto ufficiale nel catalogo `signed-v4/<modello>/<variante>/` sul
  ramo `rc3-usb-packages`. Le pubblicazioni dei cataloghi precedenti sono
  conservate per le versioni già distribuite.
- Usare `tools/sign_firmware_catalog.py` con il binario applicativo verificato
  e la chiave privata Ed25519 corrispondente a signed-v4, custodita fuori
  dal repository. La procedura è nel [README del Manager V5.4.15.26](windows/old%20versions/v5.4.15.26-burst4/README.md).
  Se la chiave non è disponibile, preparare il binario e indicare che la
  pubblicazione dal Manager è in attesa di firma.
- Dopo la pubblicazione, verificare il download dal Manager corrente per
  il modello e la variante interessati e controllare che la versione
  restituita sia quella attesa. Gli aggiornamenti firmware compatibili
  usano il catalogo online e non richiedono un nuovo Manager.


## Compilazione
- Utilizzare ESPHome.
- Verificare la compilazione quando possibile.
- Non dichiarare funzionante un firmware
  senza test hardware.
- Non modificare file non pertinenti alla richiesta.

## Metodo di lavoro
1. Analizzare i sorgenti coinvolti.
2. Identificare dipendenze e possibili regressioni.
3. Applicare modifiche limitate e verificabili.
4. Eseguire controlli e compilazione se disponibili.
5. Riassumere file modificati e risultati.
  

## Android e Windows — migrazione Codex (15/11/2026)
- Leggere `docs/HANDOFF_MOBILE_WINDOWS.md` prima di lavorare sulle app.
- Conservare intatti i firmware durante la migrazione. Integrare le app in `main` solo su richiesta esplicita dell'utente.
- Le cartelle `mobile/` e `windows/` raccolgono progetti completi per versione: Android in `mobile/v0.2.1/`, Windows in `windows/old%20versions/v5.4.15.4-burst4/`. Conservare ogni versione in una sottocartella distinta.
- Dalle release Windows successive alla V5.4.15.5, raccogliere tutti i `.txt` descrittivi e le note di versione in `documentazione/` nella cartella della release. Lasciare nella radice i file funzionali richiesti da launcher, installazione o verifica (per esempio `requirements.txt` e `SHA256SUMS.txt`). Conservare invariati i pacchetti già pubblicati.
- Non considerare implementate funzionalità soltanto perché citate nelle chat.
- Verificare compatibilità dei protocolli, dei CSV e degli archivi storici.
- Non caricare credenziali, token o tracciati GPS personali.
- Compilare e testare quando possibile; distinguere test software da collaudo hardware.
