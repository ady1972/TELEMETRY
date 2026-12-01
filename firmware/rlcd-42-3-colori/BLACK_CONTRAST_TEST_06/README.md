# BLACK_CONTRAST_TEST_06 — confronto del solo bianco

Estrarre tutto e compilare goats_black_contrast_test_06.yaml con ESPHome USB.
Schermata statica affiancata, nessun invio periodico.
A sinistra: attuale nero11 / bianco10 / rosso01.
B destra: mista nero11 / bianco00 / rosso01.

Unico cambiamento di palette: il bianco della colonna B, anche nei testi
bianchi su fondo nero. Nero e rosso sono identici fra i lati. Non incorpora
il rosso10 del test05, risultato non rosso sul pannello. L'utente riferisce
un lieve miglioramento del nero percepito con B, ma codice nero sempre11.

Controllare fondo neutro o rosato, rosso, contrasto del nero, allineamento e
sfarfallio. Nessun aumento della tensione o promessa di miglioramento fisico
del nero. Tutti i registri/driver/HPM32/DTFORM01 e GPS restano test01 stabile.
Solo la conversione locale della colonna B differisce, non la palette globale.
Racing DELTA stabile e tutti i test precedenti inalterati nello stesso branch.

PREVIEW convenzionale, non predice la resa ottica: su B 00 e rappresentato
bianco, 01 rosso; i codici effettivi sono verificati nel framebuffer reale.
Factory USB incluso offset 0x0, app separata non abilita OTA.
