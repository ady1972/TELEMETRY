#pragma once

#include "esphome/components/display/display_buffer.h"
#include "esphome/components/i2c/i2c.h"
#include "esphome/components/spi/spi.h"
#include "esphome/core/helpers.h"
#include <array>
#include <initializer_list>

namespace esphome::goats_osptek {

class OsptekPanel : public display::DisplayBuffer,
                    public spi::SPIDevice<spi::BIT_ORDER_MSB_FIRST, spi::CLOCK_POLARITY_LOW,
                                          spi::CLOCK_PHASE_LEADING, spi::DATA_RATE_4MHZ>,
                    public i2c::I2CDevice {
 public:
  static constexpr int WIDTH = 400;
  static constexpr int HEIGHT = 300;

  struct Touch {
    bool online{};
    bool down{};
    bool tap{};
    uint16_t raw_x{}, raw_y{};
    int x{}, y{};
    int tap_x{}, tap_y{};
    uint32_t presses{}, releases{}, released_at{};
  };

  void set_dc_pin(GPIOPin *pin) { dc_ = pin; }
  void set_reset_pin(GPIOPin *pin) { reset_ = pin; }
  void set_touch_reset_pin(GPIOPin *pin) { touch_reset_ = pin; }
  void setup() override;
  void update() override;
  void loop() override;
  uint32_t skipped_frames() const { return skipped_frames_; }
  uint32_t max_frame_us() const { return max_frame_us_; }
  void fill(Color color) override;
  display::DisplayType get_display_type() override { return display::DISPLAY_TYPE_COLOR; }
  Touch &touch() { return touch_; }

 protected:
  int get_width_internal() override { return WIDTH; }
  int get_height_internal() override { return HEIGHT; }
  void draw_absolute_pixel_internal(int x, int y, Color color) override;
  void command_(uint8_t value, std::initializer_list<uint8_t> params = {});
  void init_lcd_();
  void read_touch_();

  GPIOPin *dc_{}, *reset_{}, *touch_reset_{};
  std::array<uint8_t, WIDTH * HEIGHT / 4> pixels_{};
  std::array<uint8_t, WIDTH * HEIGHT / 4> sent_{};
  bool first_frame_{true};
  int next_row_{WIDTH / 2};
  HighFrequencyLoopRequester spi_loop_;
  uint32_t frame_at_{}, max_frame_us_{}, skipped_frames_{};
  Touch touch_;
};

}  // namespace esphome::goats_osptek
