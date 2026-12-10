#include <cassert>
#include <cstdint>
#include <string>
#include <vector>

uint32_t now_ms=1000;
uint32_t millis(){return now_ms;}
template<typename... Args> void host_log(Args...){}
#define ESP_LOGI(...) host_log(__VA_ARGS__)

#include "goats_session_control.h"

namespace goats_b {
struct Track { std::string name; };
struct State {
    std::vector<Track> tracks{{"Zeta"},{"alpha"},{"Beta"}};
    uint32_t catalog_revision=0;
    int active_track=0;
    bool manual_track=false, have_prev=true, running=true, armed=true;
    bool receiving=false, tx_active=false;
    unsigned laps=3, best_lap=123, last_lap=125, last_cross=1;
};
State &state(){static State value;return value;}
bool storage_ok=true;
bool delete_track(int index){
    if(!storage_ok)return false;
    auto &s=state();
    s.tracks.erase(s.tracks.begin()+index);
    ++s.catalog_revision;
    if(s.active_track==index)s.active_track=-1;
    else if(s.active_track>index)--s.active_track;
    return true;
}
}
namespace goats_archive {
bool discard_current(){return true;}
bool next_session(){return true;}
int session_count(){return 0;}
int laps_in_session(int){return 0;}
}
namespace goats_sd_storage { bool live_open(){return false;} }
namespace goats_usb_msc { bool request_reboot(){return false;} }
namespace goats_gps_trace {
void finish(bool){}
bool &recording(){static bool value=false;return value;}
}
namespace goats_ui {
int &mode(){static int value=0;return value;}
int &duration_ms(){static int value=0;return value;}
int &content(){static int value=0;return value;}
bool &best_enabled(){static bool value=false;return value;}
int &best_duration_ms(){static int value=0;return value;}
}
int resets=0;
void goats_laptimer_reset(){++resets;}

#include "goats_legacy_menu_ui.h"

void boot(uint32_t duration=100){
    goats_menu::boot_press();
    now_ms+=duration;
    goats_menu::boot_release();
}

void key(){
    goats_menu::key_press();
    now_ms+=100;
    goats_menu::key_release();
}

int main(){
    using namespace goats_menu;
    auto &state=goats_b::state();
    armed()=true;
    screen()=1;
    cursor()=1;
    boot();
    assert(screen()==3 && cursor()==2);
    key();
    boot();
    assert(screen()==TRACK_ACTION_SCREEN && pending_track_index()==1);
    assert(state.active_track==0 && state.running && state.laps==3 && resets==0);

    key();
    boot();
    assert(screen()==TRACK_DELETE_SCREEN && cursor()==0 && state.tracks.size()==3);
    boot();
    assert(screen()==TRACK_ACTION_SCREEN && state.tracks.size()==3);
    key();
    boot();
    key();
    goats_session_ctl::has_started()=true;
    boot();
    assert(screen()==TRACK_DELETE_RESULT_SCREEN && delete_result()==DeleteResult::Busy);
    assert(state.active_track==0 && state.running && state.laps==3 && resets==0);
    goats_session_ctl::has_started()=false;
    boot();
    key();
    boot();
    key();
    goats_b::storage_ok=false;
    boot();
    assert(screen()==TRACK_DELETE_RESULT_SCREEN && delete_result()==DeleteResult::StorageError);
    assert(state.tracks.size()==3 && resets==0);
    goats_b::storage_ok=true;
    boot();
    boot(800);
    assert(screen()==3 && cursor()==0 && resets==0);
    key();
    boot();
    assert(pending_track_index()==2);
    boot();
    assert(screen()==1 && state.active_track==2 && state.manual_track);
    assert(!state.running && state.laps==0 && resets==1);

    screen()=3;
    cursor()=0;
    boot();
    state.tracks={{"Nuovo"}};
    ++state.catalog_revision;
    assert(pending_track_index()==-1);
    boot();
    assert(screen()==3 && cursor()==0 && resets==1);

    state.active_track=0;
    boot();
    key();
    boot();
    key();
    boot();
    assert(screen()==3 && cursor()==0 && state.tracks.empty());
    assert(state.active_track==-1 && resets==2);
    boot();
    assert(screen()==3 && resets==2);
}
