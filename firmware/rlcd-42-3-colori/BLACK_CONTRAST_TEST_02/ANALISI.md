# Analisi del nero — test 01, 30 novembre 2026

Base: STEP3N, consegna `12ffa14`, riferita dall'utente completamente stabile.
Fonte Osptek: [st7306_color4.cc](https://gitee.com/osptek/display-rlcd-4.2inch-300x400/blob/main/examples/esp32s3-st7306-spi-demo/main/st7306/st7306_color4.cc).
Sequenza e hash del sorgente esaminato in `OSPTEK_PROFILE.json` (copia della
provenienza STEP3M/N). Il repository raccoglie più modelli: il profilo
funzionante sul dispositivo è un riscontro hardware, non una certificazione
di equivalenza di tutte le revisioni del modulo.

## Registri e pilotaggio

| Gruppo | Osptek | STEP3N e test 01 |
|---|---|---|
| Gate C0 | `12 0A` | Identico |
| VSHP C1 | `73 3E 3C 3C` | Identico |
| VSLP C2 | `00 21 23 23` | Identico |
| VSHN C4 | `32 5C 5A 5A` | Identico |
| VSLN C5 | `32 35 37 37` | Identico |
| Selezione tensioni C9 | `00`, primo gruppo | Identico |
| OSCSET D8 / FRCTRL B2 | `A6 E9` / `12`, HPM32 | Identico |
| Temporizzazione HPM B3 | `E5 F6 17 77 77 77 77 77 77 71` | Identico |
| Temporizzazione LPM B4 | `05 46 77 77 77 77 76 45` | Identico |
| Gate timing 62 | `32 03 1F` | Identico |
| Panel B8 / Gamma B9 | `29` / `20` | Identico |
| Inversione | `20`, INV OFF | Identico |
| Auto power D0 / BB | `FF` / `4F` | Identico |
| TE | `35 00`, abilitato | Identico; non atteso nell'invio |
| MADCTL 36 | `48` | `80`, adattamento orientamento |
| DTFORM 3A | `11` | `01`, compensazione XDE per MY=1 |

Non emerge una tensione o forma d'onda Osptek ancora da recuperare. Il test
01 non modifica alcun registro. Le differenze di ordine/orientamento possono
alterare il disegno, ma una loro permutazione da sola non dimostra una causa
di minore contrasto su un grande campo uniforme di bit tutti uguali.

Nella sequenza non è presente una regolazione VCOM dedicata. Il datasheet
ST7306 distingue tensioni sorgente e gamma; non si deve chiamare VCOM una
modifica arbitraria a C1/C2/C4/C5. Il codice Osptek contiene commenti di
tensione non sempre coerenti con i valori numerici: il confronto usa i byte.

## Nero, conversione e memoria

Osptek `writePoint` trasferisce direttamente i due bit del valore ricevuto,
senza una conversione di contrasto o un'etichetta che certifichi il colore
ottico di ogni codice. Il nostro `pixel_` usa nero=11, rosso=01 e bianco=10.
Canvas traduce COLOR_ON nel nero logico del progetto. Il confronto del
packing fisico coincide: blocchi 2x2, bit 7/5, 6/4, 3/1, 2/0. La rotazione
logica del progetto è un adattamento esplicito, non una riduzione dei bit.

Non si introduce dithering nel nero puro: ogni pixel del riquadro nero usa
11. Il diagnostico invia anche 00 senza reinterpretazione. Il suo aspetto
ottico va osservato, non dedotto dal fatto che Osptek usa `fill(0x00)`.
La PREVIEW software mostra 00 in blu **solo per distinguerlo**: non predice
il colore del pannello. Gli altri codici sono rappresentati secondo la palette
attuale, da confermare visivamente nel test.

Con B9=20 non si dichiara il supporto a quattro grigi nativi del pannello
R/B/W. Le quattro trame 25/50/75/100% sono miscele spaziali statiche di nero
e bianco, non livelli elettrici di grigio. Non cambia gamma per simularli.

## Progressione e validazione

| Versione | Gruppo modificato | Valore originale → nuovo | Esito |
|---|---|---|---|
| BLACK_CONTRAST_TEST_01 | Nessun registro; sola scena diagnostica statica | Registri STEP3N invariati | Software verificato; visivo pendente |

Non vengono preparate varianti elettriche speculative. Dopo la prova 01,
scegliere un singolo gruppo documentato in funzione del risultato, registrare
qui i byte prima/dopo e aggiungere test 02 nello stesso branch
`codex/rlcd-black-contrast-tests`. Non sostituire la Racing stabile.

Se 00 risulta più scuro di 11, verificare prima che resti stabile e che non
cambi il significato degli altri colori; solo allora valutare una variante
di palette. Se 00 e 11 non danno un miglioramento, il test non giustifica
un aumento di tensione: richiedere il profilo specifico del produttore.
La Racing con DELTA predefinito resta sospesa fino alla validazione visiva.

## Test 02
Riscontro 01: nero spento, 00 piu chiaro di 11, Osptek piu nero alle stesse condizioni.
Unico registro modificato: 3Ah, 01 -> 11 (DTFORM originale Osptek).
Non implica automaticamente aumento di contrasto. Esito hardware pendente.

## Esito hardware e nuovo riferimento STEP3B
Test 02 negativo: nero ancora sbiadito, caratteri nuovamente disallineati.
Scartare DTFORM 11, ripristinare 01. L'utente riferisce nero più vivo nella
STEP3B: riferimento disponibile nel repository, senza richiedere altro firmware.
Confronto con STEP3N:
- C0: STEP3B 08 00; stabile 12 0A.
- C1: STEP3B 2C x4; stabile 73 3E 3C 3C.
- C2: STEP3B 26 x4; stabile 00 21 23 23.
- C4: STEP3B 42 x4; stabile 32 5C 5A 5A.
- C5: STEP3B 32 x4; stabile 32 35 37 37.
- B8: STEP3B 09; stabile 29.
- STEP3B LPM 8 Hz, stabile Osptek HPM 32 Hz: frequenze e temporizzazioni diverse.
Le tensioni STEP3B non sono tutte più alte: non è giustificato aumentare
semplicemente C1. Il prossimo gruppo da isolare può essere Panel Setting B8
29 -> 09, mantenendo tensioni e HPM32 stabili, senza reintrodurre DTFORM11.
Questo resta un esperimento da preparare/validare, non una causa dimostrata.
