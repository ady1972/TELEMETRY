# STEP3L — prova HPM 16 Hz

Estrarre tutto e compilare goats_42_diag3_rc33_step3l_hpm16.yaml con ESPHome USB.
Immagine statica con testo/campioni nero/rosso/bianco; GPS/core/Manager
continuano in background. Osservare a occhio almeno un minuto senza tasti:
sfarfallio, intensita nero/rosso, nitidezza. Nessun dato dinamico visualizzato.
Non e ancora il firmware Racing.

Confronto: goats_42_diag3_rc33_step3l_lpm2.yaml mostra esattamente la stessa
immagine con LPM 2 Hz. L'unica differenza di pilotaggio e HPM/OSCSET:
HPM 16 Hz = OSCSET D8 A6 E9, HFRA=0 in FRCTRL B2 03, HPM 38h.
Riferimento LPM 2 Hz = stesso FRCTRL 03 (LFRA=3), LPM 39h, nessun OSCSET.
ST7306 sezioni 8.2.3/8.2.23. Non e il precedente profilo HPM 51 Hz.

VCOM, tensioni C0-C5, B3/B4, contrasto, SPI 4 MHz, font, packing 2bpp
e finestra RAM conservati da STEP3I. Immagine inviata una volta, nessun
refresh periodico. TE non abilitato ne letto: il filo GPIO14 puo restare
collegato, non serve per questa prova statica. Nessuna SD/Wi-Fi/OTA.

Factory USB incluso compilato HPM16, offset 0x0; app separata non abilita OTA.
YAML LPM2 validato, da compilare se necessario, senza binario separato.
Prova sperimentale: profilo ricavato dal datasheet del controller, non
certificato dal produttore per il pannello. Nessun collaudo hardware eseguito.
Versioni precedenti intatte. Se la resa peggiora tornare a STEP3J/LPM2.
