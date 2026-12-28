#define GOATS_DIAG_HOST
#include "goats_track_types.h"
#include <cassert>
#include <initializer_list>
uint32_t fake_ms=0;
uint32_t millis(){return fake_ms;}
#include "goats_laptimer.h"

struct Point { double side; double lat=45; bool fix=true; unsigned step=40; };
unsigned test(std::initializer_list<Point> samples) {
  using namespace goats_timing_diag;
  static Record memory[CAPACITY];
  attach(memory);
  GoatsTrackUsb track;
  track.start_lat=44.9999;track.finish_lat=45.0001;
  track.start_lon=track.finish_lon=7;
  GoatsLaptimerEngine engine;
  fake_ms=1000;
  for (const Point &point:samples) {
    fake_ms+=point.step;
    engine.update(&track,point.fix,point.lat,7+point.side*.00001,50,fake_ms,fake_ms);
  }
  unsigned starts=0;
  while (const auto *record=front()) {
    if (record->bytes[4]==EVENT && record->bytes[26]==START_LAP) ++starts;
    pop();
  }
  return starts;
}
int main() {
  assert(test({{-1},{0},{1},{1},{1}})==1);
  assert(test({{1},{0},{-1}})==1);
  assert(test({{-1},{0},{0},{1}})==1);
  assert(test({{-1},{0},{-1}})==0);
  assert(test({{-1},{0},{0},{-1}})==0);
  assert(test({{0},{1}})==0);
  assert(test({{-1,45.001},{0,45.001},{1,45.001}})==0);
  assert(test({{-1,45.0001},{0,45.0001},{1,45.0001}})==0);
  assert(test({{-1},{0},{0,45.001},{1,45.001}})==0);
  assert(test({{-1},{0},{0,45,false},{1}})==0);
  assert(test({{-1},{0},{1,45,true,120}})==0);
  assert(test({{-1},{0},{0},{0},{1}})==0);
}
