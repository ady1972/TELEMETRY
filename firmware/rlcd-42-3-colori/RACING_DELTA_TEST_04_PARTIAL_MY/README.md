# RACING DELTA TEST 04 PARTIAL MY

Corregge il disallineamento della TEST03 con profilo Osptek MADCTL=0x80.
MY=1 scrive dal limite YE verso YS: la riga r del framebuffer corrisponde
alla riga RAM 199-r. Per una finestra [y0,y1) si inviano YS=200-y1,
YE=199-y0, mantenendo i dati nello stesso ordine del fotogramma completo.
Riferimento: datasheet ST7306 v0.1, MADCTL/MY e RAMWR (pp.66,64).

Osptek HPM32, palette A, grassetto, cadenza 125ms, GNSS, cronometraggio,
traguardi, sessioni e CSV USB invariati. Nessun nuovo collegamento.
Le finestre restano limitate a 2400 byte per loop; nessun clear sul pannello.

Estrarre tutto e compilare goats_racing_delta_test_04_partial_my.yaml con ESPHome,
oppure usare bin/firmware.factory.bin via USB a offset0x0 senza erase completo.
[Pacchetto completo](download/RACING_DELTA_TEST_04_PARTIAL_MY_ESPHOME.zip).

Verificare subito: DELTA in alto a sinistra, S1/S2/S3 da sinistra a destra,
velocita a destra, LAP TIME e BEST LAP a sinistra. Poi controllare con fix
la zona centrale, sfarfallio, residui, rosso e pop-up. Il lampeggio post-giro
resta intenzionale. La TEST03 e da scartare per il difetto di indirizzamento.
L'assenza di sfarfallio resta da confermare sul pannello reale.

TEST01/02 conservate. HDOP reale non filtrato. Il problema traguardo TAURUS
non e corretto in questa variante. Recupero CSV USB documentato in STORAGE.md.
