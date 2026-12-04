# RACING DELTA V006 JOYSTICK TEST 01

Variante separata del test LCD V006 non touch con joystick digitale 5 vie.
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
Profilo LCD V006 LPM8, codifica x^1, bold/griglia4px, GNSS, racing e CSV invariati.
Non richiede microSD, touch o altri collegamenti. Validazione hardware necessaria.

Estrarre tutto e compilare goats_racing_delta_v006_joystick_test_01.yaml con ESPHome,
oppure caricare bin/firmware.factory.bin via USB a offset0x0 senza erase completo.
[Pacchetto completo](download/RACING_DELTA_V006_JOYSTICK_TEST_01_ESPHOME.zip).
Il test LCD precedente resta disponibile. Non dichiara risolto lo sfarfallio.
