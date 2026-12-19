#pragma once
#include <cstdint>
#include "nvs.h"

namespace goats_screen_mode {
enum Mode : uint32_t { LAP_TIME=0, DELTA=1, QUALIFICA=2, GARA=3 };
inline Mode &mode(){static Mode value=DELTA;return value;}
inline bool delta(){return mode()==DELTA;}
inline constexpr Mode pages[]={DELTA,LAP_TIME,QUALIFICA,GARA};
inline void cycle(int direction){
 for(int i=0;i<4;i++){
   if(mode()==pages[i]){
     mode()=pages[(i+(direction>0?1:3))%4];
     return;
   }
 }
}
inline void load(){
 mode()=DELTA;
 nvs_handle_t handle;
 if(nvs_open("goats_display",NVS_READONLY,&handle)!=ESP_OK)return;
 uint32_t value=0;
 if(nvs_get_u32(handle,"screen_mode",&value)==ESP_OK && value<=GARA)
   mode()=static_cast<Mode>(value);
 nvs_close(handle);
}
inline bool select(Mode value){
 nvs_handle_t handle;
 if(nvs_open("goats_display",NVS_READWRITE,&handle)!=ESP_OK)return false;
 const bool ok=nvs_set_u32(handle,"screen_mode",value)==ESP_OK && nvs_commit(handle)==ESP_OK;
 nvs_close(handle);
 if(ok)mode()=value;
 return ok;
}
}
