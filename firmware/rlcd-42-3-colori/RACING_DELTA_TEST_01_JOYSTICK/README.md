# RACING DELTA TEST 01 JOYSTICK

Questa variante riparte dalla TEST01 BOLD 4PX: init Osptek HPM32, DTFORM01,
packing originale senza x^1 e sender completo125ms conservati.
Non usa il profilo LCD touch V006. Il test precedente V006 resta separato.

Variante separata del firmware goats_racing_delta_test_01 non touch con joystick digitale 5 vie.
Non e compatibile con joystick analogico VRx/VRy. Collegamenti e PDF in
COLLEGAMENTI.md e SCHEMA_COLLEGAMENTI_JOYSTICK.pdf.

SU=GPIO4, GIU=GPIO5, SINISTRA=GPIO6, DESTRA=GPIO15, CENTRO=GPIO7, comune GND.
Ingressi INPUT_PULLUP attivi LOW: contatti normalmente aperti verso GND.
Nessun pin joystick deve ricevere 5V. Joystick assente: avvio normale DELTA.
Antirimbalzo35ms senza delay; ripetizione solo SU/GIU dopo450ms, poi150ms.
Contatto tenuto all'accensione ignorato fino a un nuovo azionamento.

In racing: SINISTRA=DELTA, DESTRA=LAP TIME; CENTRO apre il menu sotto3km/h.
Nel menu: SU/GIU selezionano; CENTRO o DESTRA confermano; SINISTRA torna alla gara.
Pagine: DELTA, LAP TIME, Info GPS, circuiti Manager (sola lettura), Info dispositivo.
Nelle pagine: SINISTRA/CENTRO/DESTRA tornano al menu; SU/GIU scorrono i circuiti.
Il riconoscimento AUTO e la registrazione continuano anche nei menu. Nessun
comando di cancellazione/reset sessione, selezione manuale circuito o modifica GNSS.
Queste pagine usano il backend corrente, non i vecchi menu TEST26 rimasti nel codice.

Il framebuffer e composto solo dopo il completamento dell'invio precedente.
Menu/GPS aggiornati a1Hz o su comando. Racing conserva la cadenza125ms.
Profilo LCD TEST01 Osptek HPM32, codifica TEST01 DTFORM01, bold/griglia4px, GNSS, racing e CSV invariati.
Non richiede microSD, touch o altri collegamenti. Validazione hardware necessaria.

Estrarre tutto e compilare goats_racing_delta_test_01_joystick.yaml con ESPHome,
oppure caricare bin/firmware.factory.bin via USB a offset0x0 senza erase completo.
[Pacchetto completo](download/RACING_DELTA_TEST_01_JOYSTICK_ESPHOME.zip).
Il firmware TEST01 precedente resta disponibile. Non dichiara risolto lo sfarfallio.
