#pragma once
// GOATS MG902 TEST25 -- USB Mass Storage with deliberate double confirmation.
// The mode transition uses a reboot so native USB Serial/JTAG is never
// initialized concurrently with the ESP32-S3 USB-OTG/TinyUSB controller.
#include "nvs.h"
#include "goats_sd_storage.h"
#include "esp_system.h"
#include "esp_err.h"
#include "osptek_sdspi.h"
#include "sdmmc_cmd.h"
#include "tinyusb.h"
#include "tinyusb_default_config.h"
#include "tinyusb_msc.h"

namespace goats_usb_msc {
inline bool &active(){static bool a=false;return a;}
inline bool &failed(){static bool a=false;return a;}
inline const char *key_space(){return "goats_usb";}
inline bool take_boot_request(){
  nvs_handle_t h;
  if(nvs_open(key_space(),NVS_READWRITE,&h)!=ESP_OK)return false;
  uint8_t flag=0;
  (void)nvs_get_u8(h,"msc_next",&flag);
  // Clear the flag before attempting MSC: a restart always recovers normal mode.
  (void)nvs_erase_key(h,"msc_next");
  (void)nvs_commit(h);
  nvs_close(h);
  return flag==1;
}
inline bool request_reboot(){
  if (!goats_sd_storage::enabled) return false;
  // Caller checks that no kart session is active; do not touch live files.
  nvs_handle_t h;
  if(nvs_open(key_space(),NVS_READWRITE,&h)!=ESP_OK)return false;
  esp_err_t e=nvs_set_u8(h,"msc_next",1);
  if(e==ESP_OK)e=nvs_commit(h);
  nvs_close(h);
  if(e!=ESP_OK)return false;
  esp_restart();
  return true;
}
inline bool start_sdspi(){
  auto host=osptek_sdspi::host_config();
  const auto device=osptek_sdspi::device_config();
  esp_err_t e=osptek_sdspi::init_bus();
  if(e!=ESP_OK){ESP_LOGE("GOATS_MSC","SPI3 init %s",esp_err_to_name(e));return false;}

  sdspi_dev_handle_t handle{};
  e=sdspi_host_init_device(&device,&handle);
  if(e!=ESP_OK){
    (void)spi_bus_free(osptek_sdspi::BUS);
    ESP_LOGE("GOATS_MSC","SDSPI device %s",esp_err_to_name(e));
    return false;
  }
  const auto release_card=[handle]{
    (void)sdspi_host_remove_device(handle);
    (void)spi_bus_free(osptek_sdspi::BUS);
  };
  host.slot=handle;
  static sdmmc_card_t card{};
  e=sdmmc_card_init(&host,&card);
  if(e!=ESP_OK){release_card();ESP_LOGE("GOATS_MSC","Card init %s",esp_err_to_name(e));return false;}

  tinyusb_msc_storage_handle_t storage{};
  tinyusb_msc_storage_config_t cfg{};
  cfg.medium.card=&card;
  cfg.fat_fs.do_not_format=true;
  cfg.mount_point=TINYUSB_MSC_STORAGE_MOUNT_USB;
  e=tinyusb_msc_new_storage_sdmmc(&cfg,&storage);
  if(e!=ESP_OK){release_card();ESP_LOGE("GOATS_MSC","MSC storage %s",esp_err_to_name(e));return false;}
  const tinyusb_config_t tusb_cfg=TINYUSB_DEFAULT_CONFIG();
  e=tinyusb_driver_install(&tusb_cfg);
  if(e!=ESP_OK){
    if(tinyusb_msc_delete_storage(storage)==ESP_OK)release_card();
    ESP_LOGE("GOATS_MSC","TinyUSB %s",esp_err_to_name(e));
    return false;
  }
  ESP_LOGI("GOATS_MSC","USB Mass Storage SDSPI started. Eject in Windows then restart laptimer.");
  return true;
}
inline bool boot_if_requested(){
  if(!take_boot_request() || !goats_sd_storage::enabled)return false;
  active()=true;
  failed()=!start_sdspi();
  return true;
}
}
