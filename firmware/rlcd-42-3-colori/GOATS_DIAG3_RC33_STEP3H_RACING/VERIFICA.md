# Verifiche STEP3H — 30 novembre 2026

## Compilazione

ESPHome 2026.7.3, Arduino 3.3.10, ESP-IDF 5.5.5. Compilato lo YAML Racing
FULL; app **618071 byte**, RAM statica **151895 byte**, hash configurazione
`0x5f2f14e2`. Generati factory USB e app. Variante Info GPS validata, senza
un secondo binario incluso. Avvio Racing, test sfarfallio disabilitato.

Il preprocessing e l'ELF confermano un solo core privato, una UART, un
controller display; Canvas non registrato come componente autonomo.
USB Serial/JTAG e partizione flash collegati; nessuna inizializzazione
SD, TinyUSB o MSC. LPM, cadenza, requester e ordine di polling conservati.

## Test nativi con AddressSanitizer e UndefinedBehaviorSanitizer

`tests/diag3_rc33_step3h_racing/run.py`: glyph reali generati da ESPHome,
renderer di produzione e corpo dell'adattatore colore estratto dal sorgente.
Confronto di ogni pixel nel flusso SPI 2bpp: rosso codificato 01, nero 11,
bianco 10, sia per LAP TIME sia per DELTA. Verificati delta negativi live,
principali, settori e popup; positivi/zero/NaN mantengono il fondo bianco.
Anteprime PNG native in `preview/`, senza simulare il comportamento ottico.

La regressione compila anche il renderer originale STEP3G: dopo un evento
giro mostra il tempo precedente oppure lo nasconde nella fase spenta.
Il nuovo renderer viene verificato per 40 fotogrammi a 125 ms in entrambe
le modalità: tempo corrente crescente e sempre presente durante l'avviso,
indipendente dal valore del vecchio contatore e dal lampeggio del delta.
Conservati i controlli NEW BEST LAP, BOOT, annullamento frame, packing,
finestra completa, invio immutabile in 13 blocchi da massimo 2400 byte e
rilascio del ciclo rapido. Test A/B disponibile ma disabilitato nei due YAML.

`backend.py`: parser/core/store/runtime reali nei cinque profili, gate UART,
flash/USB e traccia a 25 Hz. Catalogo/CRC, AUTO a tre fix, registrazione,
riavvio, cancellazione, archivio pieno e interruzione scritture. Client reale
Windows Manager con upload circuiti, burst4, download/CRC e parsing CSV.

`differential.py`: confronto STEP3F originale, STEP3H cache off e cache on.
Stati del core, giri, settori, delta, clock e CSV identici byte per byte nei
tre replay (AUTO da fermo, più giri, modifica/riordino/svuotamento catalogo,
fix assente e campioni duplicati). Nessuna modifica numerica del motore.
Digest dei tre risultati: `f088adca779a2ea4`, `4f50ad227c69f3f6`,
`54a0cec0eefcd543`.

I file di produzione restanti sono identici alla STEP3G, salvo i riferimenti
al nome STEP3H. Font identico. Cambi funzionali limitati al renderer e alla
palette Canvas. Le versioni precedenti e i relativi pacchetti restano intatti.

## Limiti

Test software e build passati, nessun flash o collaudo hardware eseguito
dall'agente. Da confermare rosso sul pannello, continuità dal secondo giro
e prova funzionale completa con GNSS e Manager. Sfarfallio non risolto e
lasciato in sospeso; non si attribuisce la causa al cavo TE o ad altro hardware.
