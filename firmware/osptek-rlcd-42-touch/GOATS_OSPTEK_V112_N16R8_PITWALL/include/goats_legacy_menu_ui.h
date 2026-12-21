#pragma once
#include <cstdint>
#include "goats_screen_mode.h"
#include "goats_pitwall_ble.h"
#include "goats_lap_speed_stats.h"
#include "goats_sd_r14_bridge.h"
// RC3.3 menu actions driven by the Osptek touch interface.
namespace goats_gps_trace { bool finish(bool); bool &recording(); }
namespace goats_menu {
inline constexpr int CLOSING_SCREEN=16;
inline constexpr int SAVE_ERROR_SCREEN=17;
inline constexpr int BLUETOOTH_SCREEN=20;
inline constexpr int BLUETOOTH_PHONES_SCREEN=21;
inline constexpr int BLUETOOTH_FORGET_SCREEN=22;
inline ble_addr_t phone_to_forget{};
inline uint32_t confirm_at=0, closing_at=0;
inline bool report_confirm=false;
inline bool auto_finish_attempted=false;
inline const char *save_error="MICROSD NON DISPONIBILE";
inline int &screen(){static int v=0;return v;} // 0 racing, 1 menu, 2 postlap, 3 tracks, 4 GPS info, 5 best alert
inline int &cursor(){static int v=0;return v;}
inline int &session_offset(){static int v=0;return v;}
inline int &selected_session(){static int v=0;return v;}
inline int &selected_lap(){static int v=0;return v;}
inline bool &discard_confirm(){static bool v=false;return v;}
inline int &lap_cursor(){static int v=0;return v;}
inline int &track_cursor(){static int v=0;return v;}
inline uint32_t &guard_until(){static uint32_t v=0;return v;}
inline bool &armed(){static bool v=false;return v;}
inline void init(){guard_until()=millis()+1800;armed()=false;}
inline void arm_if_ready(bool key_released, bool boot_released){
 if(screen()!=CLOSING_SCREEN && !armed() && (int32_t)(millis()-guard_until())>=0 && key_released && boot_released)armed()=true;
}
inline int count(){return screen()==BLUETOOTH_SCREEN?3:screen()==BLUETOOTH_PHONES_SCREEN?goats_pitwall::phones().count+1:screen()==BLUETOOTH_FORGET_SCREEN?2:screen()==1?7:screen()==12?2:screen()==13?1:screen()==15?5:screen()==11?5:screen()==2?4:screen()==5?3:screen()==3?(int)goats_b::state().tracks.size():screen()==6?std::max(1,goats_archive::session_count()):screen()==7?std::max(1,goats_archive::laps_in_session(selected_session())):screen()==8?3:screen()==9?2:screen()==SAVE_ERROR_SCREEN?2:screen()==10?4:1;}
inline void move(int step){int n=count();if(n<=0)return;cursor()=(cursor()+step+n)%n;if(screen()==3)track_cursor()=cursor();}
inline void finish(bool save){
 const uint32_t finish_start=millis();
 ESP_LOGI("SAVE_DIAG","menu begin save=%d",save);
 if(!save && !goats_archive::discard_current()) {
   goats_session_ctl::paused()=false;
   screen()=9;cursor()=0;
   ESP_LOGW("SAVE_DIAG","Discard archive failed");return;
 }
 if(!goats_gps_trace::finish(save)){
   save_error="ERRORE SALVATAGGIO SD";
   goats_session_ctl::paused()=false;
   screen()=SAVE_ERROR_SCREEN;cursor()=0;return;
 }
 if(!save)goats_sd_r14_bridge::discard_summary(goats_archive::session());
 goats_session_ctl::stop();goats_laptimer_reset();
 goats_lap_speed::reset();
 goats_ui::show_until()=0;goats_ui::best_until()=0;
 auto &s=goats_b::state();s.running=false;s.have_prev=false;s.laps=0;s.armed=true;
 s.last_lap=s.best_lap=0;s.last_cross=0;
 const uint32_t nvs_start=millis();
 const bool next_ok=goats_archive::next_session();
 ESP_LOGI("SAVE_DIAG","next session ok=%d duration_ms=%lu",next_ok,(unsigned long)(millis()-nvs_start));
 // Closing a session must rearm acquisition for the next finish crossing.
 // has_started stays false until a fresh lap starts: USB remains available.
 goats_session_ctl::resume();
 auto_finish_attempted=false;
 screen()=0;cursor()=0;
 ESP_LOGI("SAVE_DIAG","menu done work_ms=%lu from_request_ms=%lu",(unsigned long)(millis()-finish_start),(unsigned long)(millis()-closing_at));
}
inline bool &save_requested(){static bool value=false;return value;}
inline void request_finish(bool save){
 if(save && (!goats_sd_storage::ready() || !goats_sd_storage::writable())){
   save_error="MICROSD NON DISPONIBILE";
   screen()=SAVE_ERROR_SCREEN;cursor()=0;
   ESP_LOGI("SAVE_DIAG","Save unavailable: SD absent, disabled or read only");
   return;
 }
 closing_at=millis();
 ESP_LOGI("SAVE_DIAG","finish requested save=%d",save);
 save_requested()=save;
 // Freeze session acquisition while the loop drains the tail of the trace.
 goats_session_ctl::paused()=true;
 armed()=false;
 screen()=CLOSING_SCREEN;
 cursor()=0;
}
inline void activate(bool longp, bool finish=false){
 if(!armed())return;
 if(screen()==0 && finish){confirm_at=millis();report_confirm=true;screen()=8;cursor()=0;return;}
 if(screen()==SAVE_ERROR_SCREEN){screen()=(!longp && cursor()==1)?9:8;cursor()=0;return;}

 if(screen()==BLUETOOTH_SCREEN){
   if(longp || cursor()==2){screen()=1;cursor()=5;}
   else if(cursor()==0)goats_pitwall::open_pairing();
   else {screen()=BLUETOOTH_PHONES_SCREEN;cursor()=0;}
   return;
 }
 if(screen()==BLUETOOTH_PHONES_SCREEN){
   const auto phones=goats_pitwall::phones();
   if(longp || cursor()>=phones.count){screen()=BLUETOOTH_SCREEN;cursor()=1;}
   else if(cursor()>=0 && !goats_pitwall::forget_pending){
     phone_to_forget=phones.addresses[cursor()];
     screen()=BLUETOOTH_FORGET_SCREEN;cursor()=0;
   }
   return;
 }
 if(screen()==BLUETOOTH_FORGET_SCREEN){
   if(!longp && cursor()==1)goats_pitwall::forget(phone_to_forget);
   screen()=BLUETOOTH_PHONES_SCREEN;cursor()=0;
   return;
 }
 if(longp){if(screen()==0)return;if(screen()==1)screen()=0;else if(screen()==8){screen()=0;cursor()=0;}else if(screen()==9){screen()=8;cursor()=1;}else if(screen()==10){screen()=11;cursor()=2;}else if(screen()==15){screen()=11;cursor()=3;}else if(screen()==11){screen()=1;cursor()=0;}else if(screen()==12 || screen()==13){screen()=1;cursor()=4;}else if(screen()==14){screen()=7;cursor()=selected_lap();}else if(screen()==7){screen()=6;cursor()=selected_session();}else if(screen()==2 || screen()==5){screen()=11;cursor()=0;}else {screen()=1;cursor()=0;}return;}
 if(screen()==0){screen()=1;cursor()=0;return;}
 if(screen()==12){
   if(cursor()==0){
     if(goats_session_ctl::has_started() || goats_gps_trace::recording() || goats_sd_storage::live_open()){
       screen()=13;cursor()=0;return;
     }
     if(!goats_usb_msc::request_reboot()){screen()=13;cursor()=0;}
   }else{screen()=1;cursor()=4;}
   return;
 }
 if(screen()==13){screen()=1;cursor()=4;return;}
 if(screen()==15){
   if(cursor()==4 || (cursor()>=0 && cursor()<4 &&
      goats_screen_mode::select(goats_screen_mode::pages[cursor()]))){screen()=11;cursor()=3;}
   return;
 }
 if(screen()==8){if(cursor()==0)request_finish(true);else if(cursor()==1){screen()=9;cursor()=0;}else {screen()=0;cursor()=0;}return;}
 if(screen()==9){if(cursor()==0)request_finish(false);else {screen()=8;cursor()=1;}return;}
 if(screen()==10){if(cursor()==0)goats_session_ctl::auto_timeout_ms()=30000;else if(cursor()==1)goats_session_ctl::auto_timeout_ms()=60000;else if(cursor()==2)goats_session_ctl::auto_timeout_ms()=90000;screen()=11;cursor()=2;return;}
 if(screen()==1){switch(cursor()){
  case 0:screen()=11;cursor()=0;break;
  case 1:screen()=3;cursor()=goats_b::state().active_track<0?0:goats_b::state().active_track;break;
  case 2:screen()=4;cursor()=0;break;
  case 3:screen()=6;cursor()=0;break;
  case 4:screen()=12;cursor()=1;break;
  case 5:screen()=BLUETOOTH_SCREEN;cursor()=0;break;
  default:screen()=0;cursor()=0;break;
 }return;}
 if(screen()==11){switch(cursor()){
  case 0:screen()=2;cursor()=0;break;
  case 1:screen()=5;cursor()=0;break;
  case 2:screen()=10;cursor()=1;break;
  case 3:
    screen()=15;cursor()=0;
    for(int i=0;i<4;i++)if(goats_screen_mode::pages[i]==goats_screen_mode::mode())cursor()=i;
    break;
  default:screen()=1;cursor()=0;break;
 }return;}
 if(screen()==2){switch(cursor()){
 case 0:goats_ui::mode()=(goats_ui::mode()+1)%3;break;
 case 1:goats_ui::duration_ms()=goats_ui::duration_ms()>=30000?3000:goats_ui::duration_ms()+1000;break;
 case 2:goats_ui::content()=1-goats_ui::content();break;
 default:screen()=11;cursor()=0;break;
 }return;}
 if(screen()==5){switch(cursor()){
 case 0:goats_ui::best_enabled()=!goats_ui::best_enabled();break;
 case 1:goats_ui::best_duration_ms()=goats_ui::best_duration_ms()>=10000?1000:goats_ui::best_duration_ms()+1000;break;
 default:screen()=11;cursor()=1;break;
 }return;}
 if(screen()==3){auto &s=goats_b::state();if(cursor()>=0 && cursor()<(int)s.tracks.size()){
 s.active_track=cursor();s.manual_track=true;s.have_prev=false;s.running=false;s.laps=0;s.best_lap=s.last_lap=0;
 goats_laptimer_reset();} screen()=1;cursor()=0;return;}
 if(screen()==6){if(goats_archive::session_count()>0){selected_session()=cursor();screen()=7;cursor()=0;}return;}
 if(screen()==7){if(goats_archive::laps_in_session(selected_session())>0){selected_lap()=cursor();screen()=14;cursor()=0;}return;}
 if(screen()==14){screen()=7;cursor()=selected_lap();return;}
 if(screen()==4){screen()=1;cursor()=0;}
}
}
