# RACING DELTA TEST 02 OSPTEK BOLD

Variante separata della RACING DELTA TEST 01: profilo completo Osptek HPM32
con palette A (nero11, bianco10, rosso01), identico alla variante OSPTEK del
BLACK CONTRAST TEST 07. Nessuna modifica a tensioni, registri o refresh.

Tutti i caratteri bitmap utilizzati dal renderer, incluse cifre velocita,
tempi, delta e BEST verticale, sono rinforzati di un pixel orizzontale
prima della compilazione. Il renderer racing ESPHome applica lo stesso rinforzo
nel framebuffer, comprese le etichette verticali. Baseline, spaziatura e
ancoraggi restano invariati; i tratti si estendono di un pixel verso destra.
La selezione automatica del font tiene conto del pixel aggiuntivo. I font di origine sono gia Roboto Condensed Bold.
Il rinforzo aumenta la superficie dei tratti, non la tensione del pannello.

Estrarre tutto lo ZIP e compilare `goats_racing_delta_test_02_osptek_bold.yaml`
con ESPHome. Servono YAML e cartella omonima affiancati.
GNSS, logiche racing, sessioni e CSV USB sono identici alla TEST01.
Per il recupero dei CSV vedere STORAGE.md e tools/scarica_csv.py.

La TEST01 su main rimane disponibile. Variante da validare sul dispositivo:
controllare leggibilita dei caratteri piccoli, separatori, rosso e stabilita.

[Scarica il pacchetto completo](download/RACING_DELTA_TEST_02_OSPTEK_BOLD_ESPHOME.zip).
Binario USB `bin/firmware.factory.bin`, offset 0x0; conservare i dati flash.
