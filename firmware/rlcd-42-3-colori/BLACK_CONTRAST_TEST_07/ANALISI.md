# Test07 — confronto dei profili integrali

Palette A confermata; 00 rosa, rosso10 errato. Test02 disallinea, test03
non migliora, test04 ibrido tensioni STEP3B/HPM32 peggiora e sfarfalla.

Il test07 elimina il confondimento del contenuto grafico: stessa scena
statica del test01, nessuna variazione locale di palette. Unico gruppo
variabile: sequenza completa di inizializzazione LCD. I profili sono
verificati contro i sorgenti di STEP3B e STEP3N, non ricostruiti a memoria.

Differenze principali: C0/C1/C2/C4/C5, B2/B3/B4, gate timing62, B8,
OSCSET D8, LPM/HPM, sleep-out/attese e comandi finali. Non isolare
un singolo parametro da questo esito: il confronto riguarda l'intero profilo.

Registrare per ciascuno nero, rosso, bianco, nitidezza e sfarfallio dopo
almeno 30-60 secondi. Poi scegliere se ulteriori prove hanno una base utile.
Non trasferire il profilo STEP3B alla Racing senza validazione.

## Differenze documentate dei profili

Valori esadecimali; `x4` indica quattro parametri identici. Le righe non
sono impostazioni indipendenti da applicare alla Racing: il test seleziona
ogni sequenza completa, compreso l'ordine originale.

| Registro/gruppo | STEP3B completo | Osptek stabile |
|---|---|---|
| C0 | 08 00 | 12 0A |
| C1 | 2C x4 | 73 3E 3C 3C |
| C2 | 26 x4 | 00 21 23 23 |
| C4 | 42 x4 | 32 5C 5A 5A |
| C5 | 32 x4 | 32 35 37 37 |
| D8 OSCSET | Non scritto | A6 E9 |
| B2 FRCTRL | 15 | 12 |
| B3 | E5 F6 05 46 77 77 77 77 76 45 | E5 F6 17 77 77 77 77 77 77 71 |
| B4 | 05 46 77 77 77 77 77 76 45 | 05 46 77 77 77 77 76 45 |
| 62 gate timing | Non scritto | 32 03 1F |
| B8 panel | 09 | 29 |
| 35 TEON | Non scritto | 00 |
| 72 | 13 | Non scritto |
| Power mode | 39, LPM8 | 38, HPM32 |
| 20 inversion off | Non scritto | Scritto |
| BB | Non scritto | 4F |
| Attesa dopo 11 sleep-out | 400 ms | 120 ms |
| Attesa dopo 29 display-on | 200 ms | Nessuna attesa aggiunta |

MADCTL=80, DTFORM=01, gamma B9=20, D0=FF e palette A restano uguali.
C9=00 resta uguale ma viene scritto prima dello sleep-out nella STEP3B e
dopo lo sleep-out nel profilo Osptek. Le altre differenze di ordine sono
conservate esattamente dalle funzioni sorgenti, verificate dal test nativo.
