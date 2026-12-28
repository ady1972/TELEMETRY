# GOATS Guition 4.3"

## RC3.4.1 PitWall USB UI1 — Versione ufficiale

Il delta live è centrato verticalmente sia nel riquadro di LAP TIME sia
nel pannello principale di DELTA. I valori S1–S3 sono centrati nei loro
riquadri. La velocità usa Roboto grassetto a 72 px, con l'unità separata
nell'angolo inferiore destro del pannello.

Un settore neutro con un delta disponibile appare giallo. In Racing il
testo è nero sulla barra gialla. Nelle schermate PitWall il valore neutro
disponibile è giallo. Un settore senza valore resta neutro. Restano le
regole preesistenti per fucsia, rosso e verde e il metodo di calcolo dei delta.

[Progetto ESPHome completo](goats_guition_43_rc3_4_1_pitwall/download/GOATS_GUITION_43_RC3_4_1_PITWALL_UI1_ESPHOME.zip) ·
[Configurazione ESPHome](goats_guition_43_rc3_4_1_pitwall.yaml) ·
[Immagine applicativa USB](usb/GOATS-GUITION_43-RC3.4.1-UI1.bin) ·
[Manifesto SHA-256](usb/GOATS-GUITION_43-RC3.4.1-UI1.json).

Build ESPHome verificata. L'allineamento finale dei glifi e la resa
del giallo sono da verificare sul display fisico.

## CRON-C — Collaudo in pista

Variante sperimentale basata sulla UI1 ufficiale, con cronometraggio GNSS
interpolato. [Sorgenti, binario e verifiche](sperimentale/cron-c/).

## RC3.4.1 PitWall USB — Versione precedente e cambio automatico del telefono

Quando il telefono attivo si scollega, il GUITION torna disponibile per le
app PitWall dei telefoni già associati. Con più di un telefono associato,
per i primi 10 secondi dà precedenza agli altri. Se nessuno subentra,
accetta anche il telefono appena scollegato. Con un solo telefono associato,
la riconnessione è disponibile da subito.

Il telefono di riserva deve avere l’app PitWall in attesa di connessione.
Resta disponibile il cambio manuale dal menu Bluetooth. Il cambio aggiorna
i dati PitWall senza intervenire sul cronometro o sulla registrazione.

[Configurazione ESPHome](goats_guition_43_rc3_4_1_pitwall.yaml) ·
[Immagine applicativa](usb/GOATS-GUITION_43-RC3.4.1.bin) ·
[Manifesto SHA-256](usb/GOATS-GUITION_43-RC3.4.1.json).

## RC3.4 PitWall USB — Collaudo

Porting del protocollo PitWall della RLCD RC3.9.6 sul GUITION. Uno swipe
orizzontale in Racing scorre tra **LAP TIME**, **DELTA**, **QUALIFICA** e
**GARA**. La modalità scelta viene salvata. Qualifica mostra posizione
e distacco dalla pole. Gara mostra delta personale e distacchi davanti
e dietro. Entrambe mostrano tempi e settori.

**MENU → BLUETOOTH PITWALL** è accessibile anche dall’indicatore BT in
Qualifica e Gara. **Abbina telefono** apre la finestra PIN per 60 secondi.
Il dispositivo memorizza fino a quattro telefoni e riceve i dati da uno
alla volta. Per il cambio durante la gara, scegli il telefono associato
oppure **Automatico**, premi **Cambia telefono** e connettiti dall’app.
Per 30 secondi il telefono precedente non riprende la connessione.
La lista consente anche di rimuovere un telefono selezionato.

Il Bluetooth si spegne dopo 10 minuti senza una connessione autenticata.
Per riattivarlo, usa **Attiva / Spegni** o **Abbina telefono**. La radio
si avvia all’accensione del dispositivo.

[Configurazione ESPHome](goats_guition_43_rc3_4_pitwall.yaml) ·
[Immagine applicativa](usb/GOATS-GUITION_43-RC3.4.bin) ·
[Manifesto SHA-256](usb/GOATS-GUITION_43-RC3.4.json).

Collaudo con touchscreen, due telefoni e riaccensione Bluetooth da
eseguire sul dispositivo.

## RC3.3.2 USB — Data di compilazione nello splash

Lo splash mostra la data della build fornita da ESPHome in formato GG/MM/AAAA.

[Configurazione ESPHome](goats_guition_43_rc3_3_2.yaml) ·
[Immagine applicativa](usb/GOATS-GUITION_43-RC3.3.2.bin) ·
[Manifesto SHA-256](usb/GOATS-GUITION_43-RC3.3.2.json).

## RC3.3.1 USB — Swipe Racing e colori dei settori

Variante della RC3.3 USB. In Racing lo swipe a destra o sinistra alterna
**DELTA** e **LAP TIME** e salva la preferenza. L’archivio è in
**MENU → SESSIONI**.

Per S1–S3 il fucsia indica un settore più veloce del settore corrispondente
del Best Lap. Il verde indica un miglioramento rispetto al giro precedente
quando il tempo è pari o superiore a quello del settore del Best Lap.
Il rosso indica un settore più lento di entrambi i riferimenti.
I tempi uguali al giro precedente e i confronti senza riferimenti sufficienti
restano neutri, salvo un miglioramento rispetto al Best Lap.

[Configurazione ESPHome](goats_guition_43_rc3_3_1.yaml) ·
[Immagine applicativa](usb/GOATS-GUITION_43-RC3.3.1.bin) ·
[Manifesto SHA-256](usb/GOATS-GUITION_43-RC3.3.1.json).

## RC3.3 USB — Buffer GNSS da 16 KiB

Variante di prova della serie V1.0.22. Il buffer RX UART passa da 4 a 16 KiB.
L’acquisizione resta passiva su GPIO17 a 230400 baud, con NAV-PVT a 25 Hz.
Per il confronto sullo stesso Guition usare RC3.2 e RC3.3 e misurare il tempo
al primo fix e la frequenza NAV-PVT dopo più riaccensioni rapide.

[Configurazione ESPHome](goats_guition_43_rc3_1.yaml) ·
[Immagine applicativa](usb/GOATS-GUITION_43-RC3.3.bin) ·
[Manifesto SHA-256](usb/GOATS-GUITION_43-RC3.3.json).

La pubblicazione nel catalogo online signed-v4 richiede la firma Ed25519.
Il Manager V5.4.15.31 richiede la serie GUITION 1.0.23 o successiva con
identità USB. Questa build appartiene alla serie RC3.

## RC3.2 USB — Indicatore batteria

Variante GUITION per il collaudo via USB dal [Manager presente su `main`](../../windows/old%20versions/v5.4.15.18-burst4/).
[Configurazione ESPHome RC3.2](https://github.com/ady1972/TELEMETRY/blob/77bec9a/firmware/guition-43/goats_guition_43_rc3_1.yaml) · [Pacchetto applicativo](usb/GOATS-GUITION_43-RC3.2.bin).
L’icona arrotonda il
riempimento al pixel più vicino e mostra un calo solo dopo tre secondi sotto il
livello visualizzato. Per il collaudo, verificare il riempimento a fine carica,
poi osservare l’icona durante l’uso a batteria e dopo lo scollegamento USB.
La schermata «BATTERIA CARICA» ha un rilevamento separato, basato sulla tensione
misurata durante la ricarica USB.

## RC3.1 — Candidato da collaudare

Per ESPHome, tenere lo YAML accanto alla cartella con i componenti e le risorse.
[Configurazione ESPHome RC3.1](https://github.com/ady1972/TELEMETRY/blob/4c249067e2f524bc63283dae62bd6abdda6cabd0/firmware/guition-43/goats_guition_43_rc3_1.yaml) · [File del firmware RC3.1](https://github.com/ady1972/TELEMETRY/tree/4c249067e2f524bc63283dae62bd6abdda6cabd0/firmware/guition-43/goats_guition_43_rc3_1).

Per aggiornare via USB dal Manager Windows, usare il pacchetto del proprio modello.
[Scarica il pacchetto ZIP](https://raw.githubusercontent.com/ady1972/TELEMETRY/rc3-usb-packages/GOATS-GUITION_43-RC3.1.zip) · [Guida e verifiche](../../docs/RC3_USB.md).

## RC2 — Versione precedente

Ingresso ESPHome: `goats_guition_43_rc2.yaml`, affiancato alla cartella `goats_guition_43_rc2`.
[Correzioni, formato TA06NO01.CSV e piano di prova](goats_guition_43_rc2/RC2.md).
RC2 applica orario locale, nomi con giorno e data di registrazione nei dettagli.
Collaudo hardware previsto dall'utente nella settimana 16–22 novembre 2026.
Le note RC1 sotto descrivono la precedente base, conservata invariata.


Firmware ESP32-S3 per display Guition 480x272.

Versione precedente: **V1.0.22 RC1 RLCD26 USB**, base V1.0.22.
Ingresso ESPHome: `goats_guition_43_rc1.yaml`, affiancato alla cartella
`goats_guition_43_rc1`. [Note RC1](goats_guition_43_rc1/RC1.md).

L'utente conferma tempi e funzionamento allineati con RLCD TEST26
nell'ultimo test comparativo, comunicato il 13/11/2026. La promozione aggiorna le
etichette di versione; logiche e dati rimangono quelli della base provata.

Versioni precedenti conservate: V1.0.20, V1.0.21 diagnostica e V1.0.22.
Versione stabile di riferimento storico: V1.0.15.

[Roadmap comune](../../ROADMAP.md): orario RLCD, nomi dei file e data
esatta di registrazione nei dettagli. Correzioni non incluse in RC1.

Compilazione tramite ESPHome. Wi-Fi e OTA esclusi.
