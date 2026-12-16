# Collegamenti per il collaudo Osptek 4,2″

Pinout per **ESP32-S3 DevKitC-1** e connettore **H1 a 14 pin** dell’adattatore Osptek
V1.0 «2.9 & 4.2 TP» con pannello **YDP420HT005-V3 / ST7306** a tre colori,
**bianco, nero e rosso**. Il cablaggio del pannello è valido fino alla V0.0.12.
Osptek pubblica lo stesso schema H1 per le due varianti touch da 4,2″.
Verificare le sigle del materiale ricevuto e individuare il pin 1 dalla serigrafia o dal
disegno del connettore. I numeri H1 qui sotto appartengono all’header a 2,54 mm.
A dispositivo spento, inserire il flat nell’alloggiamento per il 4,2″ con i contatti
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
| 7 | **RS** | **GPIO9** | Comando/dati ST7306 del 4,2″ |
| 8 | VDD_3V3 | 3V3 | Alimentazione dell’adattatore |
| 9 | TE | Libero | Sincronismo display |
| 10 | D/C | Libero | Comando/dati sul connettore FPC del 2,9″ |
| 11 | CS | GPIO10 | Selezione display, attiva bassa |
| 12 | SCL | GPIO12 | Clock SPI display |
| 13 | SDA | GPIO11 | MOSI SPI display |
| 14 | RESET | GPIO8 | Reset display, attivo basso |

H1 pin 8 va al **3V3 regolato**. H1/1 e H1/6 condividono la massa
dell’adattatore. Basta collegarne uno al GND dell’ESP32-S3. Lo schema Osptek V1.0 collega
VDD LCD e TP-VDD a quella linea e mostra pull-up I²C da 4,7 kΩ verso 3V3.
Il datasheet del flat riporta 2,8 V tipici e 3,3 V massimi per VDD, mentre lo
schema dell’adattatore etichetta l’ingresso VDD_3V3. Il collegamento a 3V3 vale per
l’adattatore dello schema. Con una revisione differente verificare alimentazione
e livelli prima di accendere. Tenere i segnali a 3,3 V.

```text
ESP32-S3
  ├─ 3V3 e GND ───────── H1/8 e H1/1 o H1/6
  ├─ SPI + RS/RESET ──── H1/7,11,12,13,14 ── ST7306
  ├─ I²C + TP_RESET ──── H1/3,4,5 ────────── FT3269
  ├─ GPIO1 (RX) ◄─────── TX MG902
  ├─ GPIO2 (TX futuro) ──► RX MG902 (opzionale)
  └─ SPI3 ────────────── lettore microSD V0.0.12
```

## GPS MG902 / u-blox M9N

| Pin sul MG902 | Collegamento | Dettaglio |
|---|---|---|
| TX / TXD | **GPIO1 (RX ESP32-S3)** | UART a 230400 baud, segnale a 3,3 V |
| RX / RXD | **GPIO2 (TX ESP32-S3)** | Predisposizione opzionale, logica a 3,3 V |
| GND | **GND ESP32-S3** | Massa comune con display e microSD |
| VCC | Alimentazione prevista dal modulo | Verificare la tensione sulla scheda MG902 ricevuta |

Il firmware fino alla V0.0.12 usa solo GPIO1 per ricevere. GPIO2 resta
libero nel firmware e il filo è una predisposizione per un futuro TX UART.

Il MG902 deve essere già configurato per **UBX NAV-PVT a 25 Hz**. A cablaggio
ultimato, aprire **MENU → INFO GPS** e controllare il valore NAV-PVT.

## Lettore microSD SPI a 3,3 V · V0.0.12

Con le scritte leggibili e lo slot verso il basso, l’ordine dei pin del
lettore in foto è **3V3, CS, MOSI, CLK, MISO, GND**, da sinistra a destra.

| Pin sul lettore | Collegamento ESP32-S3 | Dettaglio |
|---|---|---|
| 3V3 | **3V3 regolato** | Alimentazione a 3,3 V |
| CS | **GPIO4** | Selezione scheda, attiva bassa |
| MOSI | **GPIO5** | Dati dall’ESP32-S3 |
| CLK | **GPIO6** | Clock SPI |
| MISO | **GPIO7** | Dati verso l’ESP32-S3 |
| GND | **GND** | Massa comune |

Per il montaggio a innesto, allineare solo i quattro contatti centrali
**CS, MOSI, CLK, MISO** a **GPIO4, GPIO5, GPIO6, GPIO7**.
Cablare separatamente 3V3 e GND. Lasciare liberi dal lettore i pin
adiacenti della DevKit. GPIO15 è l’ingresso di misura della batteria.

Usare una scheda **FAT32** e inserirla prima di accendere il lap timer.
La V0.0.12 tenta il montaggio all’avvio. Il lettore usa SPI3, mentre
il display rimane su SPI2. Collegare i fili a scheda spenta.

## Lettore microSD SPI a 3,3 V · V0.0.10 e V0.0.11

Seguire le sigle stampate sul lettore. Collegare i sei contatti come
indicato nella tabella.

| Pin sul lettore | Collegamento ESP32-S3 | Dettaglio |
|---|---|---|
| 3V3 | **3V3 regolato** | Alimentazione a 3,3 V |
| CS | **GPIO4** | Selezione scheda, attiva bassa |
| MOSI | **GPIO6** | Dati dall’ESP32-S3 |
| CLK | **GPIO5** | Clock SPI |
| MISO | **GPIO7** | Dati verso l’ESP32-S3 |
| GND | **GND** | Massa comune |

Per questi firmware, collegare i segnali con cavetti per portare MOSI a
GPIO6 e CLK a GPIO5. Inserire una scheda **FAT32** a dispositivo spento.

## Batteria 1S e ingresso ADC · V0.0.11

Schema per una batteria **Li-ion/LiPo 1S, massimo 4,2 V a piena carica**.
Con l’interruttore tra il modulo di ricarica e il boost, collegare
il partitore a **IN+ e IN− del boost**, dove arriva la tensione della
batteria 1S a monte della conversione.

```text
Uscita + caricatore ── interruttore ── IN+ boost
Uscita − caricatore ───────────────── IN− boost

IN+ boost ── R1 47 kΩ ──●── R2 47 kΩ ── IN− boost / GND ESP32-S3
                        ├── GPIO15 (ADC2_CH4)
                        └── C1 100 nF ── GND (facoltativo)
```

| Componente | Collegamento | Valore |
|---|---|---|
| R1 | Da IN+ del boost al nodo ADC | 47 kΩ, 1% |
| R2 | Dal nodo ADC a IN− del boost e GND ESP32-S3 | 47 kΩ, 1% |
| C1 | Dal nodo ADC a GND, vicino a GPIO15 | 100 nF ceramico, facoltativo |

Usare la massa comune tra IN− del boost e GND dell’ESP32-S3.
Sui morsetti B+ e B− del caricatore il partitore resterebbe alimentato
anche a interruttore spento. Usando IN+ a valle dell’interruttore,
il nodo ADC si spegne insieme alla DevKit.

Prima di collegare GPIO15, misurare il nodo **●** rispetto a GND ESP32-S3.
A interruttore acceso deve risultare circa metà della tensione in ingresso
al boost, quindi **2,10 V con 4,20 V in ingresso**. A interruttore spento
deve scendere a **0 V**.

In **MENU → INFO GPS** confrontare la tensione visualizzata con quella
misurata sulla batteria. L’icona in Racing mostra una stima del livello,
che può variare con il carico e durante la ricarica.

Fonte per H1 e flat. [Schema e datasheet Osptek YDP420HT005-V3](https://github.com/osptek/display-rlcd-4.2inch-300x400/tree/b79ce55f16f542d92d843eb70df323da3fec2d87/versions/YDP420HT005-V3)
