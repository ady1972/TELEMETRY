#include "goats_joystick.h"
#include <cassert>
#include <cstdio>
using namespace goats_joystick;
int main(){
 Filter f;assert(!f.sample(0,0));
 assert(!f.sample(UP,10));assert(!f.sample(0,20));assert(!f.sample(UP,25));
 assert(!f.sample(UP,59));assert(f.sample(UP,60)==UP);
 assert(!f.sample(UP,509));assert(f.sample(UP,510)==UP);assert(f.sample(UP,660)==UP);
 assert(!f.sample(CENTER,661));assert(f.sample(CENTER,696)==CENTER);
 assert(!f.sample(CENTER,2000));assert(!f.sample(0,2001));assert(!f.sample(0,2036));
 assert(!f.sample(CENTER,2040));assert(f.sample(CENTER,2075)==CENTER);
 Filter held;assert(!held.sample(UP,0));
 for(unsigned t=1;t<1000;++t)assert(!held.sample(UP,t));
 assert(!held.sample(0,1000));assert(!held.sample(UP,1010));assert(!held.sample(UP,1044));assert(held.sample(UP,1045)==UP);
 Filter absent;for(unsigned t=0;t<10000;++t)assert(!absent.sample(0,t));
 Filter multi;assert(!multi.sample(0,0));assert(!multi.sample(UP|DOWN,5));assert(!multi.sample(UP|DOWN,40));assert(!multi.sample(UP|DOWN,1000));
 Filter wrap;assert(!wrap.sample(0,0xfffffff0u));assert(!wrap.sample(CENTER,0xfffffff5u));assert(!wrap.sample(CENTER,0x17));assert(wrap.sample(CENTER,0x18)==CENTER);
 Ui u;bool delta=true;
 assert(!u.handle(LEFT,delta,0,3));assert(u.handle(RIGHT,delta,40,3)&&!delta);assert(u.handle(LEFT,delta,40,3)&&delta);
 assert(!u.handle(CENTER,delta,40,3)&&u.page==Page::RACING);
 assert(u.handle(CENTER,delta,0,3)&&u.page==Page::MENU);
 u.handle(UP,delta,0,3);assert(u.focus==5);u.handle(DOWN,delta,0,3);assert(u.focus==0);
 u.handle(DOWN,delta,0,3);u.handle(CENTER,delta,0,3);assert(u.page==Page::RACING&&!delta);
 u.handle(CENTER,delta,0,3);u.handle(DOWN,delta,0,3);u.handle(DOWN,delta,0,3);u.handle(CENTER,delta,0,3);assert(u.page==Page::GPS);
 u.handle(RIGHT,delta,0,3);assert(u.page==Page::MENU&&u.focus==2);
 u.handle(DOWN,delta,0,3);u.handle(CENTER,delta,0,3);assert(u.page==Page::TRACKS&&u.track==0);
 u.handle(UP,delta,0,3);assert(u.track==2);u.handle(DOWN,delta,0,3);assert(u.track==0);
 assert(!u.handle(DOWN,delta,0,0));u.handle(LEFT,delta,0,3);assert(u.page==Page::MENU);
 u.handle(DOWN,delta,0,3);u.handle(CENTER,delta,0,3);assert(u.page==Page::INFO);
 u.handle(CENTER,delta,0,3);u.handle(LEFT,delta,0,3);assert(u.page==Page::RACING);
 puts("PASS: debounce/bounce, absent/boot-held joystick, repeat only UP/DOWN, diagonals, rollover, DELTA/LAP TIME, menu speed gate, GPS/tracks/info/back");
}
