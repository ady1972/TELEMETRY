#pragma once
#include <cmath>
#include <cstdint>
#include <limits>

namespace goats_precision {
constexpr uint32_t WEEK = 604800000;
constexpr uint32_t PERIOD = 40;
constexpr uint32_t MAX_PAIR = 80;
inline double invalid() { return std::numeric_limits<double>::quiet_NaN(); }

struct Stamp {
  double b = invalid(), c = invalid();
  uint32_t domain = 0, missing = 0;
  static double duration(double end, double start, bool same_domain) {
    return same_domain && end >= start ? end - start : invalid();
  }
};

struct Clock {
  uint32_t last = 0, domain = 0, missing = 0, step = 0;
  uint64_t elapsed = 0;
  bool seeded = false, usable = false;
  void observe(bool fix, uint32_t tow) {
    usable = false;
    step = 0;
    if (!fix || tow >= WEEK) {
      seeded = false;
      return;
    }
    if (!seeded) {
      seed(tow);
      return;
    }
    if (tow == last) return;
    const uint32_t delta = tow >= last ? tow - last : WEEK - last + tow;
    if ((tow < last && !(last >= WEEK - 1000 && tow < 1000 && delta <= 1000)) ||
        delta > 10000) {
      seed(tow);
      return;
    }
    elapsed += delta;
    if (delta >= PERIOD + PERIOD / 2) missing += (delta + PERIOD / 2) / PERIOD - 1;
    last = tow;
    step = delta;
    usable = true;
  }
  void seed(uint32_t tow) {
    last = tow;
    seeded = usable = true;
    ++domain;
    elapsed = missing = 0;
  }
  Stamp crossing(double alpha) const {
    Stamp result;
    result.domain = domain;
    result.missing = missing;
    if (usable) result.b = static_cast<double>(elapsed);
    if (usable && step && step <= MAX_PAIR && alpha >= 0 && alpha <= 1)
      result.c = result.b - (1 - alpha) * step;
    return result;
  }
};
}
