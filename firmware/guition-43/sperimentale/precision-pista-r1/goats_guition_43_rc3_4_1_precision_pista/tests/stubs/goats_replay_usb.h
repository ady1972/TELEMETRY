#pragma once
#include <cstddef>
#include <cstdint>

namespace goats_replay_usb {
constexpr size_t FRAME_BYTES = 100;  // UBX NAV-PVT: 6 header + 92 payload + 2 checksum.
constexpr size_t CHUNK_BYTES = 1024;
constexpr size_t MAX_BYTES = 1200000;
constexpr uint64_t PERIOD_US = 40000;

enum class State { IDLE, LOADING, READY, RUNNING, DONE };

struct Replay {
  State state = State::IDLE;
  uint8_t *data = nullptr;
  size_t size = 0, received = 0, offset = 0;
  uint32_t upload_ms = 0, expected_crc = 0, max_late_us = 0;
  uint64_t start_us = 0;
  bool allow_start = false, finish_pending = false;
  bool snapshot_ready = false, close_requested = false;

  bool start(uint64_t now) {
    if (state != State::READY || !allow_start) return false;
    state = State::RUNNING;
    start_us = now + 3000000;  // Let USB transfer activity settle before the first epoch.
    return true;
  }

  bool read(uint64_t now, uint8_t *value) {
    if (state != State::RUNNING || offset == size) return false;
    const auto deadline = start_us + (offset / FRAME_BYTES) * PERIOD_US;
    if (now < deadline) return false;
    if (offset % FRAME_BYTES == 0) {
      const auto late = static_cast<uint32_t>(now - deadline);
      if (late > max_late_us) max_late_us = late;
    }
    *value = data[offset++];
    if (offset == size) {
      state = State::DONE;
      finish_pending = true;
    }
    return true;
  }
};

inline Replay replay;

inline bool valid_stream(const uint8_t *data, size_t size) {
  if (size == 0 || size > MAX_BYTES || size % FRAME_BYTES != 0) return false;
  uint32_t previous = 0;
  for (size_t i = 0; i < size; i += FRAME_BYTES) {
    const auto *f = data + i;
    if (f[0] != 0xb5 || f[1] != 0x62 || f[2] != 1 || f[3] != 7 || f[4] != 92 || f[5] != 0)
      return false;
    uint8_t a = 0, b = 0;
    for (size_t j = 2; j < FRAME_BYTES - 2; ++j) {
      a += f[j];
      b += a;
    }
    if (a != f[98] || b != f[99]) return false;
    const uint32_t tow = uint32_t(f[6]) | (uint32_t(f[7]) << 8) |
                         (uint32_t(f[8]) << 16) | (uint32_t(f[9]) << 24);
    if (tow >= 604800000 || (i != 0 && (tow + 604800000 - previous) % 604800000 != 40))
      return false;
    previous = tow;
  }
  return true;
}
}
