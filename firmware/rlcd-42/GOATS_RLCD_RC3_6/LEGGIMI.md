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
