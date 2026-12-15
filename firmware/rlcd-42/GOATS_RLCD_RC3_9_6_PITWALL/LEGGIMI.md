# GOATS RLCD 4.2 RC3.9.6-PitWall

Variante sperimentale basata su ady1972/TELEMETRY, firmware/rlcd-42, RC3.9.5 PitWall. Il pacchetto ufficiale RC3.9.5 del Manager non include RC3.9.6.

## Collaudo
1. Salva sessioni e configurazione e conserva il pacchetto originale per il ripristino. Estrai i sorgenti in una cartella separata. Con ESPHome 2026.11.3 ed ESP-IDF 5.5.6 usa da questa cartella
   `esphome run goats_rlcd_rc3_9_6_pitwall.yaml --device COMX`
   sostituendo COMX con la porta del tuo RLCD. Usa un esemplare di sviluppo. Evita la cancellazione completa della flash.
2. Avvia il LapTimer normalmente. Verifica la versione RC3.9.6 e apri MENU → INFO DISPOSITIVO con KEY e BOOT. Il trattino indica un dato ancora assente. Esci con BOOT.
3. Per sincronizzare lascia aperta questa pagina a sessione ferma. Chiudi il Manager, apri il pannello 1.5 in Chrome o Edge, inserisci i dati Supabase e accedi. Il nuovo nome file può richiedere di salvare nuovamente URL e chiave pubblica. Premi Sincronizza identità USB e seleziona la porta. Non usare la funzione di emissione per un dispositivo già censito.
4. Verifica MAC, seriale e categoria prima di confermare. Se manca la categoria assegnala nel registro. Riavvia senza PC e ricontrolla INFO DISPOSITIVO. Verifica anche GPS, collegamento PitWall, sessioni e trasferimento USB prima dell'uso in pista.
5. Se cambia la categoria, ripeti la sincronizzazione. Se la NVS viene cancellata, risincronizza. Il seriale non cambia nel database. Nessuna modifica SQL ulteriore rispetto a GOATS 1.3.

## Protocollo USB Serial/JTAG, 115200, righe LF
GID_GET restituisce GID_DATA R42 MAC SERIALE CATEGORIA.
GID_SET MAC SERIALE CATEGORIA richiede la pagina aperta e restituisce GID_OK MAC SERIALE CATEGORIA o GID_ERR. NVS goats_id/record contiene solo MAC, seriale e categoria. L'accesso fisico alla pagina abilita la scrittura locale, senza firma o autenticazione crittografica. Questi dati sono informativi e non autorizzano aggiornamenti. Il Manager 5.4.15.27 include l’account facoltativo e il pacchetto locale.
