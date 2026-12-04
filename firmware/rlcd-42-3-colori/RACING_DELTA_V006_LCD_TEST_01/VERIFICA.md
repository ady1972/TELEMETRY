# Verifiche software

- Metodo controller_init_ reale eseguito con comandi/attese registrati:
  sequenza identica alla GOATS_OSPTEK_V006 di riferimento, senza registri ibridi.
- pixel_ reale compilato con ASAN/UBSAN: solidi bianco/nero/rosso, bordi e
  20000 punti asimmetrici confrontati byte per byte con il packer touch V006.
- Confronto indipendente della RAM: sender touch per riga contro stream completo
  MY=1 non touch; omissione di x^1 rifiutata dal test.
- Font/bold, griglia 4px, GNSS, motore racing, sessioni e CSV invariati.
- racing_draw_ e racing_flush_ completi identici alla TEST01 BOLD 4PX.
- Test ripetibile: python RACING_DELTA_V006_LCD_TEST_01/tests/run.py (g++ richiesto).

La verifica software non misura contrasto, orientamento fisico del vetro o
sfarfallio: conferma sul display non touch necessaria prima della promozione.

Compilazione ESPHome 2026.7.3 superata, config hash 0x80f3fdf1.
Sorgenti compilati confrontati byte per byte; tabella partizioni identica alla
TEST01. Integrita ZIP/SHA256 e configurazione ESPHome estratta verificate.
