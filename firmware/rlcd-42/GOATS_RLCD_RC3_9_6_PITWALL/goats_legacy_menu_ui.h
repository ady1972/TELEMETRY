#pragma once
#include <cstdint>
#include <algorithm>
#include <string>
#include <vector>
#include "goats_screen_mode.h"
#include "goats_pitwall_ble.h"
#include "goats_lap_speed_stats.h"
// KEY/BOOT UI navigation following the legacy direction/confirm/back behavior.
// No serial communication with GPS; legacy SD/session menus are not enabled yet.
namespace goats_gps_trace { void finish(bool); bool &recording(); }
namespace goats_menu {
inline constexpr int DEVICE_SCREEN=23;
inline constexpr int CLOSING_SCREEN=16;
inline constexpr int TRACK_ACTION_SCREEN=17;
inline constexpr int TRACK_DELETE_SCREEN=18;
inline constexpr int TRACK_DELETE_RESULT_SCREEN=19;
inline constexpr int BLUETOOTH_SCREEN=20;
inline constexpr int BLUETOOTH_PHONES_SCREEN=21;
inline constexpr int BLUETOOTH_FORGET_SCREEN=22;
inline ble_addr_t &phone_to_forget(){static ble_addr_t address{};return address;}
enum class DeleteResult { Busy, StorageError };
inline DeleteResult &delete_result(){static DeleteResult result;return result;}
inline int &screen(){static int v=0;return v;} // 0 racing, 1 menu, 2 postlap, 3 tracks, 4 GPS info, 5 best alert
inline int &cursor(){static int v=0;return v;}
inline int &session_offset(){static int v=0;return v;}
inline int &selected_session(){static int v=0;return v;}
inline int &selected_lap(){static int v=0;return v;}
inline bool &discard_confirm(){static bool v=false;return v;}
inline int &lap_cursor(){static int v=0;return v;}
inline int &track_cursor(){static int v=0;return v;}
// Sort menu indices only; keep the catalogue and active-track identity intact.
inline std::vector<int> track_order(){
 const auto &tracks=goats_b::state().tracks;
 std::vector<int> order(tracks.size());
 for(size_t i=0;i<order.size();++i)order[i]=(int)i;
 std::stable_sort(order.begin(),order.end(),[&](int a,int b){
   const auto &left=tracks[a].name;const auto &right=tracks[b].name;
   return std::lexicographical_compare(left.begin(),left.end(),right.begin(),right.end(),
     [](unsigned char a,unsigned char b){
       if(a>='A' && a<='Z')a+='a'-'A';
       if(b>='A' && b<='Z')b+='a'-'A';
       return a<b;
     });
 });
 return order;
}
inline int active_track_row(){
 const auto order=track_order();
 const auto found=std::find(order.begin(),order.end(),goats_b::state().active_track);
 return found==order.end()?0:(int)(found-order.begin());
}
struct TrackChoice {
 int index=-1;
 int row=0;
 uint32_t revision=0;
};
inline TrackChoice &track_choice(){static TrackChoice choice;return choice;}
inline int pending_track_index(){
 const auto &s=goats_b::state();
 const auto &choice=track_choice();
 if(choice.revision!=s.catalog_revision || choice.index<0 ||
    choice.index>=static_cast<int>(s.tracks.size()))return -1;
 return choice.index;
}
inline void return_to_tracks(){
 const int row=pending_track_index()>=0?track_choice().row:active_track_row();
 track_choice()={};
 screen()=3;
 cursor()=row;
}
inline uint32_t &guard_until(){static uint32_t v=0;return v;}
inline bool &armed(){static bool v=false;return v;}
inline uint32_t &key_down(){static uint32_t v=0;return v;}
inline uint32_t &boot_down(){static uint32_t v=0;return v;}
inline bool &key_moved(){static bool v=false;return v;}
inline void init(){guard_until()=millis()+1800;armed()=false;}
inline void arm_if_ready(bool key_released, bool boot_released){
 if(screen()!=CLOSING_SCREEN && !armed() && (int32_t)(millis()-guard_until())>=0 && key_released && boot_released)armed()=true;
}
inline int count(){
 switch(screen()){
   case 1:return 8;
   case 2:case 10:return 4;
   case 3:return static_cast<int>(goats_b::state().tracks.size())+1;
   case 5:case 8:case TRACK_ACTION_SCREEN:case BLUETOOTH_SCREEN:return 3;
   case 6:return goats_archive::session_count()+1;
   case 7:return goats_archive::laps_in_session(selected_session())+1;
   case 9:case 12:case TRACK_DELETE_SCREEN:case BLUETOOTH_FORGET_SCREEN:return 2;
   case 11:case 15:return 5;
   case BLUETOOTH_PHONES_SCREEN:return goats_pitwall::phones().count+1;
   default:return 1;
 }
}
inline void back(){
 switch(screen()){
   case 1:case 8:screen()=0;cursor()=0;break;
   case 2:screen()=11;cursor()=0;break;
   case 3:screen()=1;cursor()=1;break;
   case 4:screen()=1;cursor()=2;break;
   case 5:screen()=11;cursor()=1;break;
   case 6:screen()=1;cursor()=3;break;
   case 7:screen()=6;cursor()=selected_session();break;
   case 9:screen()=8;cursor()=1;break;
   case 10:screen()=11;cursor()=2;break;
   case 11:screen()=1;cursor()=0;break;
   case 12:screen()=1;cursor()=4;break;
   case 13:screen()=12;cursor()=1;break;
   case 14:screen()=7;cursor()=selected_lap();break;
   case 15:screen()=11;cursor()=3;break;
   case TRACK_ACTION_SCREEN:return_to_tracks();break;
   case TRACK_DELETE_SCREEN:case TRACK_DELETE_RESULT_SCREEN:
     screen()=TRACK_ACTION_SCREEN;cursor()=1;break;
   case DEVICE_SCREEN:screen()=1;cursor()=6;break;
   case BLUETOOTH_SCREEN:screen()=1;cursor()=5;break;
   case BLUETOOTH_PHONES_SCREEN:screen()=BLUETOOTH_SCREEN;cursor()=1;break;
   case BLUETOOTH_FORGET_SCREEN:screen()=BLUETOOTH_PHONES_SCREEN;cursor()=0;break;
 }
}
inline void move(int step){int n=count();if(n<=0)return;cursor()=(cursor()+step+n)%n;if(screen()==3)track_cursor()=cursor();}
inline void key_press(){if(!armed())return; key_down()=millis();key_moved()=false;if(screen()!=0 && screen()!=4){move(1);key_moved()=true;}}
inline void key_release(){if(!armed())return;uint32_t ms=millis()-key_down();if(key_moved()){key_moved()=false;return;}
 if(screen()==0){
   if(ms<700)goats_screen_mode::cycle();
   return;
 }
 if(screen()==4){back();return;}
 if(screen()==12 && ms>=700){screen()=1;cursor()=4;return;}
 if(screen()==8 && ms>=700){screen()=0;cursor()=0;return;}
 if(ms>=700)move(-1);
}
inline void boot_press(){if(!armed())return;boot_down()=millis();}
inline void finish(bool save){
 const uint32_t finish_start=millis();
 ESP_LOGI("SAVE_DIAG","menu begin save=%d",save);
 if(!save && !goats_archive::discard_current()) {
   goats_session_ctl::paused()=false;
   screen()=9;cursor()=0;return;
 }
 goats_gps_trace::finish(save);
 goats_session_ctl::stop();goats_laptimer_reset();
 goats_lap_speed::reset();
 auto &s=goats_b::state();s.running=false;s.have_prev=false;s.laps=0;s.armed=true;
 s.last_lap=s.best_lap=0;s.last_cross=0;
 const uint32_t nvs_start=millis();
 const bool next_ok=goats_archive::next_session();
 ESP_LOGI("SAVE_DIAG","next session ok=%d duration_ms=%lu",next_ok,(unsigned long)(millis()-nvs_start));
 // Closing a session must rearm acquisition for the next finish crossing.
 // has_started stays false until a fresh lap starts: USB remains available.
 goats_session_ctl::resume();
 screen()=0;cursor()=0;
 ESP_LOGI("SAVE_DIAG","menu done duration_ms=%lu",(unsigned long)(millis()-finish_start));
}
inline bool &save_requested(){static bool value=false;return value;}
inline void request_finish(bool save){
 ESP_LOGI("SAVE_DIAG","finish requested save=%d",save);
 save_requested()=save;
 // Freeze session acquisition while the loop drains the tail of the trace.
 goats_session_ctl::paused()=true;
 armed()=false;
 screen()=CLOSING_SCREEN;
 cursor()=0;
}
inline void boot_release(){if(!armed())return;uint32_t held=millis()-boot_down();bool longp=held>=800;
 if(screen()==0 && held>=3000){screen()=8;cursor()=0;return;}

 if(longp||screen()==DEVICE_SCREEN){back();return;}
 if(screen()==BLUETOOTH_PHONES_SCREEN){
   if(goats_pitwall::forget_pending)return;
   const auto phones=goats_pitwall::phones();
   if(cursor()>=0 && cursor()<phones.count){
     phone_to_forget()=phones.addresses[cursor()];
     screen()=BLUETOOTH_FORGET_SCREEN;cursor()=0;
   }else back();
   return;
 }
 if(screen()==BLUETOOTH_FORGET_SCREEN){
   if(cursor()==1)goats_pitwall::forget(phone_to_forget());
   back();return;
 }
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
 if(screen()==13){back();return;}
 if(screen()==BLUETOOTH_SCREEN){
   if(cursor()==0)goats_pitwall::open_pairing();
   else if(cursor()==1){screen()=BLUETOOTH_PHONES_SCREEN;cursor()=0;}
   else {screen()=1;cursor()=5;}
   return;
 }
 if(screen()==15){
   if(cursor()==4){back();return;}
   const goats_screen_mode::Mode modes[]={goats_screen_mode::DELTA,goats_screen_mode::LAP_TIME,goats_screen_mode::QUALIFICA,goats_screen_mode::GARA};
   if(goats_screen_mode::select(modes[cursor()])){screen()=11;cursor()=3;}
   return;
 }
 if(screen()==8){if(cursor()==0)request_finish(true);else if(cursor()==1){screen()=9;cursor()=0;}else {screen()=0;cursor()=0;}return;}
 if(screen()==9){if(cursor()==0)request_finish(false);else {screen()=8;cursor()=1;}return;}
 if(screen()==10){if(cursor()==0)goats_session_ctl::auto_timeout_ms()=30000;else if(cursor()==1)goats_session_ctl::auto_timeout_ms()=60000;else if(cursor()==2)goats_session_ctl::auto_timeout_ms()=90000;screen()=11;cursor()=2;return;}
 if(screen()==1){switch(cursor()){
  case 0:screen()=11;cursor()=0;break;
  case 1:screen()=3;cursor()=active_track_row();break;
  case 2:screen()=4;cursor()=0;break;
  case 3:screen()=6;cursor()=0;break;
  case 4:screen()=12;cursor()=1;break;
  case 6:screen()=DEVICE_SCREEN;cursor()=0;break;
  case 5:screen()=BLUETOOTH_SCREEN;cursor()=0;break;
  default:screen()=0;cursor()=0;break;
 }return;}
 if(screen()==11){switch(cursor()){
  case 0:screen()=2;cursor()=0;break;
  case 1:screen()=5;cursor()=0;break;
  case 2:screen()=10;cursor()=1;break;
  case 3:screen()=15;cursor()=goats_screen_mode::mode()==goats_screen_mode::GARA?3:(goats_screen_mode::mode()==goats_screen_mode::QUALIFICA?2:(goats_screen_mode::delta()?0:1));break;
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
 if(screen()==3){
   const auto order=track_order();
   if(cursor()>=0 && cursor()<static_cast<int>(order.size())){
     track_choice()={order[cursor()],cursor(),goats_b::state().catalog_revision};
     screen()=TRACK_ACTION_SCREEN;
     cursor()=0;
   }else back();
   return;
 }
 if(screen()==TRACK_ACTION_SCREEN){
   const int index=pending_track_index();
   if(index<0 || cursor()==2){back();return;}
   if(cursor()==1){screen()=TRACK_DELETE_SCREEN;cursor()=0;return;}
   auto &s=goats_b::state();
   s.active_track=index;s.manual_track=true;s.have_prev=false;s.running=false;
   s.laps=0;s.best_lap=s.last_lap=0;
   goats_laptimer_reset();
   track_choice()={};
   screen()=1;cursor()=0;return;
 }
 if(screen()==TRACK_DELETE_RESULT_SCREEN){
   screen()=TRACK_ACTION_SCREEN;cursor()=0;return;
 }
 if(screen()==TRACK_DELETE_SCREEN){
   const int index=pending_track_index();
   if(index<0){return_to_tracks();return;}
   if(cursor()==0){screen()=TRACK_ACTION_SCREEN;cursor()=0;return;}
   if(goats_session_ctl::has_started() || goats_gps_trace::recording() ||
      goats_sd_storage::live_open() || goats_b::state().receiving || goats_b::state().tx_active){
     delete_result()=DeleteResult::Busy;
     screen()=TRACK_DELETE_RESULT_SCREEN;cursor()=0;return;
   }
   if(!goats_b::delete_track(index)){
     delete_result()=DeleteResult::StorageError;
     screen()=TRACK_DELETE_RESULT_SCREEN;cursor()=0;return;
   }
   goats_laptimer_reset();
   goats_lap_speed::reset();
   cursor()=std::clamp(track_choice().row,0,
                       static_cast<int>(goats_b::state().tracks.size()));
   track_choice()={};
   screen()=3;return;
 }
 if(screen()==6){
   if(cursor()<goats_archive::session_count()){selected_session()=cursor();screen()=7;cursor()=0;}
   else back();
   return;
 }
 if(screen()==7){
   if(cursor()<goats_archive::laps_in_session(selected_session())){selected_lap()=cursor();screen()=14;cursor()=0;}
   else back();
   return;
 }
 if(screen()==14 || screen()==4)back();
}
}
