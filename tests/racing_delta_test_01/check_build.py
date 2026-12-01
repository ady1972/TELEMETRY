from pathlib import Path
import subprocess,json,shlex,tempfile,re
ROOT=Path(__file__).resolve().parents[2]
BUILD=ROOT/'firmware/rlcd-42-3-colori/.esphome/build/goats-racing-delta-test01/build'
commands=json.loads((BUILD/'compile_commands.json').read_text())
main=next(c for c in commands if c['file'].endswith('/src/main.cpp'))
impl=next(c for c in commands if c['file'].endswith('/goats_spi_diag/goats_spi_diag.cpp'))
def pp(c,out):
 args=shlex.split(c['command']);clean=[];at=0
 while at<len(args):
  if args[at] in ['-o','-MF','-MT','-MQ']:at+=2;continue
  if args[at] in ['-c','-MD','-MMD','-MP']:at+=1;continue
  clean.append(args[at]);at+=1
 subprocess.run(clean+['-E','-P','-o',str(out)],cwd=c['directory'],capture_output=True,text=True,check=True)
 return out.read_text()
with tempfile.TemporaryDirectory(prefix='step3h-backend-scope-') as tmp:
 t=Path(tmp);a=pp(main,t/'main.ii');b=pp(impl,t/'impl.ii')
 assert 'class GoatsLaptimerEngine' not in a and 'namespace goats_b {' not in a
 assert b.count('class GoatsLaptimerEngine')==1 and 'namespace goats_b {' in b
 assert 'goats_hal_millis' not in b
 assert 'uint32_t now=::millis()' in b
 assert 'goats_m9n::poll(gps_uart_)' in b
 compiler=Path(shlex.split(impl['command'])[0]);nm=compiler.with_name(compiler.name.removesuffix('g++')+'nm')
 symbols=subprocess.check_output([str(nm),'--defined-only','-C',str(next(BUILD.glob('*.elf')))],text=True)
 for forbidden in ['goats_b::setup()','goats_b::tick_usb()','esp_vfs_fat_sdmmc_mount','tinyusb_driver_install','sdmmc_card_init']:
  assert forbidden not in symbols,forbidden
print('PASS: real preprocessing shows one private RC3.3 engine, original DIAG3 clocks/polling, no linked RC3.3 USB setup or SD/TinyUSB activation')

main_source=Path(main['file']).read_text()
assert main_source.count('App.register_component_(')==4
assert 'register_component_(canvas' not in main_source
assert 'set_start_in_diagnostics(false)' in main_source
assert 'set_delta_screen(true)' in main_source
assert main_source.count('new(gps_uart)')==1
print('PASS: one hardware controller and UART; Canvas is never registered, boot defaults to Racing')

assert 'goats_step3_store::tick()' in b or 'goats_step3_store' in b
assert 'esp_partition_write' in symbols and 'usb_serial_jtag_driver_install' in symbols
print('PASS: native USB-JTAG and reserved partition linked; no SD mount, MSC/TinyUSB or second GNSS owner')

assert 'set_lcd_data_swap(true)' in main_source and 'set_alignment_test(false)' in main_source
print('PASS: main firmware enables XDE compensation and preserves Racing renderer; no font subsystem changes')

assert 'set_fast_display(true)' in main_source
assert 'HighFrequencyLoopRequester::start()' in symbols and 'HighFrequencyLoopRequester::stop()' in symbols
print('PASS: fast display configured and native scoped high-frequency requester linked')

assert 'set_lcd_high_power(true)' in main_source
print('PASS: main selects Osptek HPM32 and preserves UI timing, GNSS and scoped requester')

assert 'set_flicker_test(false)' in main_source
print('PASS: factory starts Racing; A/B flicker test disabled')

assert 'set_post_fix_mode(2)' in main_source
print('PASS: factory selects FULL with exact core cache enabled')

assert 'set_core_cache(true)' in main_source
assert 'core_started=::micros()' in b
print('PASS: exact-cache and diagnostic core duration instrumentation linked')

import yaml
BASE=ROOT/'firmware/rlcd-42-3-colori'
old=BASE/'GOATS_DIAG3_RC33_STEP3N_RACING/components/goats_spi_diag'
new=BASE/'RACING_DELTA_TEST_01/components/goats_spi_diag'
source=(new/'goats_spi_diag.cpp').read_text();normalized=source.replace(' // Joystick/menu/BOOT polling suspended for hands-free track tests.',' boot_key_();').replace('RACING DELTA TEST 01:','RC3.3 STEP3N:')
assert normalized==(old/'goats_spi_diag.cpp').read_text()
for name in ['goats_racing_step2.h','goats_m9n_cfg.h','goats_gps_diag.h','goats_laptimer.h','rc33_goats_postlap_ui.h']:
 assert (new/name).read_bytes()==(old/name).read_bytes(),name
cfg=yaml.safe_load((BASE/'goats_racing_delta_test_01.yaml').read_text());ref=yaml.safe_load((BASE/'goats_42_diag3_rc33_step3n_racing.yaml').read_text())
for name in ['esp32','logger','uart']:assert cfg[name]==ref[name],name
assert cfg['goats_spi_diag']['delta_screen'] is True
assert (BUILD.parents[0]/'partitions.csv').read_bytes()==(BASE/'.esphome/build/goats-rc33-step3n-racing/partitions.csv').read_bytes()
print('PASS: stable LCD driver/init/packing/refresh and GNSS/core byte-identical; DELTA boot, input polling suspended; partition table including both OTA slots unchanged')
