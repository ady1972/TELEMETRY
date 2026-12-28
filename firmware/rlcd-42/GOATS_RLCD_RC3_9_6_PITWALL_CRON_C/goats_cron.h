#pragma once

#include <cmath>
#include <cstdint>
#include <limits>

namespace goats_cron {

inline constexpr double missing = std::numeric_limits<double>::quiet_NaN();

struct Times {
  double b = missing;
  double c = missing;
  double get(bool interpolated) const { return interpolated ? c : b; }
};

struct Sample {
  double lat = 0, lon = 0;
  uint64_t time = 0;
};

// Unwrap NAV-PVT epochs independently of delivery time. A discontinuity ends
// the current time sequence. A forward gap can still supply an epoch for B.
struct Clock {
  static constexpr uint32_t week = 604800000;
  uint32_t raw = 0;
  uint64_t time = 0;
  bool have = false;

  enum Result { fresh, duplicate, restart, invalid };

  Result observe(uint32_t tow) {
    if (tow >= week) {
      have = false;
      return invalid;
    }
    if (!have) {
      have = true;
      raw = tow;
      time = tow;
      return fresh;
    }
    if (tow == raw) return duplicate;
    const uint32_t step = tow >= raw ? tow - raw : week - raw + tow;
    raw = tow;
    const bool wrapped = time % week > tow;
    const bool valid_rollover = time % week >= week - 1000 && tow < 1000 && step <= 1000;
    if ((wrapped && !valid_rollover) || step > 10000) {
      time = tow;
      return restart;
    }
    time += step;
    return fresh;
  }
};

struct LineCrossing {
  Sample before{};
  Times contact{};
  int side_before = 0;
  bool touching = false;

  Times observe(Sample point, double a_lat, double a_lon, double b_lat, double b_lon) {
    // The local affine projection used by RLCD preserves fractions and sides.
    const double dx = b_lon - a_lon, dy = b_lat - a_lat;
    const double length = dx * dx + dy * dy;
    if (length == 0) return {};
    const auto area = [&](Sample p) {
      return dx * (p.lat - a_lat) - dy * (p.lon - a_lon);
    };
    const auto inside = [&](double lat, double lon) {
      // Use the dominant axis to check the bounds along the actual line.
      const double along = std::abs(dx) >= std::abs(dy) ? (lon - a_lon) / dx : (lat - a_lat) / dy;
      return along > 0 && along < 1;
    };
    const double d = area(point);
    const double epsilon = 1e-14 * std::hypot(dx, dy);
    const int side = d > epsilon ? 1 : d < -epsilon ? -1 : 0;
    Times result{};
    if (side == 0) {
      if (side_before && !touching) {
        touching = true;
        const double dt = static_cast<double>(point.time - before.time);
        if (inside(point.lat, point.lon))
          contact = {static_cast<double>(point.time), dt <= 80 ? static_cast<double>(point.time) : missing};
      }
      return result;
    }
    if (side_before && side != side_before) {
      if (touching) {
        if (std::isfinite(contact.b)) {
          result = contact;
          if (point.time - before.time > 80) result.c = missing;
        }
      } else {
        const double d0 = area(before);
        const double fraction = d0 / (d0 - d);
        const double lat = before.lat + fraction * (point.lat - before.lat);
        const double lon = before.lon + fraction * (point.lon - before.lon);
        if (inside(lat, lon)) {
          const double dt = static_cast<double>(point.time - before.time);
          result = {static_cast<double>(point.time),
                    dt <= 80 ? static_cast<double>(before.time) + fraction * dt : missing};
        }
      }
    }
    before = point;
    side_before = side;
    contact = {};
    touching = false;
    return result;
  }
};

inline uint32_t milliseconds(double value) {
  return std::isfinite(value) && value > 0 && value <= UINT32_MAX
      ? static_cast<uint32_t>(std::llround(value)) : 0;
}
}  // namespace goats_cron
