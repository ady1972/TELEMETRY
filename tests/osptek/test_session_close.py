"""Host exercise of the V0.0.6 menu, touch, and lap engine with fake storage."""
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
INCLUDES = ROOT / "firmware/osptek-rlcd-42-touch/GOATS_OSPTEK_V006/include"
menu = "\n".join(
    line for line in (INCLUDES / "goats_legacy_menu_ui.h").read_text().splitlines()
    if not line.startswith(("#include", "#pragma"))
)

HARNESS = r'''
#include <cassert>
#include <cstdint>
#include <string>
#include <vector>
uint32_t now_ms=1000;
uint32_t millis(){return now_ms;}
template<typename... T> void log(T...){}
#define ESP_LOGI(...) log(__VA_ARGS__)
#define ESP_LOGW(...) log(__VA_ARGS__)
#include "goats_laptimer.h"
#include "goats_session_control.h"
#include "goats_postlap_ui.h"
namespace goats_b {
struct Sector {std::string name;double a,b,c,d;};
struct Track {std::string name;double a,b,c,d;float radius;uint8_t direction;std::vector<Sector> sectors;};
struct State {
 std::vector<Track> tracks{{"TEST",45.0,8.9999,45.0,9.0001,20,0,{}}};
 std::vector<uint8_t> raw;int active_track=0;
 bool running=false,have_prev=false,armed=true,manual_track=false;
 unsigned laps=0,last_lap=0,best_lap=0,last_cross=0;
};
State &state(){static State s;return s;}
uint32_t crc32(const uint8_t*,size_t){return 0;}
}
#include "goats_racing_bridge.h"
namespace goats_archive {
unsigned id=1, discards=0;
unsigned session(){return id;}
bool discard_current(){++discards;return true;}
bool next_session(){++id;return true;}
int session_count(){return 0;}
int laps_in_session(int){return 0;}
}
namespace goats_sd_storage {
bool present=false;
bool ready(){return present;}
bool writable(){return present;}
bool live_open(){return false;}
}
namespace goats_sd_r14_bridge {void discard_summary(uint32_t){}}
namespace goats_usb_msc {bool request_reboot(){return false;}}
namespace goats_screen_mode {
bool &delta(){static bool d=false;return d;}
bool select(bool d){delta()=d;return true;}
}
namespace goats_gps_trace {
unsigned saves=0, discards=0;
bool &recording(){static bool r=false;return r;}
bool finish(bool save){if(save)++saves;else ++discards;return true;}
}
MENU_IMPLEMENTATION
#include "osptek_touch_ui.h"
struct Touch {bool online=true,down=false;int x=370,y=20;uint32_t released_at=0;};
void point(double lat){
 now_ms+=20000;
 goats_racing::consume(true,lat,9.0,40,now_ms);
}
void start(){
 point(44.9995);point(45.0005);
 assert(goats_session_ctl::has_started());
 const auto started=now_ms;
 now_ms+=100;
 assert(goats_laptimer_display_current_ms(now_ms)==100);
 now_ms+=250;
 assert(goats_laptimer_display_current_ms(now_ms)==350);
 assert(goats_laptimer_current_ms(started+1000)==1000);
}
void tap_flag(){
 osptek_touch_ui::begin_frame(0);
 osptek_touch_ui::flag_visible=true;
 Touch t;
 osptek_touch_ui::poll(t);
 t.down=true;
 osptek_touch_ui::poll(t);
 now_ms+=80;
 osptek_touch_ui::poll(t);
 assert(goats_menu::screen()==0);
 t.down=false;t.released_at=now_ms;
 osptek_touch_ui::poll(t);
 assert(goats_menu::screen()==8);
 osptek_touch_ui::poll(t);
 assert(goats_menu::screen()==8 && !goats_session_ctl::paused());
}
int main(){
 goats_menu::init();
 for(unsigned cycle=0;cycle<3;++cycle){
   start();tap_flag();
   goats_menu::activate(true);
   assert(goats_menu::screen()==0 && goats_session_ctl::has_started());
   tap_flag();
   goats_menu::activate(false);
   assert(goats_menu::screen()==goats_menu::SAVE_ERROR_SCREEN);
   assert(goats_gps_trace::saves==0 && !goats_session_ctl::paused());
   goats_menu::cursor()=1;goats_menu::activate(false);
   assert(goats_menu::screen()==9);
   goats_menu::activate(false);
   assert(!goats_menu::save_requested() && goats_session_ctl::paused());
   goats_menu::finish(false);
   assert(goats_menu::screen()==0 && !goats_session_ctl::has_started());
   assert(!goats_laptimer_running() && !goats_session_ctl::paused());
   assert(goats_archive::id==cycle+2);
 }
 assert(goats_archive::discards==3 && goats_gps_trace::discards==3);
 start();
 goats_sd_storage::present=true;
 tap_flag();goats_menu::activate(false);
 assert(goats_menu::save_requested() && goats_menu::screen()==goats_menu::CLOSING_SCREEN);
 goats_menu::finish(true);
 assert(goats_gps_trace::saves==1 && !goats_session_ctl::has_started());
}
'''

with tempfile.TemporaryDirectory() as work:
    source = Path(work) / "session.cpp"
    binary = Path(work) / "session"
    source.write_text(HARNESS.replace("MENU_IMPLEMENTATION", menu))
    subprocess.run(
        ["g++", "-std=c++17", "-I", str(INCLUDES), str(source), "-o", str(binary)],
        check=True,
    )
    subprocess.run([str(binary)], check=True)
print("PASS: flag/cancel, missing-SD save fallback, three discards/restarts and mocked SD save")
