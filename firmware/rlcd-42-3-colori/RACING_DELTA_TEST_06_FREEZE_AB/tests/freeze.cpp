#include <cassert>
#include <cstdint>
#include <cstdio>
uint32_t clock_now=0;uint32_t millis(){return clock_now;}
class GoatsSpiDiag {
 public:
 bool flicker_test_=true,diagnostics_=false,freeze_settled_=false;
 unsigned flush_row_=200;static constexpr unsigned TH=200;
 uint8_t flicker_phase_=1;uint32_t flicker_start_ms_=0,flicker_last_send_ms_=0;
 unsigned draws=0;
 void racing_draw_(){++draws;flush_row_=0;flicker_last_send_ms_=millis();}
 void flicker_tick_();
};
#include "freeze_impl.h"
int main(){GoatsSpiDiag s;
 clock_now=124;s.flicker_tick_();assert(s.draws==0);
 clock_now=125;s.flicker_tick_();assert(s.draws==1&&s.flicker_phase_==1);
 clock_now=15000;s.flicker_tick_();assert(s.draws==1); // in flight, no overwrite
 s.flush_row_=200;s.flicker_tick_();assert(s.draws==2&&s.flicker_phase_==0);
 clock_now=16000;s.flicker_tick_();assert(!s.freeze_settled_); // A not sent yet
 s.flush_row_=200;s.flicker_tick_();assert(s.freeze_settled_&&s.flicker_start_ms_==16000);
 for(clock_now=16001;clock_now<31000;++clock_now){s.flicker_tick_();assert(s.draws==2);}
 s.flicker_tick_();assert(s.draws==3&&s.flicker_phase_==1);
 s.flush_row_=200;s.flicker_phase_=0;s.freeze_settled_=true;s.flicker_start_ms_=0xfffffff0u;
 clock_now=uint32_t(s.flicker_start_ms_+14999u);s.flicker_tick_();assert(s.draws==3);
 ++clock_now;s.flicker_tick_();assert(s.draws==4&&s.flicker_phase_==1);
 puts("PASS: live cadence, no overwrite in flight, 15 full silent seconds after A flush, automatic resume, millis rollover");
}
