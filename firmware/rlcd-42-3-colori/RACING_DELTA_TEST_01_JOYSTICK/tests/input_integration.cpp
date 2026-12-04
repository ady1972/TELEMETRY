#include "goats_joystick.h"
#include <cassert>
#include <cstdio>
#include <cstdint>
#include <vector>
uint32_t clock_now=0;uint32_t millis(){return clock_now;}
constexpr int LOW=0,HIGH=1;int levels[48];
int digitalRead(int p){assert(p==4||p==5||p==6||p==15||p==7);return levels[p];}
namespace goats_gps_diag {struct {bool pvt_fresh(uint32_t)const{return true;}}stability;}
namespace goats_m9n {struct {float speed_kmh=0;}state;}
namespace goats_b {struct State{std::vector<int>tracks{1,2};};State&state(){static State s;return s;}}
class GoatsSpiDiag {public:
 uint32_t joystick_poll_ms_=0;goats_joystick::Filter joystick_filter_;
 goats_joystick::Ui joystick_ui_;bool delta_screen_=true,joystick_redraw_=false;
 void joystick_tick_();
};
#include "input_impl.h"
int main(){for(auto &v:levels)v=HIGH;GoatsSpiDiag s;
 auto tick=[&](unsigned n){while(n--){++clock_now;s.joystick_tick_();}};
 auto press=[&](int pin){levels[pin]=LOW;tick(45);levels[pin]=HIGH;tick(45);};
 tick(1000);assert(!s.joystick_redraw_&&s.joystick_ui_.page==goats_joystick::Page::RACING);
 press(7);assert(s.joystick_redraw_&&s.joystick_ui_.page==goats_joystick::Page::MENU);
 s.joystick_redraw_=false;press(5);assert(s.joystick_ui_.focus==1&&s.joystick_redraw_);
 press(15);assert(s.joystick_ui_.page==goats_joystick::Page::RACING&&!s.delta_screen_);
 press(6);assert(s.delta_screen_);
 goats_m9n::state.speed_kmh=40;s.joystick_redraw_=false;press(7);
 assert(s.joystick_ui_.page==goats_joystick::Page::RACING&&!s.joystick_redraw_);
 puts("PASS: actual GPIO scanner 4/5/6/15/7, absent joystick, queued menu/redraw, LAP TIME/DELTA and speed gate; compiled without UART/SPI/core side effects");
}
