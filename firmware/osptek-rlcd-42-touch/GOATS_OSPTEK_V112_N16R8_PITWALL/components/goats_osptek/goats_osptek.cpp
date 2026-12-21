#include "goats_osptek.h"
#include "pixel_pack.h"
#include "esphome/core/hal.h"
#include "esphome/core/log.h"
#include <algorithm>
#include <cstring>

namespace esphome::goats_osptek {

static constexpr auto TAG = "goats_osptek";

// ST7306 sequence and pixel packing follow the GOATS tricolor TEST26 driver.
void OsptekPanel::command_(uint8_t value, std::initializer_list<uint8_t> params) {
  dc_->digital_write(false);
  this->enable();
  this->SPIDevice::write_byte(value);
  this->disable();
  if (params.size() != 0) {
    dc_->digital_write(true);
    this->enable();
    this->write_array(params.begin(), params.size());
    this->disable();
  }
}

void OsptekPanel::init_lcd_() {
  this->command_(0xD6, {0x17, 0x02});
  this->command_(0xD1, {0x01});
  this->command_(0xC0, {0x08, 0x00});
  this->command_(0xC1, {0x2C, 0x2C, 0x2C, 0x2C});
  this->command_(0xC2, {0x26, 0x26, 0x26, 0x26});
  this->command_(0xC4, {0x42, 0x42, 0x42, 0x42});
  this->command_(0xC5, {0x32, 0x32, 0x32, 0x32});
  this->command_(0xB2, {0x15});  // 8 Hz LPM, as in STEP3B SMOOTH.
  this->command_(0xB3, {0xE5, 0xF6, 0x05, 0x46, 0x77, 0x77, 0x77, 0x77, 0x76, 0x45});
  this->command_(0xB4, {0x05, 0x46, 0x77, 0x77, 0x77, 0x77, 0x77, 0x76, 0x45});
  this->command_(0xB7, {0x13});
  this->command_(0xB0, {0x64});
  this->command_(0xC9, {0x00});
  this->command_(0x11);
  delay(400);
  this->command_(0x36, {0x80});
  this->command_(0x3A, {0x11});
  this->command_(0xB9, {0x20});
  this->command_(0xB8, {0x09});
  this->command_(0xD0, {0xFF});
  this->command_(0x72, {0x13});
  this->command_(0x39);
  this->command_(0x29);
  delay(200);
}

void OsptekPanel::setup() {
  this->spi_setup();
  dc_->setup();
  reset_->setup();
  touch_reset_->setup();

  touch_reset_->digital_write(true);
  reset_->digital_write(true);
  delay(10);
  touch_reset_->digital_write(false);
  reset_->digital_write(false);
  delay(20);
  touch_reset_->digital_write(true);
  delay(180);
  reset_->digital_write(true);
  this->init_lcd_();

  this->set_timeout(300, [this] {
    uint8_t id{};
    if (this->I2CDevice::read_byte(0xA3, &id)) {
      ESP_LOGI(TAG, "FT3269: chip ID 0x%02X", id);
      this->I2CDevice::write_byte(0xA5, 0x00);
    } else {
      ESP_LOGW(TAG, "FT3269: nessuna risposta a 0x38");
    }
    this->set_interval(20, [this] { this->read_touch_(); });
  });
}

void OsptekPanel::read_touch_() {
  uint8_t report[5]{};
  touch_.online = this->read_register(0x02, report, sizeof(report)) == i2c::ERROR_OK;
  if (!touch_.online)
    return;

  const uint8_t count = report[0] & 0x0F;
  const uint8_t event = report[1] >> 6;
  const bool down = count >= 1 && count <= 5 && (event == 0 || event == 2);
  if (down) {
    touch_.raw_x = ((report[1] & 0x0F) << 8) | report[2];
    touch_.raw_y = ((report[3] & 0x0F) << 8) | report[4];
    // FT3269 landscape coordinates require a 180-degree rotation from the vendor demo.
    touch_.x = WIDTH - 1 - std::min<int>(touch_.raw_y, WIDTH - 1);
    touch_.y = std::min<int>(touch_.raw_x, HEIGHT - 1);
  }

  if (down && !touch_.down) {
    ++touch_.presses;
    touch_.tap = true;
    touch_.tap_x = touch_.x;
    touch_.tap_y = touch_.y;

  } else if (!down && touch_.down) {
    ++touch_.releases;
    touch_.released_at = millis();
  }
  touch_.down = down;
}

static uint8_t palette_index(Color color) {
  const bool red = color.r > color.g && color.r > color.b;
  return red ? 2 : (color.is_on() ? 1 : 0);
}

void OsptekPanel::fill(Color color) {
  if (this->is_clipping()) {
    display::Display::fill(color);
    return;
  }
  // Uniform packed bytes for palette indices white, black and red.
  static constexpr uint8_t solid[] = {0xCC, 0xFF, 0x33};
  pixels_.fill(solid[palette_index(color)]);
}

void OsptekPanel::draw_absolute_pixel_internal(int x, int y, Color color) {
  // Compensate for horizontal mirroring in the panel’s landscape orientation.
  const int wire_x = WIDTH - 1 - x;
  goats_st7306::pack_pixel(pixels_.data(), wire_x, y, palette_index(color));
}

void OsptekPanel::update() {
  if (next_row_ < WIDTH / 2) {
    ++skipped_frames_;
    return;  // Finish sending this frame before reusing its framebuffer.
  }
  frame_at_ = micros();
  this->do_update_();
  next_row_ = 0;
  spi_loop_.start();
}

void OsptekPanel::loop() {
  if (next_row_ == WIDTH / 2)
    return;
  const uint32_t slice_at = micros();

  // The controller addresses groups of 6 × 2 physical pixels.
  constexpr int columns = HEIGHT / 6;
  constexpr int bytes_per_group = 3;
  constexpr int bytes_per_row = columns * bytes_per_group;
  while (next_row_ < WIDTH / 2 && uint32_t(micros() - slice_at) < 2000U) {
    const int row = next_row_++;
    const int row_start = row * bytes_per_row;
    int left = columns;
    int right = -1;
    for (int column = 0; column < columns; ++column) {
      const int offset = row_start + column * bytes_per_group;
      if (first_frame_ || std::memcmp(&pixels_[offset], &sent_[offset], bytes_per_group) != 0) {
        left = std::min(left, column);
        right = column;
      }
    }
    if (right < left)
      continue;

    this->command_(0x2A, {uint8_t(0x05 + left), uint8_t(0x05 + right)});
    this->command_(0x2B, {uint8_t(row), uint8_t(row)});
    this->command_(0x2C);
    const int offset = row_start + left * bytes_per_group;
    const int length = (right - left + 1) * bytes_per_group;
    dc_->digital_write(true);
    this->enable();
    this->write_array(&pixels_[offset], length);
    this->disable();
    std::memcpy(&sent_[offset], &pixels_[offset], length);
  }
  if (next_row_ == WIDTH / 2) {
    max_frame_us_ = std::max(max_frame_us_, uint32_t(micros() - frame_at_));
    spi_loop_.stop();
    first_frame_ = false;
  }
}

}  // namespace esphome::goats_osptek
