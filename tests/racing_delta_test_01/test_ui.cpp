#define GOATS_RC33_STEP1_IMPL
#include "graphics.h"
using namespace esphome;
#include "glyphs.h"
uint32_t test_now=1000;
uint32_t millis(){return test_now;}
int boot_level=1;
constexpr int LOW=0;
int digitalRead(int pin){assert(pin==0);return boot_level;}
namespace goats_m9n {
struct {float hdop=.62f,speed_kmh=84;unsigned used_sats=18,visible_sats=29;}state;
}
namespace goats_gps_diag {struct {bool fresh=true;bool pvt_fresh(uint32_t)const{return fresh;}bool dop_fresh(uint32_t)const{return fresh;}bool sat_fresh(uint32_t)const{return fresh;}}stability;}
namespace goats_b {struct Track{std::string name;};struct State{int active_track=0;std::vector<Track>tracks{{"LONATO"}};};inline State &state(){static State s;return s;}}
uint32_t best_ms=82987,current_ms=83432;
float live_delta=-.247f,post_delta=.445f;
uint32_t display_ms=83432;
uint32_t goats_laptimer_display_current_ms(uint32_t){return display_ms;}
bool best_event=false,lap_event=false;
bool goats_laptimer_consume_new_best_event(){bool v=best_event;best_event=false;return v;}
bool goats_laptimer_consume_lap_completed_event(){bool v=lap_event;lap_event=false;return v;}
uint32_t goats_laptimer_best_lap_ms(){return best_ms;}
uint32_t goats_laptimer_current_ms(uint32_t){return current_ms;}
uint32_t goats_laptimer_last_lap_ms(){return 83432;}
float goats_laptimer_post_lap_best_delta_seconds(){return post_delta;}
float goats_laptimer_live_delta_seconds(){return live_delta;}
float goats_laptimer_sector_display_delta_seconds(size_t n,uint32_t){return n==0?-.12f:n==1?.18f:NAN;}
#include "rc33_goats_postlap_ui.h"
#include "goats_racing_step2.h"


int main(){display::Display canvas;display_ms=1375;post_delta=-.445f;live_delta=-.247f;
assert(goats_ui::mode()==2&&goats_ui::duration_ms()==5000&&goats_ui::best_duration_ms()==3000);
goats_step2_render::draw(canvas,fonts,9000,true);assert(canvas.has("DELTA")&&canvas.has("0:01.375"));
best_event=lap_event=true;goats_ui::capture(10000);
goats_step2_render::draw(canvas,fonts,10000,true);assert(canvas.has("NEW BEST LAP"));
goats_step2_render::draw(canvas,fonts,10500,true);assert(!canvas.has("NEW BEST LAP"));
goats_step2_render::draw(canvas,fonts,13000,true);assert(canvas.has("DELTA")&&!canvas.has("NEW BEST LAP")&&canvas.has("-0.445"));
goats_step2_render::draw(canvas,fonts,13500,true);assert(canvas.has("DELTA")&&!canvas.has("-0.445")&&canvas.has("0:01.375"));
goats_step2_render::draw(canvas,fonts,15000,true);assert(canvas.has("DELTA")&&canvas.has("-0.247"));
canvas.save("/tmp/racing_delta_default.ppm");
goats_step2_render::draw(canvas,fonts,16000,false);assert(canvas.has("LAP TIME"));
puts("PASS: DELTA persists, post-lap 5s/500ms blink, NEW BEST fullscreen 3s and return DELTA, live clock and LAP TIME retained");}
