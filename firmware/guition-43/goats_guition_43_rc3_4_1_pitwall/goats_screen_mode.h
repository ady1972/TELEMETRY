#pragma once
#include <cstdint>
#include "nvs.h"

namespace goats_screen_mode {
enum Mode : uint32_t { LAP_TIME, DELTA, QUALIFICA, GARA };
inline Mode current=LAP_TIME;
inline bool delta(){return current==DELTA;}
inline bool pitwall(){return current==QUALIFICA || current==GARA;}
inline const char *label(){
  switch(current){
    case DELTA: return "DELTA";
    case QUALIFICA: return "QUALIFICA";
    case GARA: return "GARA";
    default: return "LAP TIME";
  }
}
inline void load(){
  current=LAP_TIME;
  nvs_handle_t handle;
  if(nvs_open("goats_display",NVS_READWRITE,&handle)!=ESP_OK)return;
  uint32_t value=0;
  if(nvs_get_u32(handle,"screen_mode",&value)==ESP_OK && value<=GARA)
    current=static_cast<Mode>(value);
  nvs_close(handle);
}
inline bool select(Mode mode){
  if(current==mode)return true;
  nvs_handle_t handle;
  if(nvs_open("goats_display",NVS_READWRITE,&handle)!=ESP_OK)return false;
  const bool ok=nvs_set_u32(handle,"screen_mode",mode)==ESP_OK && nvs_commit(handle)==ESP_OK;
  nvs_close(handle);
  if(ok)current=mode;
  return ok;
}
inline bool advance(int direction){
  const int count=GARA+1;
  return select(static_cast<Mode>((static_cast<int>(current)+count+direction)%count));
}
}
