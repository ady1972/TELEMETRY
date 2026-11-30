#pragma once

#include "m9n_passive.h"
#include "driver/sdmmc_host.h"
#include "esp_vfs_fat.h"

namespace goats_b {
// The bench target only measures reception. There is no timing engine.
inline void on_pvt(const uint8_t *, uint16_t) {}
}

namespace osptek_banco {

inline const char *sd_status = "SD: NON PROVATA";

inline void check_sd() {
  sdmmc_host_t host = SDMMC_HOST_DEFAULT();
  host.max_freq_khz = SDMMC_FREQ_DEFAULT;
  sdmmc_slot_config_t slot = SDMMC_SLOT_CONFIG_DEFAULT();
  slot.width = 1;
  slot.clk = GPIO_NUM_38;
  slot.cmd = GPIO_NUM_21;
  slot.d0 = GPIO_NUM_39;
  slot.d1 = GPIO_NUM_NC;
  slot.d2 = GPIO_NUM_NC;
  slot.d3 = GPIO_NUM_NC;
  esp_vfs_fat_sdmmc_mount_config_t config{};
  config.max_files = 1;
  sdmmc_card_t *card = nullptr;
  const auto result = esp_vfs_fat_sdmmc_mount("/sdbench", &host, &slot, &config, &card);
  if (result != ESP_OK) {
    sd_status = "SD: ERRORE";
    ESP_LOGW("osptek_sd", "Mount FAT: %s", esp_err_to_name(result));
    return;
  }

  const auto unmount = esp_vfs_fat_sdcard_unmount("/sdbench", card);
  sd_status = unmount == ESP_OK ? "SD: FAT OK" : "SD: ERRORE";
  ESP_LOGI("osptek_sd", "Mount FAT OK, unmount: %s", esp_err_to_name(unmount));
}

}  // namespace osptek_banco
