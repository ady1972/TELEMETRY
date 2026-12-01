# BLACK_CONTRAST_TEST_05 — confronto palette affiancate

Estrarre tutto e compilare goats_black_contrast_test_05.yaml con ESPHome USB.
Un'immagine statica, nessun invio periodico. Registri HPM32 Osptek, tensioni,
DTFORM01 e tutti gli altri parametri identici al test01 stabile. Non eredita
le modifiche elettriche dei test02/03/04 negativi. GPS/racing/menu/SD invariati.

SINISTRA A ATTUALE: nero11, bianco10, rosso01.
DESTRA B GUIDA BWR: nero11, bianco00, rosso10.
Confrontare bianco, saturazione rosso, nero reale e contrasto apparente.
Il codice nero11 e identico nelle due colonne: non e un aumento di tensione.
Controllare anche allineamento e sfarfallio. Tutti i testi, sfondi e campioni
della colonna B subiscono la stessa conversione locale; palette globale invariata.

Fonte: guida Sitronix HSD 4.2” 300x400 BWR, luglio 2022, pagine 3-8,
nel repository Osptek versions/YDP420H005-V3/datasheets. Esempio: PIXEL_W_BIT
00, PIXEL_B_BIT03, PIXEL_R_BIT02; ordine e condizioni di memoria documentati.
Il pannello dell'utente e H003-V3, non H005-V3: applicabilita da verificare,
nessuna correzione dichiarata prima del confronto visivo. Non si cambia
orientamento o DTFORM per replicare il resto dell'esempio.

PREVIEW convenzionale: non prevede i colori ottici. Sul lato B 00 e mostrato
bianco e 10 rosso, sul lato A secondo la palette attuale; i codici inviati
sono verificati separatamente sul framebuffer reale.

Factory USB incluso offset 0x0; app separata non abilita OTA.
Stabile e Racing DELTA inalterate. Tutti i test nello stesso branch.
