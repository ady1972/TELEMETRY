# Collegamenti per il collaudo Osptek 4,2″

Pinout per **ESP32-S3 DevKitC-1** e connettore **H1 a 14 pin** dell’adattatore Osptek
V1.0 «2.9 & 4.2 TP». La tabella accompagna la build monocromatica
**YDP420HT004-V3 / ST7305**. Per il pannello ricevuto a tre colori
**bianco, nero e rosso**, il riferimento Osptek è **YDP420HT005-V3 / ST7306**.
Osptek pubblica lo stesso schema H1 per entrambe le varianti. Verificare la
sigla sul flat e la revisione dell’adattatore ricevuto prima di cablare.
Per il tricolore serve una build ST7306 dedicata.
[Documentazione Osptek del tricolore touch](https://github.com/osptek/display-rlcd-4.2inch-300x400/tree/main/versions/YDP420HT005-V3).
Verificare le sigle del materiale ricevuto e individuare il pin 1 dalla serigrafia o dal
disegno del connettore. I numeri H1 qui sotto appartengono all’header a 2,54 mm.
A USB scollegata, inserire il flat nell’alloggiamento per il 4,2″ con i contatti
dal lato indicato dal connettore e chiudere il fermo.

## Adattatore H1 verso ESP32-S3

| H1 | Segnale Osptek | Collegamento ESP32-S3 | Funzione |
|---:|---|---|---|
| 1 | GND | GND | Massa |
| 2 | TP_INT | Libero | Il firmware legge il touch a intervalli di 20 ms |
| 3 | TP_SCL | GPIO41 | Clock I²C touch |
| 4 | TP_SDA | GPIO40 | Dati I²C touch |
| 5 | TP_RESET | GPIO42 | Reset touch, attivo basso |
| 6 | GND | GND | Massa |
| 7 | **RS** | **GPIO9** | Comando/dati ST7305 del 4,2″ |
| 8 | VDD_3V3 | 3V3 | Alimentazione dell’adattatore |
| 9 | TE | Libero | Sincronismo display |
| 10 | D/C | Libero | Comando/dati sul connettore FPC del 2,9″ |
| 11 | CS | GPIO10 | Selezione display, attiva bassa |
| 12 | SCL | GPIO12 | Clock SPI display |
| 13 | SDA | GPIO11 | MOSI SPI display |
| 14 | RESET | GPIO8 | Reset display, attivo basso |

H1 pin 8 va al **3V3 regolato**, con massa comune. Lo schema Osptek V1.0 collega
VDD LCD e TP-VDD a quella linea e mostra pull-up I²C da 4,7 kΩ verso 3V3.
Il datasheet del flat riporta 2,8 V tipici e 3,3 V massimi per VDD, mentre lo
schema dell’adattatore etichetta l’ingresso VDD_3V3. Il collegamento a 3V3 vale per
l’adattatore dello schema. Con una revisione differente verificare alimentazione
e livelli prima di accendere. Tenere i segnali a 3,3 V e il 5 V USB sul lato ESP32.

```text
 PC ── USB dati nativa ── ESP32-S3
                          ├─ 3V3 e massa ─────── H1/8 e H1/1,6
                          ├─ SPI + RS/RESET ─── H1/7,11,12,13,14 ── ST7305
                          ├─ I²C + TP_RESET ─── H1/3,4,5 ────────── FT3269
                          ├─ UART RX GPIO1 ◄─── TX MG902            opzionale
                          └─ SDMMC a 1 bit ──── socket microSD      opzionale
```

## GNSS MG902, microSD e USB

Collegare questi moduli dopo la prova display/touch. Usare una massa comune.

| Periferica | Collegamento | Dettaglio |
|---|---|---|
| MG902 | TX del modulo → GPIO1 | UART RX a 230400 baud, livelli logici 3,3 V |
| MG902 | GND → GND | Alimentare VCC secondo la specifica della scheda MG902 ricevuta |
| MG902 | RX libero | Ricevitore già configurato per UBX NAV-PVT a 25 Hz |
| microSD | CLK (contatto 5) → GPIO38 | SDMMC a 1 bit |
| microSD | CMD (contatto 3) ↔ GPIO21 | Pull-up esterno 10 kΩ a 3V3 |
| microSD | DAT0 (contatto 7) ↔ GPIO39 | Pull-up esterno 10 kΩ a 3V3 |
| microSD | VDD (4) → 3V3, VSS (6) → GND | Socket/modulo SDMMC a 3,3 V, con disaccoppiamento vicino |
| microSD | DAT1 (8), DAT2 (1), DAT3 (2) | Pull-up 10 kΩ a 3V3 se assenti sul socket |
| USB | Porta USB nativa della DevKit | Programmazione e log USB Serial/JTAG, D− GPIO19 e D+ GPIO20 già cablati sulla DevKit |

I numeri microSD sono quelli **dei contatti della scheda**. Sul modulo seguire le
sigle CLK/CMD/DAT0. Per il test usare una microSD FAT32. In questo collaudo le
operazioni richieste sono montaggio e smontaggio, senza formattazione o scrittura di file.

Fonte per H1 e flat. [Schema e datasheet Osptek YDP420HT004-V3](https://github.com/osptek/display-rlcd-4.2inch-300x400/tree/b79ce55f16f542d92d843eb70df323da3fec2d87/versions/YDP420HT004-V3)
