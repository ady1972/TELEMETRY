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
