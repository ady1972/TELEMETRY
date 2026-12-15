## RC3.9.5-PitWall

**INDIETRO** è selezionabile con KEY e confermabile con BOOT breve.
BOOT lungo torna allo stesso menu precedente.


Ultimo giro e Best Lap hanno entrambi una durata predefinita di 5 secondi.
Variante per RLCD 4,2″ monocromatico basata su RC3.8-PitWall.
Tenere lo YAML `goats_rlcd_rc3_9_5_pitwall.yaml` accanto a
`GOATS_RLCD_RC3_9_5_PITWALL`.

### Qualifica e Gara

Le schermate usano il font Roboto Condensed Bold e scelgono la dimensione
in base ai pixel occupati da ciascun valore. In Gara le etichette sono
ruotate di 90° in senso antiorario, con **DELTA GIRO** e **VELOCITÀ**
orizzontali a sinistra dei rispettivi valori. In Qualifica ruotano
**GAP POLE**. La posizione usa un unico testo bold con prefisso P, come P1, P2 o P3. Prima della ricezione del dato compare P-. Il giro corrente e il delta giro
usano valori più grandi.

- **Qualifica** mostra delta personale e settori a sinistra. A destra mostra
  la posizione con prefisso **P**, **GAP POLE** e tempo del giro corrente. Con l'avviso post-giro
  abilitato lampeggiano soltanto il tempo appena concluso e il GAP POLE
  rilevato al passaggio, secondo la durata impostata. Poi tornano i valori live.
- **Gara** mostra il delta giro a tutta larghezza, poi S1–S3 e la fascia classifica con **DAVANTI**,
  **POSIZIONE**, **DIETRO**. In basso ci sono giro corrente e BEST LAP
  a sinistra e velocità GPS a destra.
  Con **Lampeggio** lampeggia il tempo del giro appena concluso e, se
  **Contenuto** è **Last + Delta**, anche il delta del giro. **Popup** mostra
  gli stessi valori fissi nei rispettivi riquadri per la durata impostata.
- Il delta personale negativo e i settori negativi usano il contrasto invertito.
  La posizione e i distacchi Gara si aggiornano dal feed Apex.

Per inviare GAP POLE usare GOATS RT Pilot 1.4. PitWall 0.6.9 è dedicata al muretto.
Con invio BLE v1, il GAP POLE resta assente quando si è dietro al leader.

### Uso

1. Sull’RLCD aprire **Menu → Bluetooth → Associa telefono**. Il display
   mostra per 60 secondi il codice da inserire nella richiesta Android.
2. In PitWall aprire **Telemetria → Associa lap timer**, scegliere il
   dispositivo e confermare il codice. Selezionare la gara Apex e il team
   nell'app. Usare il nome esatto del team pubblicato da Apex quando
   l’evento endurance conserva quel nome al cambio kart.
3. Premere **Avvia invio**. Il servizio PitWall usa la rete mobile e
   mostra separatamente lo stato Apex e lo stato BLE. Su Android 8–11
   la scansione richiede il permesso di posizione e la posizione attiva.
4. In Racing premere brevemente **KEY** per passare tra DELTA, LAP TIME,
   QUALIFICA e GARA. Per scegliere la schermata all’accensione usare
   **Opzioni gara → Modalità schermata**.
5. Associare fino a quattro telefoni ai box e premere **Avvia invio**
   su ciascuno prima della gara. La build di prova 1.3 può mostrare
   **Laptimer occupato**. Pilot 1.4 riprova automaticamente, entro i limiti di attesa dell’app. Quando il collegamento
   del telefono uscente cade, un altro telefono associato può subentrare
   mentre la sessione resta in corso. Se il primo telefono resta nel raggio
   Bluetooth, può mantenere il collegamento.
6. Per liberare un posto aprire **Bluetooth → Gestisci telefoni**,
   scegliere il telefono dall'indirizzo Bluetooth e confermare la rimozione.
   Prima di riassociare lo stesso telefono, rimuovere GOATS RLCD
   anche dalle impostazioni Bluetooth di Android.

### Protocollo

GATT protetto da associazione BLE con codice e bond persistente. Servizio
`6d6a0a88-4404-4381-9a4c-7621cee37101`, caratteristica di scrittura con risposta
`6d6a0a88-4404-4381-9a4c-7621cee37102`. La scansione di associazione filtra
l’UUID pubblicizzato `6d6a0a88-4404-4381-9a4c-7621cee37103`.

Il frame v1 è di 8 byte in ordine little-endian. Il byte 0 contiene la versione,
il byte 1 la validità (0 o 1), i byte 2–3 la posizione unsigned, 4–5 l’Interval
della riga del team e 6–7 quello della riga successiva. Per ogni distacco, un
intero signed non negativo esprime decimi di secondo, un valore negativo esprime
giri e `-32768` indica assenza. PitWall invia a ogni cambiamento e ogni due
secondi. Il display azzera i campi live alla disconnessione o dopo 6,5 secondi
senza frame. PitWall marca il feed scaduto dopo 30 secondi senza dati dal
decoder Apex e passa a stato non valido se perde la rete mobile.

Il frame v2 conserva i campi v1 e aggiunge il distacco dal leader ai
byte 8–9, con byte 0 uguale a 2. Usa la caratteristica di scrittura
`6d6a0a88-4404-4381-9a4c-7621cee37104`. Il telefono usa il frame v1
se il dispositivo espone solo la caratteristica precedente.

### Compilazione

```sh
esphome compile goats_rlcd_rc3_9_5_pitwall.yaml
```

La compilazione usa ESPHome 2026.11.2 ed ESP-IDF 5.5.6,
le risorse locali e il driver ST7305 (commit
`5a3e9456c94e2eb85280c24e6c2e18b1f7e03406`), e i font con licenza.
La prima compilazione usa il registro IDF per le versioni TinyUSB fissate nel YAML.

Per aggiornare via USB, usare il pacchetto della RC3.9.5-PitWall e il Manager
V5.4.15.23. Dopo il rilevamento in BOOT scegliere **Scarica firmware da GitHub**.
