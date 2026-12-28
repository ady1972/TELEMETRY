#include "goats_precision.h"
#include <cassert>
#include <cmath>

int main() {
  using namespace goats_precision;
  Clock clock;
  clock.observe(true, WEEK - 40);
  assert(clock.crossing(0.5).b == 0 && std::isnan(clock.crossing(0.5).c));
  clock.observe(true, 0);
  assert(clock.crossing(0.25).c == 10);
  assert(clock.crossing(1).c == 40);
  assert(clock.crossing(0).c == 0);
  clock.observe(true, 0);
  assert(std::isnan(clock.crossing(.5).b));
  clock.observe(true, 80);
  assert(clock.crossing(.5).missing == 1 && clock.crossing(.5).c == 80);
  clock.observe(true, 240);
  assert(clock.crossing(.5).missing == 4 && std::isnan(clock.crossing(.5).c));
  const auto before = clock.crossing(.5);
  clock.observe(false, 280);
  assert(std::isnan(clock.crossing(.5).b));
  clock.observe(true, 320);
  assert(clock.crossing(.5).domain != before.domain);
  clock.observe(true, 360);
  assert(clock.crossing(.5).c == 20);
  const auto domain = clock.domain;
  clock.observe(true, 40);
  assert(clock.domain != domain && std::isnan(clock.crossing(.5).c));
  clock.observe(true, 80);
  assert(clock.crossing(.5).c == 20);
  clock.observe(true, WEEK + 5);
  assert(std::isnan(clock.crossing(.5).b));
}
