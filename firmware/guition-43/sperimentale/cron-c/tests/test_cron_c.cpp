#include "goats_track_types.h"
#include <cassert>
#include <fstream>
#include <iostream>
#include <iterator>

uint32_t fake_ms = 0;
uint32_t millis() { return fake_ms; }
#include "goats_laptimer.h"

static uint32_t u32(const uint8_t *p) {
  return uint32_t(p[0]) | uint32_t(p[1]) << 8 |
         uint32_t(p[2]) << 16 | uint32_t(p[3]) << 24;
}

static uint32_t sector_sum(const GoatsLaptimerEngine &engine) {
  uint32_t sum = 0;
  for (size_t i = 0; i < engine.last_timing_sector_count(); ++i)
    sum += engine.last_timing_sector_ms(i);
  return sum;
}

static void synthetic(uint32_t split_step, bool reset_epoch, uint32_t expected) {
  GoatsTrackUsb track;
  track.start_lat = 44.9999;
  track.finish_lat = 45.0001;
  track.start_lon = track.finish_lon = 7;
  track.sectors = {{"S1", 44.9999, 7.001, 45.0001, 7.001}};
  GoatsLaptimerEngine engine;
  auto point = [&](uint32_t time, double latitude, double longitude, uint32_t epoch) {
    fake_ms = time;
    engine.update(&track, true, latitude, longitude, 50, time, epoch);
  };
  point(1000, 45, 6.99999, 1000);
  point(1040, 45, 7.00003, 1040);  // C: 1010; B: 1040.
  for (uint32_t time = 1080; time <= 5400; time += 40)
    point(time, 45, 7.00099, time);
  point(5400 + split_step, 45, 7.00101, reset_epoch ? 100 : 5400 + split_step);
  for (uint32_t time = 5560; time <= 9960; time += 40)
    point(time, 45, 7.00003, reset_epoch ? time - 5440 : time);
  point(10000, 45, 6.99999, reset_epoch ? 4560 : 10000);  // C: 9990; B: 10000.
  assert(engine.lap_number() == 2);
  assert(engine.last_lap_ms() == expected);
  assert(engine.consume_lap_completed_event() == (expected != 0));
  if (expected) {
    assert(engine.last_timing_sector_count() == 2);
    assert(engine.last_timing_sector_ms(0) == (expected == 8980 ? 4410 : 4480));
    assert(sector_sum(engine) == expected);
  }

  // The next lap has continuous epochs and must use C again, including
  // after a discarded lap or after a best recorded using B.
  const uint32_t offset = reset_epoch ? 5440 : 0;
  for (uint32_t time = 10040; time <= 14000; time += 40)
    point(time, 45, 7.00099, time - offset);
  point(14040, 45, 7.00101, 14040 - offset);
  for (uint32_t time = 14080; time <= 18160; time += 40)
    point(time, 45, 7.00003, time - offset);
  point(18200, 45, 6.99999, 18200 - offset);
  assert(engine.lap_number() == 3 && engine.consume_lap_completed_event());
  assert(engine.last_lap_ms() == 8200 && engine.best_lap_ms() == 8200);
  assert(engine.last_timing_sector_count() == 2 && sector_sum(engine) == 8200);
}

static void replay(const char *path) {
  std::ifstream input(path, std::ios::binary);
  const std::vector<uint8_t> data((std::istreambuf_iterator<char>(input)), {});
  assert(data.size() == 851200);
  GoatsTrackUsb track;
  track.start_lat = 45.075564382764426;
  track.start_lon = 7.5576549768447885;
  track.finish_lat = 45.075537865285504;
  track.finish_lon = 7.557950019836426;
  track.sectors = {
    {"S1", 45.07435403672557, 7.557274103164673, 45.07411916222386, 7.557284832000733},
    {"S2", 45.07625572697956, 7.556984424591065, 45.076248150649946, 7.5573062896728525}
  };
  const uint32_t expected[] = {53673, 52695, 49414, 59693, 61223, 46241};
  GoatsLaptimerEngine engine;
  size_t lap = 0;
  for (size_t packet = 0; packet < data.size(); packet += 100) {
    const auto *p = data.data() + packet + 6;
    fake_ms = 1000 + packet / 100 * 40;
    engine.update(&track, (p[21] & 1) && p[20] >= 3 && p[23] >= 4,
                  int32_t(u32(p + 28)) * 1e-7, int32_t(u32(p + 24)) * 1e-7,
                  int32_t(u32(p + 60)) * 0.0036f, fake_ms, u32(p));
    if (engine.consume_lap_completed_event()) {
      assert(lap < 6 && engine.last_lap_ms() == expected[lap]);
      assert(engine.last_timing_sector_count() == 3 && sector_sum(engine) == expected[lap]);
      std::cout << "TA28 giro " << lap + 1 << ": " << expected[lap] << " ms\n";
      ++lap;
    }
  }
  assert(lap == 6);
}

int main(int argc, char **argv) {
  synthetic(40, false, 8980);
  synthetic(120, false, 8960);
  synthetic(40, true, 0);
  assert(argc == 1 || argc == 2);
  if (argc == 2) replay(argv[1]);
}
