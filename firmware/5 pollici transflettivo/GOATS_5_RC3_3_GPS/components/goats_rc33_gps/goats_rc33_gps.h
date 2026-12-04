#pragma once
#include <cmath>
#include <cstdio>
#include <string>
#include "esphome/core/component.h"
#include "esphome/core/hal.h"
#include "esphome/components/uart/uart.h"
// The unmodified RC3.3 header uses the ESPHome clock from the generated YAML.
using esphome::millis;
#include "m9n_passive.h"
namespace goats_rc33_observer {
struct Snapshot {
  bool have{false}, fix_ok{false}, valid{false};
  uint8_t fix_type{0}, used{0};
  uint32_t itow{0}, count{0}, duplicates{0}, gap_max{0}, last_ms{0};
  double lat{0}, lon{0}; float hacc{0}, speed{0};
};
inline Snapshot gps;
}
namespace esphome::goats_rc33_gps {
class Rc33Gps : public PollingComponent, public uart::UARTDevice {
 public:
  void update() override { goats_diag::poll(this->parent_); }
  void dump_config() override;
  bool fresh() const;
  std::string status_text() const;
  std::string visible_text() const;
  std::string used_text() const;
  std::string hdop_text() const;
  std::string speed_text() const;
  std::string position_text() const;
  std::string transport_text() const;
  std::string age_text() const;
  std::string detail_text() const;
};
}
