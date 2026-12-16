# Collegamenti per il collaudo Osptek 4,2″

Pinout per **ESP32-S3 DevKitC-1** e connettore **H1 a 14 pin** dell’adattatore Osptek
V1.0 «2.9 & 4.2 TP» con pannello **YDP420HT005-V3 / ST7306** a tre colori,
**bianco, nero e rosso**. Il cablaggio del pannello è valido fino alla V0.0.12.
Osptek pubblica lo stesso schema H1 per le due varianti touch da 4,2″.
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
e livelli prima di accendere. Tenere i segnali a 3,3 V e il 5 V USB sul lato ESP32.

```text
PC ── USB dati nativa ── ESP32-S3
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
il display rimane su SPI2. Collegare i fili a scheda spenta. Per la V0.0.9 con il cablaggio
precedente, usare CS GPIO4, CLK GPIO38, MOSI GPIO21 e MISO GPIO39.
Per le V0.0.10 e V0.0.11 usare CS GPIO4, CLK GPIO5, MOSI GPIO6 e MISO GPIO7.

## Lettore microSD SDMMC a 1 bit · versioni precedenti

| Segnale sul lettore | Contatto microSD | Collegamento | Dettaglio |
|---|---:|---|---|
| CLK | 5 | **GPIO38 → CLK** | Clock dall’ESP32-S3, senza pull-up |
| CMD | 3 | **GPIO21 ↔ CMD** | Pull-up da 10 kΩ a 3V3 |
| DAT0 / D0 | 7 | **GPIO39 ↔ DAT0** | Pull-up da 10 kΩ a 3V3 |
| VDD | 4 | **3V3 regolato** | Lettore o socket compatibile con segnali a 3,3 V |
| VSS / GND | 6 | **GND ESP32-S3** | Massa comune |
| DAT1 / D1 | 8 | Pull-up da 10 kΩ a 3V3 | Nessun GPIO |
| DAT2 / D2 | 1 | Pull-up da 10 kΩ a 3V3 | Nessun GPIO |
| DAT3 / D3 | 2 | Pull-up da 10 kΩ a 3V3 | Nessun GPIO |

I numeri si riferiscono ai **contatti della scheda microSD**. Sul lettore
seguire le sigle dei segnali. Se il lettore ha già i pull-up, usare quelli
presenti. Scegliere un lettore che esponga **CLK, CMD e DAT0** per SDMMC.
Il bus SPI del display è separato. Inserire una microSD **FAT32** per la
registrazione delle sessioni con la V0.0.5.

## USB

Usare la porta USB nativa della DevKit per programmazione, Manager e Mass
Storage, incluso il lettore SPI nelle V0.0.9 e V0.0.10. D− (GPIO19) e D+ (GPIO20) sono già cablati sulla DevKit.
Per i log della V0.0.5 usare la porta USB-UART collegata a UART0, se
disponibile. La V0.0.4 usa i log su USB Serial/JTAG.

## Batteria 1S e ingresso ADC · V0.0.11

Schema per una batteria **Li-ion/LiPo 1S, massimo 4,2 V a piena carica**.
Il partitore misura la tensione della batteria sul lato non regolato.
Se disponibile, prelevare il positivo dopo l'interruttore generale e
prima del regolatore, in modo che il partitore si spenga con la DevKit.

```text
BAT+ 1S ── R1 47 kΩ ──●──────── GPIO15 (ADC2_CH4)
                       ├─ R2 47 kΩ ── BAT− / GND ESP32-S3
                       └─ 100 nF ───── BAT− / GND ESP32-S3
```

| Componente | Collegamento | Valore |
|---|---|---|
| R1 | Da BAT+ al nodo ADC | 47 kΩ, 1% |
| R2 | Dal nodo ADC a BAT− / GND | 47 kΩ, 1% |
| C1 | Dal nodo ADC a GND, vicino a GPIO15 | 100 nF ceramico |

Unire il negativo della batteria al GND della DevKit. Il nodo tra
R1 e R2 va a **GPIO15**. A 4,2 V sulla batteria il nodo misura circa
**2,10 V**. Misurare il nodo rispetto al GND con il multimetro prima
di collegarlo al GPIO. Il partitore è un ingresso di misura. La
batteria deve alimentare la DevKit attraverso il circuito di alimentazione
previsto. Tenere il nodo ADC privo di tensione quando l’ESP32 è spento.

In **MENU → INFO GPS** confrontare la tensione visualizzata con quella
misurata sulla batteria. L’icona in Racing mostra una stima del livello,
che può variare con il carico e durante la ricarica.

Fonte per H1 e flat. [Schema e datasheet Osptek YDP420HT005-V3](https://github.com/osptek/display-rlcd-4.2inch-300x400/tree/b79ce55f16f542d92d843eb70df323da3fec2d87/versions/YDP420HT005-V3)
