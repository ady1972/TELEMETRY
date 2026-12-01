# Verifiche

Test RAMWR adeguato a MADCTL=0x80, con confronto indipendente contro la
scansione completa MY=1 e regressione che rifiuta il vecchio codice.
La prova software non certifica l eliminazione dello sfarfallio.

- ASAN/UBSAN: planner su 2000 frame casuali, bordi, popup e invalidazione.
- Sender reale: 1000 modifiche distribuite sulla RAM con MY=1; corrispondenza
  al frame completo, frame invariato senza invii, popup e ripristino.
- Codice TEST03 rifiutato dal test contro MY=1 (regressione riprodotta).
- Init Osptek, grafica/bold, GNSS, racing e storage invariati.

Compilazione ESPHome 2026.7.3 superata. Sorgenti C++ compilati confrontati
byte per byte con quelli consegnati. ZIP con CRC/SHA256 e YAML estratto verificati.
