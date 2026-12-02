#include <cassert>
#include <cstdint>
#include <cstdio>
struct Test {
 bool diagnostics_=false,flicker_test_=false,alignment_test_=true,fast_display_=true;
 unsigned flush_row_=200;uint32_t now=0,last_ui_=0;unsigned draws=0,transfers=0;
 void gps_diag_draw_(){assert(false);}void flicker_tick_(){assert(false);}
 void racing_draw_(){++draws;flush_row_=0;}
 void racing_flush_(){if(flush_row_<200){++transfers;flush_row_+=16;}}
 void tick(){
#include "gate_impl.h"
 }
};
int main(){Test t;t.racing_draw_();for(t.now=0;t.now<120000;++t.now)t.tick();
 assert(t.draws==1&&t.transfers==13);
 printf("PASS: actual loop presentation gate: one image, 13 initial chunks, zero new draws/transfers for remaining 120s\n");
}
