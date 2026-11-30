# STEP3M — profilo Osptek HPM32

Estrarre tutto e compilare goats_42_diag3_rc33_step3m_osptek.yaml con ESPHome USB.
Prova statica con testo e campioni nero/rosso/bianco: osservare per un minuto
sfarfallio, contrasto, colori e nitidezza. GPS/core/Manager rimangono attivi
in background. Non e ancora Racing. Versioni precedenti intatte.

Applica la sequenza di pilotaggio del demo Osptek esp32s3-st7306-spi-demo,
Initial_ST7306 in st7306_color4.cc: C0/C1/C2/C4/C5, OSCSET A6 E9, FRCTRL 12
(HPM32), B3/B4, gate timing 62 32 03 1F, B8 29, TEON 35 00, inversion off
20 e BB 4F, stesso ordine e attesa sleep-out 120 ms. Provenienza e sequenze
complete in OSPTEK_PROFILE.json. I valori numerici hanno priorita rispetto
ai commenti del demo che contengono indicazioni di tensione non coerenti.

Due adattamenti documentati: MADCTL 48 -> 80 e DTFORM 11 -> 01 per mantenere
orientamento e compensazione XDE della grafica gia verificata. Non e una
copia byte-identica dell'intero demo. Nessun cambio SPI 4 MHz, GPIO o GPS.
Nessuna SD/Wi-Fi/OTA. Una sola immagine, nessuna riscrittura periodica.

TE viene abilitato come nel demo ma non usato per attendere il primo invio
statico; il filo su GPIO14 puo restare collegato. Non misura TE/SYNC/FALL.

Factory USB incluso, offset 0x0; app separata non abilita OTA.
Test software e compilazione non certificano la compatibilita elettrica
della revisione del pannello: serve il riscontro hardware. Se la resa peggiora
tornare alla STEP3J/LPM2. Non si dichiara risolto lo sfarfallio.
