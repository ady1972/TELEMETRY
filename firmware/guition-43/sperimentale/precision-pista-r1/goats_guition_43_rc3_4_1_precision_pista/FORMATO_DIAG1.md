# GTD1 — formato diagnostico, schema 1

Ogni record è lungo **128 byte**, little-endian. Non viene scritto il layout
nativo di strutture C++. I double sono IEEE754 binary64, i float binary32.

| Offset | Tipo | Contenuto |
| --- | --- | --- |
| 0 | 4 byte | ASCII `GTD1` |
| 4 | u16 | Tipo record |
| 6 | u16 | Lunghezza payload, 0–100 |
| 8 | u32 | Sequenza tentativi, incrementata anche se il record viene perso |
| 12 | u32 | Sequenza NAV-PVT associata, oppure 0 per record generali |
| 16 | u64 | Tempo ESP in microsecondi rilevato dall'osservatore |
| 24 | 100 byte | Payload, riempimento a zero |
| 124 | u32 | CRC32 IEEE dei primi 124 byte |

La sequenza NAV-PVT avanza anche per frame con checksum errato. Un frame
incompleto che non raggiunge la decisione checksum non genera un NAV-PVT
completo nel log. Il formato non è una cattura di tutti i byte UART.

## Tipi

Gli offset nella tabella seguente sono relativi al payload.

| Tipo | Nome | Layout |
| --- | --- | --- |
| 1 | START | 0: SHA base ASCII, 40 byte; 40: dicitura DIAG1 ASCII |
| 2 | PVT | Payload NAV-PVT con checksum valido, primi 100 byte al massimo |
| 3 | BAD_PVT | Payload NAV-PVT con checksum errato, stessi criteri |
| 4 | QUEUE | 0:u8 esito (0 inserito,1 duplicato consecutivo,2 piena); 4:u32 sample_ms; 8:u32 iTOW; 12:u32 profondità |
| 5 | CONSUME | 0:u32 sample_ms; 4:u32 iTOW; 8:u8 flag (bit0 accepts_samples,bit1 free_mode,bit2 fix) |
| 6 | EVENT | 0:u16 linea (0 traguardo,1.. intermedi); 2:u8 esito (1 intermedio,2 avvio,3 giro completo,4 sotto minimo); 4:u32 sample_ms; 8:u32 durata baseline; 12:u32 numero giro prima aggiornamento; 16:u32 sequenza campione precedente; 24/32/40/48:double lat/lon precedente e corrente |
| 7 | TRACK | 0:u32 revisione; 4:u8 presente; 5:u8 direction; 6:u16 numero intermedi; 8:float raggio; 12/20/28/36:double estremi linea; 44: nome fino a 55 byte |
| 8 | SECTOR | 0:u32 revisione; 4:u16 id linea; 8/16/24/32:double estremi; 40: nome fino a 59 byte |
| 9 | RESET | Reset motore baseline; payload vuoto |
| 10 | CLEAR | 0:u32 campioni scartati dalla coda baseline |
| 11 | STATS | Dodici u32, descritti sotto |
| 12 | END | Come STATS più 48:u32 motivo (0 non specificato,1 rilascio filesystem,2 limite dimensione); 52:u32 byte scritti prima di END; payload 56 byte |
| 13 | RX_META | 0:u16 lunghezza payload originale; 2:u8 checksum valido; 3/4:u8 checksum A/B ricevuti |
| 14 | CONTINUATION | Blocchi successivi fino a 100 byte dello stesso payload NAV-PVT; stessa sequenza sorgente |
| 15 | CONFIG | Nove u32: baud,Hz,UART RX byte,capacità logger,byte/record,capacità coda campioni,schema,clock baseline (0=millis),interpolazione (0=off) |
| 16 | ENGINE_STATE | Stato prima di `update`: 0:u32 sample_ms; 4:u32 iTOW; 8/9/10:u8 running/armed/have_previous; 12:u16 next_sector (indice da 0); 16:u32 lap_start_ms; 20:u32 lap_number |
| 17 | BUILD_INFO | 64 byte ASCII: SHA-256 dell'impronta sorgenti DIAG1, come in SOURCE_MANIFEST.json |

RX_META più PVT/BAD_PVT/CONTINUATION permettono di ricostruire un frame NAV-PVT
completo con classe 0x01, id 0x07, lunghezza, payload e checksum ricevuti.
Se mancano record, verificare sia sequenze sia lunghezza prima di usare il frame.
La geometria è serializzata con i double esatti; soltanto i nomi sono troncati.

## Contatori STATS/END

Dodici u32 consecutivi: tentativi prima del record, persi, frame NAV-PVT,
profondità logger, high-water logger, record scritti prima del record,
massimo write_us, massimo sync_us, massimo observer_us, massimo callback
parser_us (include drain/timing), massimo storage_tick baseline_us, errori
UART non disponibili (`0xffffffff`). `END` precede il sync/close finale;
da solo non attesta che un blackout successivo non abbia perso dati.

Reset di sessione, proprietà filesystem e boot sono ricostruibili dai record
e dal manifest. Il parser raw originale non viene modificato per risincronizzarsi
diversamente. Le decisioni anomale della baseline sono intenzionalmente osservate.
