# Collegamenti — non touch TEST01 + joystick digitale

ESP32-S3 DevKitC-1 WROOM N16R8, flash16MB/PSRAM8MB. Numeri GPIO, non numeri
progressivi dei contatti del connettore. Usare le scritte serigrafate della
scheda e dell'adattatore display; non sono indicati numeri pin del flat FPC.

## Display YDP420H003-V3 / ST7306

| Segnale modulo/adattatore | ESP32-S3 |
|---|---|
| VCC/VDD alimentazione adattatore 3,3V | 3V3 |
| GND | GND comune |
| SCK / CLK / SCL SPI | GPIO12 |
| SDA / DIN / MOSI | GPIO11 |
| CS | GPIO10 |
| DC / A0 | GPIO9 |
| RST / RES | GPIO8 |
| TE | Non usato dal firmware. Filo esistente su GPIO14 possibile, non gestito |

Non collegare VCC display a5V. Il nome SCL sul display indica il clock SPI,
non il bus I2C del touch. Questa variante non usa touch, SDA/SCL I2C o GPIO42.

## GPS MG902/M9N su modulo con ingresso 5V

| Segnale modulo GPS | Collegamento |
|---|---|
| VCC | 5V di alimentazione comune, come nel montaggio attuale |
| GND | GND comune |
| TX (uscita GPS) | GPIO1 (RX ESP32) |
| RX (ingresso GPS) | GPIO2 (TX ESP32) |

UART logica3,3V. I5V riguardano il modulo GPS predisposto, non il chip M9N
nudo. RX/TX incrociati. Bootstrap38400, commutazione230400 in RAM, NAV-PVT25Hz.

## Joystick digitale a5vie, contatti normalmente aperti

| Contatto joystick | GPIO | Azione |
|---|---|---|
| SU / UP | 4 | Su nel menu/elenco |
| GIU / DOWN | 5 | Giu nel menu/elenco |
| SINISTRA / LEFT | 6 | DELTA in racing; indietro nei menu |
| DESTRA / RIGHT | 15 | LAP TIME in racing; conferma nei menu |
| CENTRO / PRESS / OK | 7 | Menu a meno di3km/h; conferma |
| COM / comune contatti | GND | Chiusura del contatto verso massa |

INPUT_PULLUP interni, attivo LOW. Per joystick a soli contatti non serve VCC.
Se il modulo ha anche VCC per pull-up/LED, usare solo3V3 e verificare che
premendo ciascuna direzione la relativa uscita vada aGND. La disposizione
fisica dei terminali cambia fra modelli: verificarla con tester in continuita,
a circuito spento. Non e un joystick analogico VRx/VRy e non va alimentato a5V.
GPIO15 deve essere libero da altri collegamenti. SD non prevista in questa variante.

## Modulo alimentazione MH-CD42 e batteria

- BAT: positivo batteria Li-ion/LiPo1S; GND batteria: negativo comune.
- OUT: uscita5V verso pin5V/VIN della DevKit e VCC5V del modulo GPS.
- VIN: ingresso di ricarica5V, secondo le indicazioni del modulo.
- Display da3V3 DevKit; joystick COM aGND. Tutte le masse comuni.
- Usare una sola sorgente5V alla volta: per flash via USB scollegare OUT dal
  bus5V del progetto, salvo circuito di isolamento/power-path verificato.
  Non mettere direttamente in parallelo uscita modulo e5V USB.
- Batteria e pinBAT non vanno collegati direttamente al pin3V3.

## Primo collaudo

1. A dispositivo spento verificare pinout joystick e assenza di corti fra5V/3V3/GND.
2. Flashare lo YAML della variante JOYSTICK, senza cancellazione completa flash.
3. Avvio DELTA anche con joystick scollegato; contatti non premuti non devono aprire menu.
4. Provare DESTRA/LAP TIME e SINISTRA/DELTA; CENTRO apre menu da fermo.
5. SU/GIU selezionano; CENTRO/DESTRA confermano. SINISTRA torna indietro.
6. In Info GPS verificare RX/fix/satelliti/HDOP/NAV-PVT e velocita.
7. Circuiti Manager e solo consultazione: * indica quello attivo. AUTO continua.
8. Confermare che GPS/sessioni proseguano nei menu; collaudo prolungato ancora necessario.
