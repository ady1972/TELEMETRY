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

La versione RC3.4 compare nello splash e nella schermata Info.
Il collaudo sul dispositivo resta da effettuare: aprire CIRCUITI,
scorrere l'elenco, selezionare un circuito e riaprire il menu per
verificare nome e asterisco.

Verifiche software: compilazione ESPHome 2026.7.3 / ESP-IDF 5.5.5
riuscita; test del menu con elenco vuoto, nomi misti, duplicati,
selezione e sostituzione del catalogo superati. Superato anche il
controllo esistente di salvataggio/scarto e ripartenza delle sessioni,
adattando solo in memoria il relativo harness alla revisione RC3.4.
Gli altri header e l'immagine splash sono identici a RC3.3.
