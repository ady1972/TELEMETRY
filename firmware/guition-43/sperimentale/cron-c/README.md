# Guition 4.3 RC3.4.1 PitWall USB UI1 CRON-C

Build sperimentale per collaudo in pista derivata dalla UI1 ufficiale
(commit `9603d03`). Splash e schermata Info riportano **CRON-C**.

Il cronometro interpola linearmente l'istante GNSS dell'attraversamento
tra due campioni validi distanti al massimo 80 ms (metodo C). Il contatto
esatto con la linea è confermato da un passaggio sul lato opposto. Se
l'interpolazione di un attraversamento rilevato non è valida, usa il
timestamp GNSS del campione (metodo B) per l'intero giro e i relativi
settori. Un giro senza una base temporale continua viene scartato.
I settori derivano dalla differenza fra i tempi cumulativi arrotondati,
così la loro somma coincide con il tempo del giro quando sono tutti presenti.

Il delta live mantiene il confronto spaziale con la traccia del Best Lap e
il filtro della UI1. Nei confronti di fine giro, settori e passo gara viene
usata una base omogenea. Layout UI1, logica dei colori, swipe, PitWall,
USB, configurazione GNSS a 25 Hz e formato delle sessioni restano quelli
della base. Il firmware ufficiale UI1 resta disponibile nella sua posizione.

## Download

[BIN applicativo](download/GOATS-GUITION_43-RC3.4.1-UI1-CRON-C.bin) · [ESPHome ZIP](download/GOATS-GUITION_43-RC3.4.1-UI1-CRON-C-ESPHOME.zip) · [SHA-256](download/SHA256SUMS.txt)

## Installazione

Per compilare con ESPHome, estrarre l'intero ZIP e aprire
`goats_guition_43_rc3_4_1_pitwall.yaml`. Il BIN applicativo è destinato
a un Guition già configurato con il firmware e la tabella partizioni
compatibili. La build è distribuita per installazione manuale.

## Verifiche

- Compilazione ESPHome 2026.7.3 con ESP-IDF 5.5.5 riuscita. Immagine
  applicativa ESP32-S3 e tabella delle partizioni verificate.

- Replay TA28 al banco (8.512 campioni, 6 giri): 53.673, 52.695, 49.414,
  59.693, 61.223 e 46.241 s. Tutti i settori sommano al rispettivo giro.
- Test sintetici sul motore: interpolazione C, ripiego integrale su B
  se il passaggio a un settore supera 80 ms, giro scartato al reset del
  tempo GNSS.
- Il compilatore segnala un possibile problema di durata di un puntatore nel
  codice Bluetooth PitWall ereditato dalla UI1.
- Collaudo fisico da effettuare, incluso confronto con un riferimento in pista.

Per ripetere il test host da questa cartella:

```sh
g++ -std=c++17 -Wall -Wextra -Werror -Igoats_guition_43_rc3_4_1_pitwall tests/test_cron_c.cpp -o /tmp/test-guition-cron-c
/tmp/test-guition-cron-c
/tmp/test-guition-cron-c /percorso/TA28.ubx
```
