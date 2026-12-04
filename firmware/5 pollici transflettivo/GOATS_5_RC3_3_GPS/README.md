# GOATS 5″ transflettivo — RC3.3 GPS

Versione per la **sola verifica del GPS**, come richiesto, basata sulla
**RLCD 4,2″ monocromatica RC3.3** (`firmware/rlcd-42/goats_rlcd_rc3_3.yaml`),
commit `89667c5f1ef2cec34c809e1c852c75da1a7b9abd`.
La base non è la RLCD tricolore né DIAG3.
Il suffisso `RC3.3-GPS` identifica il diagnostico, non una nuova release Racing.

## Installazione

Estrarre lo ZIP nella cartella ESPHome e tenere affiancati:

```text
goats_5_rc3_3_gps.yaml
GOATS_5_RC3_3_GPS/
  components/goats_rc33_gps/...
  tests/...
  README.md
```

Aprire **goats_5_rc3_3_gps.yaml** e installare via USB UART/CH340C della scheda.
In alternativa lo ZIP include `bin/firmware.factory.bin`, immagine completa per
ESPHome Web/flash USB a offset **0x0**. Il binario è per il 5″ VIEWE WB-B,
non per la RLCD. I log della porta USB UART sono a 115200 baud.
La prima compilazione da YAML richiede Internet per dipendenze e font.
Versione ESPHome usata per la verifica: vedere `VERIFICHE.txt`.

## Collegamenti per questa prova

Scheda **VIEWE UEDX80480050E-WB-B**, ESP32-S3, flash 16 MB, PSRAM octal 8 MB,
pannello RGB 800×480 non touch.

| Segnale | Collegamento |
|---|---|
| TX del GPS | **GPIO17** del 5″ — ingresso RX ESP |
| RX del GPS | **Scollegato**: il firmware non trasmette al GPS |
| GND | Comune tra scheda, GPS e alimentazione esterna |
| Alimentazione GPS | Quella prevista dal modulo effettivamente utilizzato |

Non servono pulsanti né microSD. Per questa prova lasciare vuoto lo slot.
GPIO10 non è un TX GPS in questo firmware: il filo GPIO10 → RX GPS usato dal
precedente DIAG3 va scollegato. La retroilluminazione GPIO2 parte al **50%**.

## Che cosa deriva dalla RC3.3

`components/goats_rc33_gps/m9n_passive.h` è una **copia byte per byte**
del parser della RLCD monocromatica RC3.3; hash e provenienza sono in
`ORIGINE.json`. Non sono cambiati checksum, decodifica, budget di lettura,
riconoscimento NMEA, finestre della frequenza o gestione UART del parser.

- RX adattato da GPIO1 della RLCD a **GPIO17**, libero sul profilo 5″.
- UART **230400 baud, 8N1**, buffer **8192 byte**, polling ogni **10 ms**.
- Nessun TX configurato, cambio baud, comando UBX, reset o configurazione GPS.
- Budget originale di **4096 byte** per poll.
- Frequenza NAV-PVT misurata nella finestra originale di circa **2 secondi**.
- Il callback Racing è sostituito da un osservatore diagnostico: conserva
  i campi raw NAV-PVT e applica lo stesso criterio di validità RC3.3
  (`fixType>=3`, gnssFixOK, almeno 4 usati, coordinate nei limiti geografici).
  Tipo di fix e flag sono mostrati anche separatamente.

Il ricevitore deve quindi essere **già configurato** come per la RC3.3:
UBX NAV-PVT, 230400 baud e 25 Hz attesi. NAV-SAT e NAV-DOP devono essere già
abilitati per mostrare visti, costellazioni e HDOP.
Questo diagnostico legge lo stato del modulo; non può abilitarne i messaggi
né correggerne la configurazione.

## Pagina fissa, senza comandi

Schermata unica con fondo bianco e testo nero, aggiornata ogni secondo.

| Campo | Origine/significato |
|---|---|
| Stato / FIX TYPE / gnssFixOK | Ricezione UART/UBX e campi raw NAV-PVT; validità secondo RC3.3 |
| VISTI | Satelliti NAV-SAT con **C/N0 > 0**, stesso conteggio della RC3.3 monocromatica |
| USATI | `numSV` di NAV-PVT |
| HDOP | hDOP da NAV-DOP, scala 0,01; non pDOP né metri |
| KM/H | Velocità al suolo NAV-PVT, visibile solo con dato valido e recente |
| LAT / LON / hAcc / iTOW | Posizione, accuratezza orizzontale e tempo GPS NAV-PVT |
| PVT Hz / UBX / CK ERR | Frequenza misurata, frame validi e frame scartati per checksum |
| BYTE / PVT / DUP | Byte ricevuti, PVT validati e iTOW consecutivi uguali |
| GAP | Massimo intervallo fra ricezioni PVT sull'ESP; include ritardi del loop |
| ETA PVT / SAT / DOP | Età dei dati in millisecondi; MAI se ancora assenti |
| GPS / GAL / BDS / GLO / SBAS | Visti per costellazione, sempre C/N0 > 0 |
| UP / DRAW / ETA DRAW | Uptime e contatori del disegno software |

PVT diventa scaduto dopo 3 secondi, SAT/DOP dopo 5, come nella schermata
RC3.3. I relativi valori diventano `--`. Velocità zero è una misura valida;
senza fix valido compare `--`. Coordinate e hAcc non validi non sono presentati
come misure correnti. Il conteggio VISTI può essere più basso rispetto a DIAG3,
che contava tutte le voci NAV-SAT anche con C/N0=0.
Un GAP elevato non dimostra da solo che il ricevitore abbia perso epoche.

Non sono importati motore giri, menu, sessioni, microSD, Manager, USB MSC,
Wi-Fi o OTA: il compito di questa variante è verificare la ricezione GPS.
I firmware RC3.3 originali e i precedenti diagnostici 5″ sono conservati.

## Display

Pin e profilo RGB del precedente 5″: PCLK **32,4 MHz invertito**, porch
orizzontali 24/136/40 e verticali 2/21/37; totale 1000×540, 60 Hz nominali.
PSRAM octal 80 MHz, cache 64 KB/linea 64 byte ed esecuzione da PSRAM;
ISR RGB in IRAM. LVGL a aggiornamenti parziali, buffer 25%, senza pausa idle.
Ogni 10 secondi scrive nei log lo stato del rendering e riprende LVGL solo
se risulta effettivamente in pausa.
Il contatore DRAW conferma il percorso software, non l'immagine fisicamente
visibile. L'assenza del precedente oscuramento resta da collaudare.

## Test software e prova sul dispositivo

Con Python 3 e g++:

```sh
python3 GOATS_5_RC3_3_GPS/tests/run.py
```

Il test verifica l'hash del parser originale ed esegue il componente effettivo
con ASan/UBSan: UART passiva fissa, UBX frammentati, checksum errato, visti e
costellazioni, HDOP, validità RC3.3, velocità zero, dati scaduti, duplicati,
budget di lettura e rollover del timer. Controlla che non vi siano scritture
UART o cambi baud. La compilazione ESPHome è documentata in `VERIFICHE.txt`.

Per la prova usare lo stesso ricevitore e antenna funzionanti sulla RLCD,
con gli stessi parametri già impostati. Lasciare acceso all'aperto e fotografare
l'intera pagina dopo alcuni minuti oppure conservare i log USB.
Il fix GNSS e la stabilità del display richiedono collaudo hardware e non sono
confermati dai test software o dalla compilazione.
