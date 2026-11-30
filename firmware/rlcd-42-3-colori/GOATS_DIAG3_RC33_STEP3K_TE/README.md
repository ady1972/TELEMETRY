# STEP3K — Racing LPM 2 Hz con TE

TE display -> GPIO14 ESP32-S3, massa comune gia presente. Collegare a dispositivo
spento; TE non va alimentato. Estrarre tutto e compilare goats_42_diag3_rc33_step3k_te.yaml
con ESPHome USB. Factory incluso offset 0x0; app separata non abilita OTA.

Base STEP3J: Racing 2 Hz, delta rossi e clock corrente, GNSS DIAG3 25 Hz,
telemetria/Manager, nessuna SD. Pin/contrasto/tensioni/layout/font conservati.
TEON 35h parametro 00h: solo blank verticale (ST7306 sezioni 7.5 e 8.1.19).
GPIO14 ingresso con pulldown, interrupt fronte salita; ISR registra solo
numero e micros. Il primo blocco SPI attende un nuovo fronte recente <=2 ms;
i successivi blocchi proseguono senza attese TE, con polling GPS invariato.
Nessuna attesa bloccante. Senza fronte utile per 1500 ms il frame parte
comunque: recupero conservativo, aggiornamento piu lento se TE manca.

BOOT breve apre Info GPS: in fondo TE = fronti ricevuti, SYNC = avvii
sincronizzati, FALL = avvii per timeout. Se FALL aumenta, il test non sta
sincronizzando regolarmente. Nessun cambiamento automatico di potenza/frequenza.

Limite: frame completo circa 60 ms teorici a 4 MHz, non garantito interamente
nel blank. TE allinea soltanto l'inizio e non garantisce eliminazione dello
sfarfallio o del tearing. LPM documenta TE a 1 Hz; comportamento a 2 Hz e
impulsi reali del modulo richiedono verifica hardware. Confrontare con STEP3J
prima/dopo fix e in movimento; controllare i contatori senza log seriale.
