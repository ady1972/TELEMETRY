#include "goats_osptek.h"
#include "esphome/core/hal.h"
#include "esphome/core/log.h"
#include <algorithm>

namespace esphome::goats_osptek {

static constexpr auto TAG = "goats_osptek";

// ST7305 command sequence and packing adapted from the Osptek ESP32-S3 demo.
// Osptek, CC BY 4.0. See the project README for the source revision.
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
  this->command_(0xD6, {0x13, 0x02});
  this->command_(0xD1, {0x01});
  this->command_(0xC0, {0x12, 0x0A});
  this->command_(0xC1, {0x73, 0x3E, 0x3C, 0x3C});
  this->command_(0xC2, {0x00, 0x21, 0x23, 0x23});
  this->command_(0xC4, {0x32, 0x5C, 0x5A, 0x5A});
  this->command_(0xC5, {0x32, 0x35, 0x37, 0x37});
  this->command_(0xD8, {0x80, 0xE9});
  this->command_(0xB2, {0x12});
  this->command_(0xB3, {0xE5, 0xF6, 0x17, 0x77, 0x77, 0x77, 0x77, 0x77, 0x77, 0x71});
  this->command_(0xB4, {0x05, 0x46, 0x77, 0x77, 0x77, 0x77, 0x76, 0x45});
  this->command_(0x62, {0x32, 0x03, 0x1F});
  this->command_(0xB7, {0x13});
  this->command_(0xB0, {0x64});
  this->command_(0x11);
  delay(120);
  this->command_(0xC9, {0x00});
  this->command_(0x36, {0x48});
  this->command_(0x3A, {0x11});
  this->command_(0xB9, {0x20});
  this->command_(0xB8, {0x29});
  this->command_(0x2A, {0x12, 0x2A});
  this->command_(0x2B, {0x00, 0xC7});
  this->command_(0x35, {0x00});
  this->command_(0xD0, {0xFF});
  this->command_(0x38);
  this->command_(0x29);
  this->command_(0x20);
  this->command_(0xBB, {0x4F});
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
  reset_->digital_write(true);
  delay(10);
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
    // Default landscape transform from Osptek: swap axes and mirror Y.
    touch_.x = std::min<int>(touch_.raw_y, WIDTH - 1);
    touch_.y = HEIGHT - 1 - std::min<int>(touch_.raw_x, HEIGHT - 1);
  }

  if (down && !touch_.down) {
    ++touch_.presses;
    touch_.tap = true;
    touch_.tap_x = touch_.x;
    touch_.tap_y = touch_.y;
    ESP_LOGI(TAG, "Touch premuto: raw %u,%u, LCD %d,%d",
             touch_.raw_x, touch_.raw_y, touch_.x, touch_.y);
  } else if (!down && touch_.down) {
    ++touch_.releases;
    ESP_LOGI(TAG, "Touch rilasciato");
  }
  touch_.down = down;
}

void OsptekPanel::draw_absolute_pixel_internal(int x, int y, Color color) {
  if (x < 0 || x >= WIDTH || y < 0 || y >= HEIGHT)
    return;

  const int inverted_y = HEIGHT - 1 - y;
  const int index = (x / 2) * (HEIGHT / 4) + inverted_y / 4;
  const uint8_t mask = 0x80 >> (2 * (inverted_y % 4) + x % 2);
  if (color.is_on())
    pixels_[index] |= mask;
  else
    pixels_[index] &= ~mask;
}

void OsptekPanel::update() {
  this->do_update_();
  if (!first_frame_ && pixels_ == sent_)
    return;

  this->command_(0x2A, {0x12, 0x2A});
  this->command_(0x2B, {0x00, 0xC7});
  this->command_(0x2C);
  dc_->digital_write(true);
  this->enable();
  this->write_array(pixels_);
  this->disable();
  sent_ = pixels_;
  first_frame_ = false;
}

}  // namespace esphome::goats_osptek
