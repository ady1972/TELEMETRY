# STEP3N — Racing con profilo Osptek della STEP3M

Estrarre tutto e compilare goats_42_diag3_rc33_step3n_racing.yaml con ESPHome USB.
Parte direttamente in Racing FULL: layout RC3.3, delta negativi rossi,
cronometro corrente indipendente dal lampeggio del delta post-giro.

Inizializzazione LCD identica alla STEP3M, riferita stabile dall'utente su
immagine statica: Osptek HPM32, stesse tensioni, gate timing, B8 29 e adattamenti
MADCTL/DTFORM documentati in OSPTEK_PROFILE.json. Nessun aumento di contrasto.
Scansione interna nominale 32 Hz; composizione/invio Racing ogni 125 ms
(8 Hz richiesti, cadenza effettiva dipendente dal carico), SPI 4 MHz e frame
completo in blocchi fino a 2400 byte, polling GNSS prima di ciascun blocco.
Il buffer composto resta immutabile durante l'invio; immagini identiche saltate.

Gestione GNSS DIAG3 e core/Manager STEP3H conservati: 25 Hz, UART RX1/TX2,
38400 iniziali -> 230400 in RAM, buffer RX16kB. AUTO circuito, sessioni/CSV
in flash e Manager USB attivi. Nessuna SD/Wi-Fi/OTA/ADC o nuovo collegamento.
TEON resta impostato come nella STEP3M; non attende TE per avviare gli invii.
Il filo su GPIO14 puo restare collegato. Non e la variante TE STEP3K.
BOOT breve Racing/Info GPS; BOOT 1,2-3 s cambia LAP TIME/DELTA, >=3 s REC/STOP.
NEW BEST LAP conserva l'avviso a schermo intero per tre secondi.

Factory USB incluso offset 0x0 se richiesto; app separata non abilita OTA.
La STEP3M resta il riferimento statico. Verificare su hardware dopo il fix
e in movimento: sfarfallio, fluidita velocita/tempo/delta, secondo giro, AUTO,
REC/STOP e scaricamento Manager. Test software e build distinti dal collaudo
hardware; nessuna dichiarazione anticipata di stabilita della Racing.
