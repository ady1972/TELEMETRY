# GOATS RLCD 4.2 monocromatico RC3.6

In **Circuiti**, scorrere con KEY e premere BOOT sul circuito desiderato.
**Seleziona** attiva il circuito con la scelta manuale. **Cancella** apre
una conferma con **Annulla** già evidenziato. Per eliminare il circuito,
scegliere **Conferma cancellazione** con KEY e premere BOOT.

La cancellazione è salvata nel catalogo del laptimer. Se si elimina il circuito
attivo, il dispositivo torna alla ricerca automatica del circuito. Per
cancellare un circuito attendere la fine di eventuali sessioni e trasferimenti
del catalogo. Il circuito può essere reimportato dal Manager.

La RC3.6 legge i cataloghi esistenti. Usa un singolo blob NVS per le successive
scritture, mantenendo il formato GTC3 per i trasferimenti USB. Un ritorno a un
firmware precedente può mostrare l'ultimo catalogo salvato nel formato NVS
precedente. I file delle sessioni e il catalogo sul PC restano disponibili.

Tenere `goats_rlcd_rc3_6.yaml` accanto a `GOATS_RLCD_RC3_6` per ESPHome.

## RC3.6-PitWall.2

Base RLCD 4.2” monocromatico: commit
`d98ce91ffa8efd1920cd5c5cf43a2ac116e1dc6e` di `ady1972/TELEMETRY`,
cartella `firmware/rlcd-42`. Nel pacchetto PitWall il file d'ingresso
è `goats_rlcd_rc3_6_pitwall.yaml`.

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
4. In Racing premere brevemente **KEY** per passare da DELTA a LAP TIME a
   QUALIFICHE e GARA. In QUALIFICHE si vedono posizione e distacco dal primo.
   In GARA si vedono posizione e distacchi da chi precede e da chi segue.
   Per scegliere la schermata all’accensione usare
   **Opzioni gara → Modalità schermata**.
5. Premere **Interrompi invio** a fine turno. Per cambiare telefono usare
   **Rimuovi associazione** in PitWall e **Cancella associazione** sull’RLCD.
   Android mantiene i propri bond a livello di sistema. Se conserva il bond
   dopo la cancellazione sull’RLCD, dissociare GOATS RLCD anche nelle
   impostazioni Bluetooth del telefono prima di ripetere l’associazione.

### Protocollo

GATT protetto da associazione BLE con codice e bond persistente. Servizio
`6d6a0a88-4404-4381-9a4c-7621cee37101`, caratteristica di scrittura con risposta
`6d6a0a88-4404-4381-9a4c-7621cee37102`. La scansione di associazione filtra
l’UUID pubblicizzato `6d6a0a88-4404-4381-9a4c-7621cee37103`.

La caratteristica legacy riceve il frame v1 da 8 byte. Le app aggiornate
preferiscono la caratteristica `6d6a0a88-4404-4381-9a4c-7621cee37104`,
che riceve il frame v2 da 10 byte. In entrambi i frame il byte 0 contiene la
versione, il byte 1 la validità (0 o 1), i byte 2–3 la posizione unsigned,
4–5 l’Interval della riga del team e 6–7 quello della riga successiva.
Il frame v2 aggiunge ai byte 8–9 il Gap dal leader riportato da Apex.
I campi a 16 bit sono little-endian. Un distacco non negativo esprime
decimi di secondo, un valore negativo esprime giri e `-32768` indica assenza.
Il leader ha un Gap di `0,0 s`. Con le app precedenti GARA mostra gli
Interval e QUALIFICHE mostra la posizione. Per il Gap in QUALIFICHE
serve PitWall 0.6.7 o PitWall Pilota 1.1.

PitWall invia a ogni cambiamento e ogni due
secondi. Il display azzera i campi live alla disconnessione o dopo 6,5 secondi
senza frame. PitWall marca il feed scaduto dopo 30 secondi senza dati dal
decoder Apex e passa a stato non valido se perde la rete mobile.

### Compilazione

```sh
esphome compile goats_rlcd_rc3_6_pitwall.yaml
```

Build verificata con ESPHome 2026.11.2 ed ESP-IDF 5.5.6. Il pacchetto include
le risorse locali, il driver ST7305 (commit
`5a3e9456c94e2eb85280c24e6c2e18b1f7e03406`), i font con licenza, le copie
delle dipendenze TinyUSB alle versioni fissate e i binari applicazione e
factory. La prima compilazione usa il toolchain ESPHome e il registro IDF
per risolvere le versioni dichiarate nel YAML. La tabella partizioni coincide
con quella del binario factory RC3.6.
