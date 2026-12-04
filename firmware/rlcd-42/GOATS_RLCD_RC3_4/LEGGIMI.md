# GOATS RLCD 4.2 monocromatico RC3.4

Unica correzione funzionale rispetto a RC3.3: elenco CIRCUITI in ordine
alfabetico, senza distinguere maiuscole e minuscole. La scelta manuale,
il cursore iniziale e l'asterisco del circuito attivo seguono lo stesso
ordinamento. Il catalogo memorizzato mantiene l'ordine originale.

Configurazione ESPHome: `goats_rlcd_rc3_4.yaml`, da tenere accanto alla
cartella `GOATS_RLCD_RC3_4` completa.

```sh
esphome compile goats_rlcd_rc3_4.yaml
```

La versione RC3.4 compare nello splash, nella schermata Info e
nell’intestazione applicativa ESP32-S3 (App version).
Il collaudo sul dispositivo resta da effettuare: aprire CIRCUITI,
scorrere l'elenco, selezionare un circuito e riaprire il menu per
verificare nome e asterisco.

Verifiche software: compilazione ESPHome 2026.7.3 / ESP-IDF 5.5.5
riuscita; test del menu con elenco vuoto, nomi misti, duplicati,
selezione e sostituzione del catalogo superati. Superato anche il
controllo esistente di salvataggio/scarto e ripartenza delle sessioni,
adattando solo in memoria il relativo harness alla revisione RC3.4.
Gli altri header e l'immagine splash sono identici a RC3.3.

## Pacchetto ESPHome

Estrarre `GOATS_RLCD_RC3_4_ESPHOME.zip` e copiare nella cartella di lavoro
ESPHome lo YAML `goats_rlcd_rc3_4.yaml` e la cartella `GOATS_RLCD_RC3_4`
affiancati. Aprire lo YAML ed eseguire la compilazione/installazione USB.

Il pacchetto comprende anche `GOATS_RLCD_RC3_4.factory.bin`, immagine
USB completa da scrivere a offset `0x0` con ESPHome Web o esptool.
Non eseguire una cancellazione completa della flash. Il binario factory
termina prima dell'area NVS prevista dalla partizione RLCD.

Il nome interno del nodo rimane `goats-rlcd-mg902-rc2` per conservare
l'identità già riconosciuta dal Manager. La versione del firmware è RC3.4.
Il pacchetto ESPHome non richiede la firma del catalogo del Manager.
