#pragma once

#include "driver/sdspi_host.h"
#include "driver/spi_master.h"

namespace osptek_sdspi {

// SPI2 belongs to the RLCD. The card owns SPI3 in Racing and USB MSC.
inline constexpr spi_host_device_t BUS = SPI3_HOST;

inline esp_err_t init_bus() {
  spi_bus_config_t config{};
  config.mosi_io_num = GPIO_NUM_36;
  config.miso_io_num = GPIO_NUM_38;
  config.sclk_io_num = GPIO_NUM_37;
  config.quadwp_io_num = -1;
  config.quadhd_io_num = -1;
  config.data4_io_num = -1;
  config.data5_io_num = -1;
  config.data6_io_num = -1;
  config.data7_io_num = -1;
  return spi_bus_initialize(BUS, &config, SPI_DMA_CH_AUTO);
}

inline sdmmc_host_t host_config() {
  sdmmc_host_t host = SDSPI_HOST_DEFAULT();
  host.slot = BUS;
  host.max_freq_khz = 10000;
  return host;
}

inline sdspi_device_config_t device_config() {
  sdspi_device_config_t device = SDSPI_DEVICE_CONFIG_DEFAULT();
  device.host_id = BUS;
  device.gpio_cs = GPIO_NUM_35;
  return device;
}

}  // namespace osptek_sdspi
