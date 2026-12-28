# GOATS RLCD 4.2 RC3.9.6-PitWall-cron-C

Variante sperimentale per RLCD 4,2″ monocromatico ST7305, ESP32-S3 a 16 MB con
MG-902. Base RC3.9.6-PitWall da `main` al commit
`832cc417aa7fcd34df5bb249a09816651a0b2e9a`. Il nome mostrato è **RC3.9.6-PitWall-cron-C**. Nel catalogo Manager la build
è identificata come **RC3.9.8-PitWall**. Il riferimento per continuità iTOW, perdita fix
e finestra di 80 ms è Guition Precision Pista R1, commit
`ffad9e1d3ad951ee16346a9bad1d96bd33a1793c`, file `goats_precision.h`.

C usa la frazione di attraversamento del segmento in doppia precisione.
B usa l’epoca NAV-PVT del campione di attraversamento. Se il passaggio
tocca esattamente la linea sul segmento, il tempo del primo contatto è
confermato dal primo campione dal lato opposto. Un ritorno sul lato di
provenienza annulla il contatto. Il giro usa C per tutti i settori se
completo, altrimenti B per tutti i settori se completo. Una perdita di fix
o un reset interrompe la sequenza. Un giro senza riferimenti completi è
segnalato nel log seriale con `Giro non valido` e manca dall’archivio giri.
L’arrotondamento dei cumulativi verifica la somma esatta dei settori in ms.
Il delta live usa il Best Lap con la base del giro corrente. Quando manca
il riferimento per quella base, il delta segue la visualizzazione già
prevista per un dato assente.

## Flash manuale

Il BIN applicativo è per uno slot app del layout RLCD RC3.9.6 già installato.
Usa l’indirizzo dello **slot attivo** verificato sul dispositivo. Nel layout
originale app0 è a `0x10000` e app1 a `0x7d0000`. Salva le sessioni prima
del flash. Per compilare e installare dal pacchetto sorgenti, estrai lo ZIP
e usa ESPHome 2026.11.3 dalla cartella estratta.

```powershell
esphome run goats_rlcd_rc3_9_6_pitwall_cron_c.yaml --device COMX
```

Per aggiornare manualmente solo lo slot app, con ESP32-S3 in modalità BOOT,
usa esptool sostituendo `COMX` e `INDIRIZZO_SLOT` con i valori verificati.

```powershell
esptool --chip esp32s3 --port COMX write_flash INDIRIZZO_SLOT GOATS-RLCD-42-cron-C.app.bin
```

## Verifica offline

Dalla cartella della variante esegui il test dell’engine.

```bash
g++ -std=c++17 -Wall -Wextra -Werror -I . tests/cron_c.cpp -o /tmp/goats-cron-c-test
/tmp/goats-cron-c-test
```

Il test copre due settori intermedi, tempo giro e somma dei tre settori,
contatto confermato, tangenza, perdita fix, rollover settimanale, duplicato,
reset, gap 120 ms, ripiego coerente su B e confronto live sulla stessa base.

## Prova in pista

Verifica splash, acquisizione GPS e comportamento dei delta durante i giri.
Conserva il **CSV originale RLCD** e, se disponibile, l’**export del transponder**.
Abbina i giri sulla stessa linea di traguardo e scarta passaggi incompleti
prima del confronto dei tempi. Il test offline non sostituisce il collaudo
della scheda, della ricezione GNSS reale e del salvataggio su microSD.
