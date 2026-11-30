# STEP3I — confronto LPM statico

Prova diagnostica derivata da STEP3D, non firmware Racing.
Estrarre tutto e compilare uno dei quattro YAML ESPHome: 8hz, 4hz, 2hz, 1hz.
Partire da 8 Hz, poi 4, 2 e 1. Per ogni versione attendere il fix e osservare
a occhio per almeno 30 secondi, senza premere BOOT o i tasti. L'immagine
rimane uguale: nessun aggiornamento LCD dopo il primo frame, GPS/core/Manager
continuano in background. Non indica sul display lo stato corrente del fix.

Unico parametro di pilotaggio variabile: FRCTRL B2h, LFRA 5/4/3/2, rispettivamente
8/4/2/1 Hz nominali (ST7306 sezione 8.2.3 p.77). HFRA resta 1, LPM resta
attivo, contrasto/tensioni/oscillatore/GPS/pin/font invariati. TE scollegato.
Non sono frequenze massime ottiche garantite per questo pannello.

Annotare per ogni frequenza sfarfallio assente/lieve/forte e leggibilita.
Nessuna prova hardware effettuata dall'agente, nessuna soluzione dichiarata.
La STEP3B di riferimento rimane intatta. Il factory incluso e compilato
solo dalla variante 8 Hz; le altre varianti si compilano dai rispettivi YAML.
