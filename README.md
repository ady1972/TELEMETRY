# GOATS Telemetry — Pacchetti USB

## Cataloghi firmati per modello e variante

- [GOATS RT Manager Windows V5.4.15.22](GOATS-RT-Manager-Windows-V5.4.15.22.zip)
- [RLCD RC3.8-PitWall](signed-v2/RLCD_MONO_42/pitwall/GOATS-RLCD_MONO_42-RC3.8-PitWall.zip)
- [RLCD RC3.6 standard](signed-v2/RLCD_MONO_42/standard/GOATS-RLCD_MONO_42-RC3.6.zip)
- [Guition RC3.2](signed-v2/GUITION_43/standard/GOATS-GUITION_43-RC3.2.zip)

In **Firmware USB** rilevare il dispositivo e scegliere **Scarica firmware
da GitHub**. Il Manager propone la variante RLCD rilevata oppure consente
di selezionarla. Gli aggiornamenti successivi usano lo stesso Manager
quando pubblicati nel catalogo firmato del modello e della variante.

## Canale firmato RLCD — RC3.3

- [Manager Windows V5.4.15.20](GOATS-RT-Manager-Windows-V5.4.15.20.zip)
- [Pacchetto offline RLCD RC3.3](GOATS-RLCD_MONO_42-RC3.3.zip)

In **Firmware USB**, rilevare il laptimer e scegliere **Scarica firmware di
test da GitHub**. Il riavvio viene richiesto dopo la verifica della scrittura.

## RLCD 4.2 monocromatico RC3.2 — Collaudo USB

- [GOATS RT Manager Windows V5.4.15.19](GOATS-RT-Manager-Windows-V5.4.15.19.zip)
- [RLCD 4.2 monocromatico RC3.2](GOATS-RLCD_MONO_42-RC3.2.zip)

Nel Manager, aprire **Firmware USB**, rilevare il laptimer e selezionare
**Scarica RC3.2 da GitHub**. Per il percorso da disco, estrarre insieme
il BIN e il manifesto JSON. Build ESPHome 2026.7.3 verificata, collaudo
USB sul dispositivo da eseguire.

## RC3.1 — Ripartenza dopo il salvataggio
Build da [e9d5c97](https://github.com/ady1972/TELEMETRY/commit/e9d5c97) con ESPHome 2026.7.3.

- [GOATS RT Manager Windows V5.4.15.18 — avvisi firmware e riavvio dalla modalità BOOT](GOATS-RT-Manager-Windows-V5.4.15.18.zip)
- [Guition 4.3 RC3.1](GOATS-GUITION_43-RC3.1.zip)
- [RLCD 4.2 monocromatico RC3.1](GOATS-RLCD_MONO_42-RC3.1.zip)

In **Firmware USB**, rilevare il laptimer in modalità BOOT e scegliere
**Scarica RC3.1 da GitHub**. Per l'installazione offline usare lo ZIP
del modello e tenere insieme il firmware BIN e il manifesto JSON.
Le prove di compilazione e di ripartenza sono registrate nella
[PR RC3.1](https://github.com/ady1972/TELEMETRY/pull/37).

## Prima pubblicazione RC3

Build da [6ba487f](https://github.com/ady1972/TELEMETRY/commit/6ba487f) con ESPHome 2026.7.3.

- [GOATS RT Manager Windows V5.4.15.12](GOATS-RT-Manager-Windows-V5.4.15.12.zip)
- [Guition 4.3](GOATS-GUITION_43-RC3.zip)
- [RLCD 4.2 monocromatico](GOATS-RLCD_MONO_42-RC3.zip)

Aprire **Firmware USB** nel Manager. Rilevare il modello in modalità BOOT e scaricare il firmware da GitHub, oppure estrarre lo ZIP del modello e selezionare il file locale. Conservare il file BIN e il manifesto JSON insieme. Procedura e collaudo nella [PR RC3](https://github.com/ady1972/TELEMETRY/pull/37).
