# RC3.3 STEP3J — Racing 2 Hz

Estrarre tutto e compilare goats_42_diag3_rc33_step3j_2hz.yaml in ESPHome USB.
Parte in Racing FULL con gestione GNSS DIAG3, AUTO circuito, telemetria flash
e Manager USB. Delta negativi rossi e cronometro corrente STEP3H conservati.

LCD LPM nominale 2 Hz: FRCTRL=0x13 (LFRA=3). Racing ridisegnata ogni 500 ms
anziche 125 ms, con invio SPI a blocchi e polling GNSS tra i blocchi invariati.
La scansione interna del display e la cadenza delle immagini sono entrambe
a 2 Hz; non sono sincronizzate via TE. Acquisizione/registrazione GPS resta
a 25 Hz e i tempi dei giri/settori rimangono GNSS: soltanto il display e piu lento.
Contrasto, tensioni, font/layout, pin, SPI 4 MHz e cablaggio invariati. Nessuna SD.
BOOT breve alterna Racing/Info GPS, BOOT lungo conserva REC/STOP.

Riscontro utente STEP3I: immagine statica senza sfarfallio a 2 Hz, con sfarfallio
a 4 e 8 Hz. Questo non certifica ancora la Racing: verificare dopo il fix,
con velocita variabile e dal secondo giro. NEW BEST LAP e avvisi post-giro
conservati. Serve conferma della leggibilita e dello sfarfallio con dati dinamici.

Factory USB incluso compilato da questo YAML, offset 0x0 se richiesto;
firmware.ota.bin e solo app, non abilita OTA. Versioni precedenti intatte.
