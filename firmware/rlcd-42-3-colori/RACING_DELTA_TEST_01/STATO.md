# Stato revisione TEST01 BOLD 4PX

Utente: nessuna linea del diagnostico statico 1/2/3/4px sfarfalla.
Richiesta: griglia racing con singole linee 4px al posto dei bordi sottili
adiacenti. Implementata; conferma hardware sulla racing ancora necessaria.
Il risultato statico non certifica la stabilita del disegno dinamico.

# Stato revisione TEST01 BOLD

Richiesta utente: interrompere per ora le prove di sfarfallio e modificare
in grassetto la cartella TEST01. Soli caratteri rinforzati, da verificare
visivamente; non dichiarare risolto lo sfarfallio. GNSS/racing/refresh invariati.
ZIP originale congelato e tag base preservati. Nuovo pacchetto BOLD separato.
Per funzioni presenti e integrazioni pendenti vedere README.md e STORAGE.md.

## Stato e integrazioni della base originale (storico)

# RACING DELTA TEST 01 — base funzionante

Stato aggiornato il 1 dicembre 2026 su indicazione dell'utente.
**Base funzionante di riferimento con profilo Osptek stabile e basso contrasto noto.**
Questa designazione riguarda il riferimento scelto dall'utente, non certifica
come collaudate in pista tutte le funzioni implementate.

## Limiti noti

- Nero poco intenso, tendente al grigio; contrasto inferiore alla STEP3B.
- Profilo LCD Osptek HPM32 da conservare: non incorporare automaticamente
  i BLACK CONTRAST TEST. I test negativi non sostituiscono questa base.
- Nessuna modifica elettrica, di refresh o GNSS in questa designazione.

## Funzioni presenti nel firmware, da non confondere con integrazioni mancanti

- DELTA predefinita, rosso, settori e LAP TIME conservata nel codice.
- Lampeggio fine giro 5 s e NEW BEST LAP fullscreen 3 s, ritorno DELTA.
- AUTO SESSION ON, timeout 60 s e riarmo, riconoscimento AUTO del circuito.
- CSV essenziali dei giri nell'archivio flash, senza nuove tracce GPS;
  recupero USB con downloader incluso. Nessuna microSD richiesta.

Queste funzioni sono implementate e verificate in software. Restano da
validare sul dispositivo in pista: più sessioni consecutive, cronometro,
avvisi, salvataggi/download, latenza reale e funzionamento prolungato.
Non marcarle come assenti solo perché il collaudo hardware è ancora pendente.

## Integrazioni ancora da completare

- Joystick fisico e riattivazione della gestione menu/input attualmente sospesa.
- Selezione DELTA/LAP TIME dal joystick/menu, senza perdere il default DELTA.
- Importazione/analisi del nuovo CSV riepilogativo nell'interfaccia Manager:
  il trasferimento USB e il downloader esistono, l'importatore cartografico
  delle tracce non è il lettore appropriato per questi file essenziali.
- Miglioramento del contrasto solo dopo nuova validazione, senza perdere
  stabilità del display. I test rimangono separati.

MicroSD e aggiornamento OTA non sono requisiti di questa base. Gli slot OTA
sono conservati; non è stato aggiunto un servizio OTA. Non dichiararli già
integrati. Per storage/limiti/compatibilità leggere STORAGE.md e README.md.

## Pacchetto congelato

Firmware e ZIP originali della consegna `9226367`, senza ricompilazioni o
sostituzioni. Questa modifica aggiorna solo documentazione e stato.
SHA256 ZIP: `4cc459a9d694250c609524c886635e6cd3765e3c0d975ddc9a40595d638a6d04`.
