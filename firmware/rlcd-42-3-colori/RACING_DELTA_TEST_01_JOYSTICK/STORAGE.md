# Archivio file e compatibilità

La STEP3N usa già `goatsfs` come archivio dedicato a journal; il subtype
`spiffs` della partizione non implica che contenga un volume SPIFFS montabile.
Questa variante estende quel filesystem proprietario con file riepilogativi
per giro, evitando una migrazione distruttiva a LittleFS/FAT.

Rimangono: nomi univoci `Sxxxxxx.CSV`, indice persistente ricostruito dal log,
lettura streaming, elenco/cancellazione logica e download GSD con CRC.
Non sono file direttamente montabili via USB MSC. Il trasporto rimane
Serial/JTAG, senza richiesta di joystick, driver SD o nuovi pin.

I record da 32 byte conservano CRC individuale. Le nuove sessioni sono
identificate da `Header.free=2`; i vecchi tipi 0/1 mantengono il loro formato
CSV di traccia. Due nuovi record LAP_A/LAP_B da 32 byte rappresentano un giro:
numero, tempo, S1/S2/S3, best, delta e vmax. Solo la coppia completa incrementa
le righe esportate. Un LAP_A senza LAP_B dopo un'interruzione è ignorato.
Un record con CRC errato rende l'archivio in sola lettura, preservando i file
precedenti validi. Un errore o memoria piena non arresta il motore giri.

Le scritture sono sincrone brevi del driver flash IDF, **non una promessa di
latenza nulla**; vengono eseguite fuori PVT con massimo 256 byte per tick.
La coda RAM assorbe il lavoro. Non si scrive in flash ad ogni campione GPS.
NVS riserva blocchi di ID per evitare riutilizzi dopo cancellazioni/riavvii.

La tabella partizioni coincide byte per byte con STEP3N: app0 e app1 da
`0x6C0000` ciascuno, goatsfs da `0x200000`, NVS e altre partizioni conservate.
Nessuna riduzione degli slot OTA e nessuna nuova funzione OTA attivata.

Ritornando a firmware precedenti, i nuovi tipi di record non sono conosciuti:
può essere richiesta la nuova variante per leggere l'intero archivio. Non
riformattare per risolvere una mancata lettura. Esportare i CSV prima di una
eventuale cancellazione esplicita dell'archivio. Le cancellazioni logiche
non recuperano spazio fisico; non viene introdotto un erase automatico.

Nuove sessioni: nessun record POINT o coordinata GPS. I vecchi record POINT
rimangono accessibili senza essere cancellati. Il protocollo USB è invariato,
ma il contenuto CSV nuovo richiede un lettore di riepiloghi, non di tracce.
