# Test display e touch Osptek su ESP32-S3 N16R8

Scaricare il [factory del test](GOATS_OSPTEK_N16R8_DISPLAY_TEST.factory.bin)
e scriverlo a `0x0` dalla porta USB nativa. Per ricompilare, usare lo
[ZIP ESPHome](GOATS_OSPTEK_N16R8_DISPLAY_TEST_ESPHOME.zip) con il file
`goats_osptek_42_touch_n16r8_display_test.yaml`.
[Checksum SHA-256](SHA256SUMS.txt).

## Cablaggio minimo

A dispositivo spento, collegare all’adattatore il flat, 3V3 regolati e GND
comune, poi i segnali qui sotto. GPS, microSD e partitore batteria possono
essere scollegati per la prova.

| H1 | Segnale dell’adattatore Osptek | GPIO |
|---|---|---|
| 14 | RESET display | GPIO4 |
| 13 | SDI | GPIO5 |
| 12 | SCK | GPIO6 |
| 11 | CS | GPIO7 |
| 7 | RS | GPIO15 |
| 5 | TP_RST | GPIO16 |
| 4 | TP_SDA | GPIO17 |
| 3 | TP_SCL | GPIO18 |
| 8 | VDD_3V3 | 3V3 |
| 1 o 6 | GND | GND |

Sul 4,2″ il segnale comando/dati va su **RS (H1/7)**. Lasciare libero il
contatto **D/C (H1/10)**. GPIO15 è l’uscita RS. Scollegare da GPIO15
qualsiasi filo del vecchio partitore batteria.

## Sequenza e log

Al riavvio il display passa per bianco, nero e rosso, tre secondi
ciascuno. Poi compare la schermata di test e ogni tocco lascia un punto
rosso con le coordinate. La SPI del display lavora a 1 MHz per la prova.

Aprire la COM della porta **USB nativa** a 115200 baud. Riavviare con il
terminale aperto. Cercare `LCD_TEST` e `FT3269`.

- `Quadro richiesto` indica che il firmware ha preparato quel quadro.
  `invio SPI max` misura l’invio lato ESP32. Il collegamento LCD è a sola
  scrittura e il pannello non invia una conferma di ricezione.
- `FT3269: chip ID` e `touch_i2c=OK` indicano che il touch risponde su
  I²C. Se i colori non appaiono ma il touch risponde, concentrare la
  verifica sui collegamenti RESET, SDI, SCK, CS e RS del display.
- `touch_i2c=ASSENTE` indica di controllare 3V3, GND, il flat e
  TP_RST/TP_SDA/TP_SCL.

Per tornare al laptimer, riflashare il
[factory V1.0.0 N16R8](../GOATS_OSPTEK_V100_N16R8/download/GOATS_OSPTEK_V100_N16R8.factory.bin).
