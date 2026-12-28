#pragma once
#include "goats_timing_diag.h"
#ifndef GOATS_DIAG_HOST
#include "goats_sd_storage.h"
#include "esp_heap_caps.h"
#endif
#include <cstdio>

namespace goats_timing_diag_sd {
inline FIL file{};
inline bool opened=false,stopped=false,failed=false;
inline uint32_t last_sync=0,last_stats=0,bytes_written=0,next_name=0;
inline char filename[48]="";
inline const char *state="ATTESA SD";
inline constexpr uint32_t MAX_BYTES=32U*1024U*1024U;
inline constexpr unsigned BATCH=32, NORMAL_BATCH=16;
inline uint8_t batch[BATCH*goats_timing_diag::RECORD_SIZE]{};
inline void close();
inline void setup(){
  auto *memory=static_cast<goats_timing_diag::Record *>(heap_caps_calloc(
      goats_timing_diag::CAPACITY,sizeof(goats_timing_diag::Record),MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT));
  // No fallback into scarce internal RAM: ordinary timing remains usable.
  goats_timing_diag::attach(memory, true);
  if(!memory){failed=true;state="ERRORE RAM";}
  goats_timing_diag::close_storage=close;
}
inline bool write_batch(uint32_t limit=MAX_BYTES-goats_timing_diag::RECORD_SIZE){
  using namespace goats_timing_diag;
  const size_t quota=used>=STATE_LIMIT ? BATCH : NORMAL_BATCH;
  const unsigned n=std::min({quota,used,size_t((limit-bytes_written)/RECORD_SIZE)});
  if(!n)return true;
  for(unsigned i=0;i<n;++i)std::memcpy(batch+i*RECORD_SIZE,ring[(rd+i)%CAPACITY].bytes,RECORD_SIZE);
  UINT written=0;const uint64_t at=now_us();
  const FRESULT result=f_write(&file,batch,n*RECORD_SIZE,&written);
  counts.write_max_us=std::max(counts.write_max_us,static_cast<uint32_t>(now_us()-at));
  bytes_written+=written;
  if(result!=FR_OK || written!=n*RECORD_SIZE){failed=true;state="ERRORE SD";return false;}
  for(unsigned i=0;i<n;++i)pop();return true;
}
inline bool sync(){
  const uint64_t at=goats_timing_diag::now_us();const FRESULT result=f_sync(&file);
  goats_timing_diag::counts.sync_max_us=std::max(goats_timing_diag::counts.sync_max_us,
      static_cast<uint32_t>(goats_timing_diag::now_us()-at));
  if(result!=FR_OK){failed=true;state="ERRORE SYNC";return false;}return true;
}
inline bool close_file(){
  if(!opened)return true;
  opened=false;
  if(f_close(&file)==FR_OK)return true;
  failed=true;state="ERRORE CLOSE";return false;
}
inline bool open_file(){
  if(next_name>=1000000U){failed=true;state="NOMI ESAURITI";return false;}
  std::snprintf(filename,sizeof(filename),"0:/GOATS/DIAG/D%06lu.BIN",static_cast<unsigned long>(next_name++));
  const FRESULT result=f_open(&file,filename,FA_WRITE|FA_CREATE_NEW);
  if(result==FR_EXIST)return false;
  if(result!=FR_OK){failed=true;state="ERRORE OPEN";return false;}
  opened=true;bytes_written=0;last_sync=millis();state="LOG SD";
  return true;
}
inline bool rotate(){
  if(bytes_written < MAX_BYTES-goats_timing_diag::RECORD_SIZE)return true;
  return sync() && close_file() && open_file();
}
inline void close(){
  using namespace goats_timing_diag;
  if(stopped)return;
  if(opened && !failed){
    while(used && !failed){
      if(!rotate()){failed=true;state="ERRORE ROTAZIONE";break;}
      if(!write_batch())break;
    }
    if(!failed){stats(END,1,bytes_written);write_batch(MAX_BYTES);if(!failed)sync();}
  }
  accepting=false;
  close_file();
  stopped=true;if(!failed)state="CHIUSO";
}
inline void tick(){
  using namespace goats_timing_diag;
  if(stopped || failed)return;
  if(!goats_sd_storage::ready() || !goats_sd_storage::writable()){
    if(accepting){failed=true;state="SD NON SCRIVIBILE";close();}
    return;
  }
  if(!opened){
    if(!accepting){
      const FRESULT dir=f_mkdir("0:/GOATS/DIAG");
      if(dir!=FR_OK && dir!=FR_EXIST){failed=true;state="ERRORE DIR";return;}
    }
    if(!open_file()){if(failed)close();return;}
    if(!accepting){
      start();
      if(!write_batch() || !sync()){close();return;}
      last_stats=millis();
    }
  }
  const uint32_t now=millis();
  if(uint32_t(now-last_stats)>=1000){stats();last_stats=now;}
  if(used && !rotate()){if(failed)close();return;}
  if(!write_batch()){close();return;}
  if(uint32_t(now-last_sync)>=5000){last_sync=now;if(!sync())close();}
}
} // namespace goats_timing_diag_sd
