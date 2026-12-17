# GOATS Guition 4.3"

## V1.0.27 ID1 USB — Swipe in Racing

In Racing, uno swipe a sinistra, destra, in alto o in basso alterna
**DELTA** e **LAP TIME**. La scelta viene salvata come quella nel menu
**Modalità schermata**. Le finestre sovrapposte mantengono la precedenza.
L’archivio si apre da **MENU → SESSIONI**.

[Configurazione ESPHome](goats_guition_43_v1_0_27_id1_usb.yaml) ·
[Immagine applicativa](usb/GOATS-GUITION_43-1.0.27.bin) ·
[Manifesto SHA-256](usb/GOATS-GUITION_43-1.0.27.json) ·
[Catalogo signed-v4 del Manager](https://github.com/ady1972/TELEMETRY/tree/rc3-usb-packages/signed-v4/GUITION_43/standard).

## V1.0.26 ID1 USB — Schermate Racing e avviso Best Lap

Riprende dalla RC3 la scelta persistente **DELTA / LAP TIME** in
**Impostazioni → Modalità schermata**, il **NEW BEST LAP** a schermo intero
e la sezione **Opzioni gara** con **Avvisi giro** e **Check benzina**.
Ripristina anche i font in grassetto, il contrasto dei delta post-giro e
il filtro dei cali brevi dell’icona batteria. Le durate iniziali di Ultimo
giro e Best Lap sono di 5 secondi.

Base V1.0.25 ID1 con UART GNSS passiva a 230400 baud, buffer RX
da 4.096 byte e NAV-PVT a 25 Hz. I calcoli del cronometro e i colori
dei tre settori seguono la V1.0.25.

[Configurazione ESPHome](goats_guition_43_v1_0_26_id1_usb.yaml) ·
[Immagine applicativa](usb/GOATS-GUITION_43-1.0.26.bin) ·
[Manifesto SHA-256](usb/GOATS-GUITION_43-1.0.26.json) ·
[Catalogo signed-v4 del Manager](https://github.com/ady1972/TELEMETRY/tree/rc3-usb-packages/signed-v4/GUITION_43/standard).

## V1.0.25 ID1 USB — Base V1.0.22 RLCD26

Variante per verificare il fix GNSS sul Guition. Riparte dalla V1.0.22
RLCD26 USB con buffer RX da 4.096 byte, acquisizione passiva a 230400 baud
e NAV-PVT a 25 Hz. I colori e il motore dei settori sono quelli della V1.0.22.
Aggiunge l’identità USB ID1 con seriale G43, comandi GID e pagina Info.

[Configurazione ESPHome](goats_guition_43_v1_0_25_id1_usb.yaml) ·
[Immagine applicativa](usb/GOATS-GUITION_43-1.0.25.bin) ·
[Manifesto SHA-256](usb/GOATS-GUITION_43-1.0.25.json).

Compilazione con ESPHome 2026.7.3 ed ESP-IDF 5.5.5.
Il [catalogo signed-v4](https://github.com/ady1972/TELEMETRY/tree/rc3-usb-packages/signed-v4/GUITION_43/standard)
è destinato ai dispositivi già identificati dal Manager. Per la prima
preparazione da una V1.0.22 senza identità USB, consultare le
[istruzioni ID1](../../windows/v5.4.15.31-burst4/documentazione/LEGGIMI_COLLAUDO.txt).

## V1.0.24 ID1 USB — Buffer GNSS e colori dei settori

Base Guition V1.0.23 ID1, con buffer RX GNSS di 16.384 byte. Il fucsia
segnala il miglior tempo registrato per lo stesso settore nella sessione
di cronometraggio. In assenza di un nuovo best, i colori verde e rosso
confrontano il settore con quello del giro precedente completo. Il valore
numerico segue il riferimento ID1. Un delta visualizzato pari a zero è
neutro, salvo la priorità del nuovo best.

[ZIP ESPHome](usb/GOATS-Guition-1.0.24-ID1.zip) ·
[Configurazione ESPHome](goats_guition_43_v1_0_24_id1_usb.yaml) ·
[Immagine applicativa](usb/GOATS-GUITION_43-1.0.24.bin) ·
[Manifesto SHA-256](usb/GOATS-GUITION_43-1.0.24.json).

Il pacchetto da compilare usa ESPHome 2026.11.3 ed ESP-IDF 5.5.6.
Pubblicato nel [catalogo Manager signed-v4](https://github.com/ady1972/TELEMETRY/tree/rc3-usb-packages/signed-v4/GUITION_43/standard).
Il [workflow di firma](https://github.com/ady1972/TELEMETRY/actions/runs/49916004814)
ha verificato il download dal Manager. Collaudo USB e GNSS su hardware da eseguire.

## V1.0.23 ID1 USB — identificazione del dispositivo

[Immagine applicativa](usb/GOATS-GUITION_43-1.0.23.bin) · [Manifesto SHA-256](usb/GOATS-GUITION_43-1.0.23.json) · [Istruzioni di collaudo](../../windows/v5.4.15.31-burst4/documentazione/LEGGIMI_COLLAUDO.txt)

Copia verificata del firmware incluso nel Manager V5.4.15.31 per Guition 4.3 (G43).
La pagina Impostazioni → Info mostra MAC, seriale GOATS e categoria.
Per il primo passaggio dalla V1.0.22 serve una preparazione separata.
Questo BIN contiene solo l’applicazione. Non usarlo come immagine factory.
Il pacchetto originale **1.0.23 ID1 USB**, recuperato dalla chat e conservato
senza modifiche, è ora disponibile anche nella repository:

- [ZIP completo originale](usb/GOATS-Guition-1.0.23-ID1-TEST.zip) ·
  [SHA-256 dello ZIP](usb/GOATS-Guition-1.0.23-ID1-TEST.zip.sha256).
- [Configurazione ESPHome](goats_guition_43_v1_0_23_id1_usb.yaml) e
  [componenti originali](goats_guition_43_v1_0_23_id1_usb/), da tenere affiancati.
- Lo ZIP include l'applicazione, il factory, la tabella partizioni, i checksum
  originali e le note di collaudo del 15/12/2026.

Il BIN applicativo è identico a quello già pubblicato: SHA-256
`ebb7610f1ed30c96321f82ed394503d078e28db5e410e271bc855b7e191172eb`.
La pubblicazione archivia i file originali senza ricompilarli. Le note nello
ZIP descrivono lo stato del collaudo alla data della consegna originale.
La versione canonica del Manager resta `1.0.23`; **ID1 USB** è l'etichetta del
firmware. La voce è già selezionata in `firmware_visible.json`.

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

Variante GUITION per il collaudo via USB dal [Manager presente su `main`](../../windows/v5.4.15.18-burst4/).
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
