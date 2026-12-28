#include <cassert>
#include <cmath>
#include <cstdint>
#include <iostream>

uint32_t wall = 100;
uint32_t millis() { return wall; }
#include "goats_laptimer.h"

namespace {
constexpr double base_lat = 45.0;
constexpr double base_lon = 9.0;
constexpr double unit = 0.00001;

struct TrackRun {
  GoatsTrackUsb track{"Circuito", base_lat, base_lon-unit*3, base_lat, base_lon+unit*3,
                      10, 0, {{"S1", base_lat+unit*30, base_lon-unit*3, base_lat+unit*30, base_lon+unit*3},
                              {"S2", base_lat+unit*60, base_lon-unit*3, base_lat+unit*60, base_lon+unit*3}}};
  GoatsLaptimerEngine timer;
  uint32_t tow = 1000;

  void point(double y, double x=0, uint32_t step=40, bool fix=true) {
    tow = (tow + step) % goats_cron::Clock::week;
    wall += 41;  // Delivery clock deliberately differs from GNSS.
    timer.update(&track, fix, base_lat+y*unit, base_lon+x*unit, 45, wall, tow);
  }

  void start() {
    point(-1);
    point(3);
    assert(timer.lap_number()==1);
  }

  void route(bool gap=false, bool fix_loss=false, double finish=1) {
    for (int i=0;i<60;++i) point(3+i*0.4);
    point(29);
    point(31,0,gap ? 120 : 40);
    for (int i=0;i<64;++i) point(31+i*0.4);
    point(59);
    if (fix_loss) point(60,0,40,false);
    point(63);
    for (int i=0;i<92;++i) point(65+i*0.2, 10);
    point(-5,10);
    point(-3);
    point(finish);
  }

  void assert_sum() const {
    assert(timer.last_timing_sector_count()==3);
    uint32_t sum=0;
    for (size_t i=0;i<3;++i) sum+=timer.last_timing_sector_ms(i);
    assert(sum==timer.last_lap_ms());
  }
};

void crossing_checks() {
  using namespace goats_cron;
  constexpr double a=45;
  constexpr double left=8.99, right=9.01;
  LineCrossing line;
  auto sample=[&](double lat,uint64_t t) { return line.observe({lat,9,t},a,left,a,right); };
  assert(!std::isfinite(sample(44.999,0).b));
  assert(!std::isfinite(sample(a,40).b));
  assert(!std::isfinite(sample(44.999,80).b)); // Tangency.
  assert(!std::isfinite(sample(a,120).b));
  auto hit=sample(45.001,160);
  assert(hit.b==120 && hit.c==120);
  assert(!std::isfinite(sample(45.002,200).b));
  LineCrossing outside;
  outside.observe({44.999,9.02,0},a,left,a,right);
  assert(!std::isfinite(outside.observe({45.001,9.02,40},a,left,a,right).b));
  hit=sample(44.999,320);
  assert(hit.b==320 && !std::isfinite(hit.c));
  hit=sample(45.002,360);
  assert(hit.b==360 && std::abs(hit.c-(320+40.0/3))<1e-6);
  hit=sample(44.999,440);
  assert(hit.b==440 && std::isfinite(hit.c)); // Exact 80 ms accepted.

  Clock clock;
  assert(clock.observe(Clock::week-40)==Clock::fresh);
  assert(clock.observe(0)==Clock::fresh && clock.time==Clock::week);
  assert(clock.observe(0)==Clock::duplicate);
  assert(clock.observe(120)==Clock::fresh);
  assert(clock.observe(40)==Clock::restart);
  assert(clock.observe(Clock::week)==Clock::invalid);
  assert(clock.observe(80)==Clock::fresh);
}
} // namespace

int main() {
  crossing_checks();

  TrackRun run;
  run.start();
  const auto start=run.tow;
  run.route();
  // Start bracket has alpha 1/4, end bracket 3/4. The official lap is B+20 ms.
  assert(run.timer.last_lap_ms()==run.tow-start+20);
  assert(run.timer.last_timing_sector_ms(0)==2490);
  assert(run.timer.last_timing_sector_ms(1)==2630);
  run.assert_sum();

  // Repeat the same path. A gap at S1 invalidates C for the full lap.
  const auto next=run.tow;
  run.route(true);
  assert(run.timer.last_lap_ms()==run.tow-next);
  assert(run.timer.last_timing_sector_ms(0)==2560);
  assert(run.timer.last_timing_sector_ms(1)==2640);
  run.assert_sum();

  // Verify a live comparison immediately after the C → B switch at S1.
  TrackRun live;
  live.start();
  live.route();
  for (int i=0;i<60;++i) live.point(3+i*0.4);
  live.point(29);
  assert(std::isfinite(live.timer.live_delta_seconds()));
  live.point(31,0,120);
  // The closest sampled point is at B+2560 ms on both laps.
  // C would be +10 ms because the two start brackets differ by 10 ms.
  assert(std::abs(live.timer.live_delta_seconds()) < 0.001f);

  TrackRun lost;
  lost.start();
  lost.route(false,true);
  assert(lost.timer.lap_number()==2 && lost.timer.last_lap_ms()==0);
  assert(lost.timer.last_timing_sector_count()==0 && lost.timer.best_lap_ms()==0);

  TrackRun missing_best_c;
  missing_best_c.start();
  missing_best_c.route(true);
  assert(missing_best_c.timer.best_lap_ms() > 0);
  for (int i=0;i<60;++i) missing_best_c.point(3+i*0.4);
  assert(std::isnan(missing_best_c.timer.live_delta_seconds()));
  missing_best_c.point(29);
  missing_best_c.point(31,0,120);
  assert(std::isfinite(missing_best_c.timer.live_delta_seconds()));

  std::cout << "cron-C: C, B, settori, delta live, fix, rollover e tangenza OK\n";
}
