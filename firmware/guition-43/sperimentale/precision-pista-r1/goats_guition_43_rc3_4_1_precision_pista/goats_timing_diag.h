#pragma once
// DIAG3 observer. Single application-task owner; no filesystem or allocation here.
#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <cstring>
#include "goats_diag_manifest.h"
#ifndef GOATS_DIAG_HOST
#include "esp_timer.h"
#endif

namespace goats_timing_diag {
constexpr size_t RECORD_SIZE = 128, PAYLOAD_SIZE = 100, CAPACITY = 2048;
constexpr size_t STATE_LIMIT=CAPACITY/4, AUX_LIMIT=CAPACITY/2, RAW_LIMIT=3*CAPACITY/4;
constexpr const char *BUILD = "PRECISION PISTA R1 - NON VALIDATO PER GARA";
constexpr const char *BASE_SHA = "832cc417aa7fcd34df5bb249a09816651a0b2e9a";
enum Type : uint16_t { START=1, PVT=2, BAD_PVT=3, QUEUE=4, CONSUME=5,
  EVENT=6, TRACK=7, SECTOR=8, RESET=9, CLEAR=10, STATS=11, END=12,
  RX_META=13, CONTINUATION=14, CONFIG=15, ENGINE_STATE=16, BUILD_INFO=17, PRECISION=18 };
enum Outcome : uint8_t { SPLIT=1, START_LAP=2, COMPLETE_LAP=3, SHORT_LAP=4 };
struct Record { uint8_t bytes[RECORD_SIZE]{}; };
struct Counters {
  uint32_t attempted=0, dropped=0, frames=0, high_water=0;
  uint32_t written=0, write_max_us=0, sync_max_us=0, observer_max_us=0;
  uint32_t parser_max_us=0, storage_max_us=0;
  uint32_t shed_state=0, shed_aux=0, shed_raw_frames=0;
};
inline Counters counts;
inline Record *ring=nullptr;
inline size_t rd=0, used=0;
inline uint32_t frame_id=0, current_id=0, previous_id=0;
struct CrossingSample {
  uint32_t itow=0, ms=0;
  float hdop=0;
  uint8_t satellites=0, flags=0;
  bool present=false;
};
inline CrossingSample current_sample, previous_sample;
inline bool accepting=false;
inline void (*close_storage)()=nullptr;
#ifdef GOATS_DIAG_HOST
inline uint64_t host_us=0;
inline uint64_t now_us(){ return host_us; }
#else
inline uint64_t now_us(){ return static_cast<uint64_t>(esp_timer_get_time()); }
#endif
inline void u16(uint8_t *p,uint16_t v){p[0]=v;p[1]=v>>8;}
inline void u32(uint8_t *p,uint32_t v){for(unsigned i=0;i<4;++i)p[i]=v>>(8*i);}
inline void u64(uint8_t *p,uint64_t v){for(unsigned i=0;i<8;++i)p[i]=v>>(8*i);}
inline void f64(uint8_t *p,double v){uint64_t bits;static_assert(sizeof(v)==8);std::memcpy(&bits,&v,8);u64(p,bits);}
inline void f32(uint8_t *p,float v){uint32_t bits;static_assert(sizeof(v)==4);std::memcpy(&bits,&v,4);u32(p,bits);}
inline uint32_t crc32(const uint8_t *p,size_t n){
  uint32_t c=~0U;while(n--){c^=*p++;for(unsigned b=0;b<8;++b)c=(c>>1)^(0xEDB88320U&(0U-(c&1U)));}return ~c;
}
inline void emit(Type type,uint32_t source,const uint8_t *payload,size_t len){
  if(!accepting)return;
  const uint64_t started=now_us();
  const uint32_t seq=++counts.attempted;
  if(!ring || used==CAPACITY || len>PAYLOAD_SIZE){++counts.dropped;return;}
  auto &r=ring[(rd+used)%CAPACITY];std::memset(r.bytes,0,RECORD_SIZE);
  std::memcpy(r.bytes,"GTD1",4);u16(r.bytes+4,type);u16(r.bytes+6,len);
  u32(r.bytes+8,seq);u32(r.bytes+12,source);u64(r.bytes+16,started);
  if(len)std::memcpy(r.bytes+24,payload,len);
  u32(r.bytes+124,crc32(r.bytes,124));++used;
  counts.high_water=std::max(counts.high_water,static_cast<uint32_t>(used));
  counts.observer_max_us=std::max(counts.observer_max_us,static_cast<uint32_t>(now_us()-started));
}
inline const Record *front(){return used?&ring[rd]:nullptr;}
inline void pop(){if(used){rd=(rd+1)%CAPACITY;--used;++counts.written;}}
inline uint32_t storage_generation=0;
inline void start();
inline void attach(Record *memory, bool defer=false){
  ring=memory;rd=used=0;counts={};frame_id=current_id=previous_id=0;accepting=false;
  if(memory && !defer) start();
}
inline void start(){
  accepting=true;
  current_id=previous_id=0;current_sample=previous_sample={};
  ++storage_generation;
  uint8_t p[100]{};std::memcpy(p,BASE_SHA,40);std::memcpy(p+40,BUILD,std::strlen(BUILD));
  emit(START,0,p,40+std::strlen(BUILD));
  emit(BUILD_INFO,0,reinterpret_cast<const uint8_t *>(GOATS_DIAG_SOURCE_SHA256),64);
  std::memset(p,0,sizeof(p));u32(p,230400);u32(p+4,25);u32(p+8,16384);
  u32(p+12,CAPACITY);u32(p+16,RECORD_SIZE);u32(p+20,512);
  // Schema 3: baseline clock=ESP millis; parallel interpolation enabled.
  u32(p+24,3);u32(p+28,1);u32(p+32,0);emit(CONFIG,0,p,36);
}
inline void raw_pvt(const uint8_t *p,size_t len,bool checksum_ok,uint8_t ck_a,uint8_t ck_b){
  if(!accepting){frame_id=0;return;}
  ++counts.frames;frame_id=counts.frames;
  // Reserve space for the whole frame so reduced logging never leaves a known partial PVT.
  const size_t records=1+std::max(size_t(1),(len+PAYLOAD_SIZE-1)/PAYLOAD_SIZE);
  if(used+records>RAW_LIMIT){++counts.shed_raw_frames;return;}
  uint8_t meta[8]{};u16(meta,static_cast<uint16_t>(len));meta[2]=checksum_ok;
  meta[3]=ck_a;meta[4]=ck_b;emit(RX_META,frame_id,meta,8);
  size_t offset=0;
  do {
    const size_t n=std::min(PAYLOAD_SIZE,len-offset);
    emit(offset?CONTINUATION:(checksum_ok?PVT:BAD_PVT),frame_id,n?p+offset:nullptr,n);
    offset+=n;
  } while(offset<len);
}
inline void queue_result(uint8_t outcome,uint32_t ms,uint32_t itow,size_t depth){
  if(!accepting)return;
  if(used>=AUX_LIMIT){++counts.shed_aux;return;}
  uint8_t p[16]{};p[0]=outcome;u32(p+4,ms);u32(p+8,itow);u32(p+12,depth);
  emit(QUEUE,frame_id,p,16); // 0=queued, 1=consecutive duplicate, 2=full.
}
inline void consume(uint32_t source,uint32_t ms,uint32_t itow,uint8_t flags,
                    float hdop=0,uint8_t satellites=0){
  current_id=source;
  current_sample={itow,ms,hdop,satellites,flags,source!=0};
  if(!accepting)return;
  if(used>=AUX_LIMIT){++counts.shed_aux;return;}
  uint8_t p[16]{};u32(p,ms);u32(p+4,itow);p[8]=flags;
  emit(CONSUME,source,p,12); // bit0=accepts samples; bit1=free; bit2=fix.
}
inline void engine_reset(){previous_id=0;previous_sample={};emit(RESET,current_id,nullptr,0);}
inline void engine_seed(){previous_id=current_id;previous_sample=current_sample;}
inline void engine_invalid(){previous_id=0;previous_sample={};}
inline void engine_state(uint32_t ms,uint32_t itow,bool running,bool armed,bool have_previous,
                         uint16_t next_sector,uint32_t lap_start,uint32_t lap){
  if(!accepting)return;
  if(used>=STATE_LIMIT){++counts.shed_state;return;}
  uint8_t p[24]{};u32(p,ms);u32(p+4,itow);p[8]=running;p[9]=armed;p[10]=have_previous;
  u16(p+12,next_sector);u32(p+16,lap_start);u32(p+20,lap);emit(ENGINE_STATE,current_id,p,24);
}
inline void pack_crossing_sample(uint8_t *p,const CrossingSample &sample){
  u32(p,sample.itow);u32(p+4,sample.ms);f32(p+8,sample.hdop);
  p[12]=sample.satellites;p[13]=sample.flags;p[14]=sample.present;
}
inline void engine_event(uint16_t line,Outcome outcome,uint32_t ms,uint32_t elapsed,
                         uint32_t lap,double old_lat,double old_lon,double lat,double lon){
  uint8_t p[88]{};u16(p,line);p[2]=outcome;u32(p+4,ms);u32(p+8,elapsed);
  u32(p+12,lap);u32(p+16,previous_id);
  f64(p+24,old_lat);f64(p+32,old_lon);f64(p+40,lat);f64(p+48,lon);
  pack_crossing_sample(p+56,previous_sample);
  pack_crossing_sample(p+72,current_sample);
  emit(EVENT,current_id,p,sizeof(p));
}
inline void precision_event(uint16_t sector, Outcome outcome, uint32_t lap,
                            uint32_t a_sector, uint32_t a_lap, double b_sector,
                            double c_sector, double b_lap, double c_lap, uint32_t missing) {
  uint8_t p[52]{};
  u16(p,sector);p[2]=outcome;u32(p+4,lap);u32(p+8,a_sector);u32(p+12,a_lap);
  f64(p+16,b_sector);f64(p+24,c_sector);f64(p+32,b_lap);f64(p+40,c_lap);
  u32(p+48,missing);
  emit(PRECISION,current_id,p,sizeof(p));
}
inline void cleared(size_t n){uint8_t p[4];u32(p,n);emit(CLEAR,0,p,4);}
template<class T> inline void track(const T *t,uint32_t revision){
  uint8_t p[100]{};u32(p,revision);p[4]=t!=nullptr;
  if(t){p[5]=t->direction;u16(p+6,t->sectors.size());f32(p+8,t->trigger_radius_m);
    f64(p+12,t->start_lat);f64(p+20,t->start_lon);f64(p+28,t->finish_lat);f64(p+36,t->finish_lon);
    std::memcpy(p+44,t->name.data(),std::min<size_t>(55,t->name.size()));}
  emit(TRACK,0,p,100);
  if(!t)return;
  for(size_t i=0;i<t->sectors.size();++i){const auto &s=t->sectors[i];std::memset(p,0,100);
    u32(p,revision);u16(p+4,i+1);f64(p+8,s.lat1);f64(p+16,s.lon1);f64(p+24,s.lat2);f64(p+32,s.lon2);
    std::memcpy(p+40,s.name.data(),std::min<size_t>(59,s.name.size()));emit(SECTOR,0,p,100);}
}
inline void stats(Type type=STATS,uint32_t reason=0,uint32_t bytes_written=0){
  uint8_t p[68]{};u32(p,counts.attempted);u32(p+4,counts.dropped);u32(p+8,counts.frames);
  u32(p+12,used);u32(p+16,counts.high_water);u32(p+20,counts.written);
  u32(p+24,counts.write_max_us);u32(p+28,counts.sync_max_us);u32(p+32,counts.observer_max_us);
  u32(p+36,counts.parser_max_us);u32(p+40,counts.storage_max_us);u32(p+44,0xffffffffU);
  u32(p+48,reason);u32(p+52,bytes_written);
  u32(p+56,counts.shed_state);u32(p+60,counts.shed_aux);u32(p+64,counts.shed_raw_frames);
  emit(type,0,p,sizeof(p)); // UART driver error count unavailable, never report zero.
}
} // namespace goats_timing_diag
