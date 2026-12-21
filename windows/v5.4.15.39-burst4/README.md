# GOATS RT Manager Windows V5.4.15.36 BURST4

Basata sulla [V5.4.15.38](../v5.4.15.38-burst4/README.md).
Avviare `AVVIA_GOATS_RT_MANAGER_V5.bat`.

Rileva via USB anche il factory **Osptek V1.0.0 N16R8** e propone
l’aggiornamento firmato V1.1.1 dal canale `n16r8`. La V1.0.0
`PINOUT_V2` ha lo stesso numero a display e un’identità applicativa
diversa. Il Manager verifica quell’identità prima di autorizzare il
pacchetto. Il canale N16R8 resta valido per le build PitWall V1.1.x.

## Note firmware condivise

Modificare [firmware_changelogs.json](../../firmware_changelogs.json) su
`main` per pubblicare le note. Aggiungere una voce sotto il modello e
usare la versione esatta del catalogo, per esempio `1.0.0` per
`OSPTEK_TOUCH_42`. Il campo `notes` è una lista di frasi.

Il Manager legge il file all’apertura dell’elenco firmware in Account
GOATS, con **Aggiorna elenco firmware** e con **Rileggi versioni** nella
schermata USB. Le modifiche vengono lette al prossimo aggiornamento
dell’elenco, dopo la propagazione su GitHub. Se la rete è indisponibile
restano leggibili le ultime note caricate durante l’esecuzione o quelle
incluse nel pacchetto. Il file contiene solo testo informativo. Firma,
compatibilità e installazione seguono il catalogo firmware esistente.

## Identità USB Osptek

La V5.4.15.36 riconosce il nuovo Osptek RLCD 4.2 Touch via USB come
`T42`, con MAC eFuse, seriale commerciale e versione applicativa.
Il registro account GOATS esistente gestisce proprietario e autorizzazione
all’aggiornamento. Per scrivere il seriale aprire **MENU → INFO GPS** sul
laptimer a sessione ferma.

Per Osptek con nuovo cablaggio, il Manager propone il canale firmato
`pinout-v2`. Verifica il modello e la variante dell’applicazione in flash
anche per gli aggiornamenti manuali. Il canale `standard` resta disponibile
per le versioni compatibili con il cablaggio precedente.

[Firmware Osptek V1.0.0 e schema](../../firmware/osptek-rlcd-42-touch/README.md)
