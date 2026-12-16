"""Drive the ID1 lap engine through real sector and finish crossings."""

from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIRMWARE = ROOT / "firmware/guition-43/goats_guition_43_v1_0_24_id1_usb"
track_header = (FIRMWARE / "goats_usb_tracks_v1025.h").read_text()
track_types = track_header.split("struct GoatsSectorUsb", 1)[1].split(
    "class GoatsUsbTrackStore", 1
)[0]

with tempfile.TemporaryDirectory() as work:
    source = Path(work) / "sectors.cpp"
    source.write_text(
        "#include <array>\n#include <cassert>\n#include <cmath>\n#include <cstdint>\n"
        "#include <string>\n#include <vector>\nstruct GoatsSectorUsb" + track_types + r'''
static uint32_t clock_ms;
uint32_t millis() { return clock_ms; }
#include "goats_laptimer.h"

int main() {
  GoatsTrackUsb track;
  track.start_lat = track.finish_lat = 45;
  track.start_lon = 9;
  track.finish_lon = 9.001;
  track.sectors = {
      {"S1", 45.001, 9, 45.001, 9.001},
      {"S2", 45.002, 9, 45.002, 9.001},
  };
  GoatsLaptimerEngine timer;
  auto point = [&](double lat, double lon, uint32_t time) {
    clock_ms = time;
    timer.update(&track, true, lat, lon, 60.f, time);
  };
  auto check = [&](size_t sector, int status, float delta) {
    assert(timer.sector_display_status(sector, clock_ms) == status);
    float shown = timer.sector_display_delta_seconds(sector, clock_ms);
    assert(std::isnan(delta) ? std::isnan(shown) : std::abs(shown - delta) < 0.0001f);
  };
  struct Expected { int status; float delta; };
  auto lap = [&](uint32_t start, uint32_t s1, uint32_t s2, uint32_t s3,
                 std::array<Expected, 3> wanted) {
    const uint32_t end = start + s1 + s2 + s3;
    point(45.0013, 9.0005, start + s1);
    check(0, wanted[0].status, wanted[0].delta);
    point(45.0023, 9.0005, start + s1 + s2);
    check(1, wanted[1].status, wanted[1].delta);
    point(45.0023, 9.0020, end - 120);
    point(44.9997, 9.0020, end - 80);
    point(44.9997, 9.0005, end - 40);
    point(45.0003, 9.0005, end);
    check(2, wanted[2].status, wanted[2].delta);
    assert(timer.last_lap_ms() == s1 + s2 + s3);
    return end;
  };

  point(44.9997, 9.0005, 960);
  point(45.0003, 9.0005, 1000);
  uint32_t start = lap(1000, 3000, 4000, 5000, {{{0, NAN}, {0, NAN}, {0, NAN}}});
  start = lap(start, 2000, 6000, 6000, {{{1, -1.0f}, {2, 2.0f}, {2, 1.0f}}});
  // Previous-lap comparison can disagree with the sign shown against Best Lap.
  start = lap(start, 2500, 5000, 5000, {{{2, -0.5f}, {3, 1.0f}, {0, 0.0f}}});
  // Equal to previous on S1/S2, independent best on the finish-line sector.
  lap(start, 2500, 5000, 4000, {{{0, -0.5f}, {0, 1.0f}, {1, -1.0f}}});
  assert(timer.best_lap_ms() == 11500);

  // Miss S2. The interval from S1 to finish must not be colored or
  // become a historical S2 result. The next lap has no valid previous lap.
  start = clock_ms;
  point(45.0013, 9.0005, start + 3000);
  point(45.0013, 9.0020, start + 10000);
  point(44.9997, 9.0020, start + 11000);
  point(44.9997, 9.0005, start + 11960);
  point(45.0003, 9.0005, start + 12000);
  assert(timer.sector_display_status(1, clock_ms) == 0);
  lap(clock_ms, 2600, 4500, 3500, {{{0, 0.1f}, {0, -0.5f}, {1, -0.5f}}});
  timer.reset();
  for (size_t i = 0; i < 3; ++i) check(i, 0, NAN);
}
'''
    )
    executable = Path(work) / "sectors"
    subprocess.run(
        ["g++", "-std=c++17", "-I", FIRMWARE, source, "-o", executable], check=True
    )
    subprocess.run([executable], check=True)
