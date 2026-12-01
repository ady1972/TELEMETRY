# Test05 — 1 dicembre 2026

Riferimento test01 stabile; nessuna modifica a registri o tensioni. Unico
gruppo: codifica bianco/rosso nella sola colonna B della scena diagnostica.
Nero3 identico su entrambe le colonne. Fonte guida Sitronix/Osptek BWR 300x400:
https://gitee.com/osptek/display-rlcd-4.2inch-300x400/tree/main/versions/YDP420H005-V3/datasheets

La guida si riferisce ad altra cartella modello e condizioni di accesso RAM
36=00,3A=11. Questo test conserva 36=80,3A=01 della stabile: confronto locale
dei codici, non adozione incondizionata dell'intero profilo della guida.

Riscontri precedenti: 00 piu chiaro di11; DTFORM11 disallinea, B8 09 non
migliora, tensioni STEP3B combinate conHPM32 peggiorano e sfarfallano.
Il test05 verifica una possibile differenza di bianco e rosso, senza
presumere un aumento della profondita fisica del nero. Esito visivo pendente.

## Riscontro hardware
Utente: nero percepito leggermente migliore con B, ma rosso non rosso.
Non trasferire la palette B completa alla Racing. Test06 isola il solo bianco.
