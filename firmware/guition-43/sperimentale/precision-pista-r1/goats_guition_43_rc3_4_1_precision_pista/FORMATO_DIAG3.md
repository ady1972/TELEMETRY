# Formato PRECISION DIAG3

DIAG3 estende lo schema DIAG2. Il framing GTD1, la numerazione dei record,
la rotazione a 32 MiB, la fine file END e il tipo PRECISION (18) restano
compatibili. Il record CONFIG identifica lo schema 3.

## Controllo dell'occupazione

- Da 512 posti occupati, sospende ENGINE_STATE.
- Da 1024 posti occupati, sospende QUEUE e CONSUME nel log. Il campione
  corrente di cronometraggio continua ad aggiornarsi.
- Un gruppo RX_META, PVT/BAD_PVT e CONTINUATION viene omesso interamente
  se non entra nella quota dei primi 1536 posti.
- EVENT, PRECISION, TRACK, SECTOR, RESET, CLEAR e i metadati continuano
  a usare la coda FIFO completa da 2048 posti.

Le riduzioni intenzionali non consumano numeri di sequenza diagnostici.
Un frame grezzo omesso conserva il proprio identificatore GNSS, così un
salto tra ID del tracciato grezzo può essere distinto da un salto iTOW.
Una coda completamente piena o un guasto SD può ancora causare perdite.

## EVENT

I primi 56 byte del payload EVENT restano quelli DIAG2, comprese le
coordinate dei campioni prima e dopo il passaggio. I byte 56–71 contengono
i metadati del campione precedente e i byte 72–87 quelli del corrente.
Per ogni blocco di 16 byte:

| Offset | Campo |
|---:|---|
| 0 | iTOW del campione (uint32, ms) |
| 4 | millis locale del campione (uint32) |
| 8 | HDOP (float32) |
| 12 | Satelliti (uint8) |
| 13 | Flag CONSUME (uint8, bit 2 indica fix valido) |
| 14 | Campione disponibile (uint8, 1 per presente) |
| 15 | Riservato |

I campi sono little-endian. Il decoder usa questi dati anche se non trova
i frame PVT completi. Il confronto dei tempi rimane basato sui record
PRECISION registrati dal firmware.

## STATS e END

I primi 48 byte mantengono i contatori DIAG2. Agli offset 48 e 52
restano il motivo di chiusura e il numero di byte prima di END.
Entrambi i tipi usano ora 68 byte. Agli offset 56, 60 e 64 si trovano,
come uint32, gli ENGINE_STATE omessi, il totale QUEUE/CONSUME omessi e
il numero di interi frame grezzi omessi. Una riduzione intenzionale
rende incompleto il tracciato diagnostico grezzo anche quando
`record_sequence_intact` è vero. Per i campioni mancanti per giro
consultare `missing_samples` nel CSV comparativo.
