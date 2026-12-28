# Formato PRECISION DIAG2

Mantiene il framing GTD1, CRC32 e tipi DIAG1 descritti in `FORMATO_DIAG1.md`.
I campi interi e IEEE 754 binary64 sono little-endian. CONFIG a offset 24
nel payload indica schema 2 e a offset 28 indica interpolazione attiva.
Il tipo aggiunto è **18 (PRECISION)**, correlato al passaggio EVENT tramite
l'identificatore del campione e l'ordine del log.

| Offset payload | Tipo | Contenuto |
| ---: | --- | --- |
| 0 | uint16 | Settore da 1. Al traguardo è l'indice dell'intervallo finale |
| 2 | uint8 | Esito baseline, 1 split o 3 giro concluso |
| 3 | uint8 | Riservato |
| 4 | uint32 | Numero del giro baseline |
| 8 | uint32 | Durata settore/intervallo A, ms |
| 12 | uint32 | Durata giro A, ms oppure 0 allo split |
| 16 | double | Durata settore B, ms |
| 24 | double | Durata settore C, ms |
| 32 | double | Durata giro B, ms |
| 40 | double | Durata giro C, ms |
| 48 | uint32 | Campioni mancanti stimati dalla partenza. 0xffffffff se indeterminabili |

NaN indica un risultato sperimentale non valido. Nel CSV il campo è vuoto.
Quando manca uno split, la durata A al traguardo viene conservata come
`unsplit_finish_interval`. B e C non emettono un tempo per quel settore
incompleto. La qualità viene dal NAV-PVT corrente (fixType, numSV, hAcc in mm)
e resta vuota per un frame assente.

Il clock B/C sincronizza all'inizio e dopo perdita fix o iTOW fuori intervallo.
Per arretramenti non spiegati dal rollover o salti oltre 10 s apre un nuovo
dominio. Le durate richiedono estremi nello stesso dominio. Un duplicato
non produce un istante valido. La stima C usa due campioni validi distanti
al massimo 80 ms. Intervalli anomali vengono conteggiati anche quando B resta
calcolabile. Le soglie sono sperimentali. Il clock ufficiale resta indipendente.

Il limite è 32 MiB per file, compresi eventuali metadati. I file intermedi
riservano un record di spazio per la chiusura finale. Il writer sincronizza
e chiude al cambio file. Le parti successive continuano la stessa sequenza
senza ripetere START o modificare l'identificatore dei campioni. Aprire nel
decoder tutte le parti del singolo avvio, nell'ordine originale. Il decoder
rileva sequenze mancanti, code troncate e CRC errati. Un troncamento è
recuperabile fino all'ultimo record intero. L'opzione `--recover-tail` scarta l'ultimo record se il CRC è errato
nell'ultimo file e recupera il prefisso valido. Un CRC errato all'interno
del log interrompe l'analisi.
