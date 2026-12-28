#define GOATS_DIAG_HOST
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <limits>
#include <optional>
#include <string>
#include <vector>
#include <cassert>
#include <fstream>
#include <random>
int64_t fake_us=0;
unsigned log_lines=0;
uint32_t millis(){return static_cast<uint32_t>(fake_us/1000);}
#include "goats_timing_diag.h"
#include "goats_nav_sample_queue.h"
#include "goats_track_types.h"
namespace baseline {
#include "baseline_laptimer.h"
}
namespace diagnostic {
#include "goats_laptimer.h"
}
using namespace goats_timing_diag;
static Record memory[CAPACITY];
static void check_equal(baseline::GoatsLaptimerEngine &a,diagnostic::GoatsLaptimerEngine &b){
  assert(a.running()==b.running());assert(a.lap_number()==b.lap_number());
  assert(a.last_lap_ms()==b.last_lap_ms());assert(a.best_lap_ms()==b.best_lap_ms());
  assert(a.last_finish_ms()==b.last_finish_ms());assert(a.current_ms(millis())==b.current_ms(millis()));
  assert(a.last_timing_sector_count()==b.last_timing_sector_count());
  for(size_t i=0;i<a.last_timing_sector_count();++i)assert(a.last_timing_sector_ms(i)==b.last_timing_sector_ms(i));
}
int main(int argc,char **argv){
  assert(argc==2);attach(memory);
  // FIFO overflow: retained records never overwritten; sequence gaps expose loss.
  while(used<CAPACITY)emit(STATS,0,nullptr,0);
  const Record oldest=memory[rd];
  emit(STATS,0,nullptr,0);assert(counts.dropped==1 && used==CAPACITY);
  assert(std::memcmp(memory[rd].bytes,oldest.bytes,RECORD_SIZE)==0);pop();emit(STATS,0,nullptr,0);assert(used==CAPACITY);
  attach(memory);
  // The actual sample queue keeps its original consecutive-duplicate policy.
  frame_id=1;goats_nav_queue::push(true,45,9,36,1000,1000,1,12);
  frame_id=2;goats_nav_queue::push(true,45,9,36,1001,1000,1,12);
  goats_nav_queue::Sample q;assert(goats_nav_queue::pop(q));assert(q.ms==1000 && q.diag_seq==1);
  assert(!goats_nav_queue::pop(q));
  for(unsigned i=0;i<513;++i){frame_id=i+3;goats_nav_queue::push(true,45,9,36,2000+i*40,2000+i*40,1,12);}
  assert(goats_diag_v1021::boot.queue_overflow==1);goats_nav_queue::clear();
  // Compare real original and instrumented engines with identical inputs,
  // including invalid fix, out-of-sequence GNSS, missing split and local wrap.
  GoatsTrackUsb t;t.name="SYNTHETIC";t.start_lat=t.finish_lat=45;
  t.start_lon=8.9999;t.finish_lon=9.0001;t.direction=1;
  t.sectors.push_back({"S1",45.001,8.9999,45.001,9.0001});
  baseline::GoatsLaptimerEngine a;diagnostic::GoatsLaptimerEngine b;a.reset();b.reset();
  std::mt19937 random(431);std::uniform_real_distribution<double> y(-0.002,0.002),x(-0.0004,0.0004);
  for(unsigned i=0;i<20000;++i){
    const uint32_t time=0xffff0000U+i*40U;fake_us=int64_t(time)*1000;
    host_us=fake_us;current_id=i+1;const bool valid=i%211!=0;
    const double lat=45+y(random),lon=9+x(random);const float speed=i%71==0?0:36;
    a.update(&t,valid,lat,lon,speed,time,i%301==0?0:i*40);
    b.update(&t,valid,lat,lon,speed,time,i%301==0?0:i*40);check_equal(a,b);
    if(i%719==0){a.reset();b.reset();}
  }
  // Failed PSRAM allocation must leave the baseline algorithm usable.
  attach(nullptr);a.reset();b.reset();
  a.update(&t,true,44.9999,9,36,1000,10);b.update(&t,true,44.9999,9,36,1000,10);
  a.update(&t,true,45.0001,9,36,1040,50);b.update(&t,true,45.0001,9,36,1040,50);check_equal(a,b);
  // Produce a deterministic log to test the Python decoder on actual records.
  attach(memory);
  t.sectors.push_back({"S2",45.002,8.9999,45.002,9.0001});
  track(&t,1);a.reset();b.reset();
  std::ofstream out(argv[1],std::ios::binary);
  auto flush=[&](){
    while(const auto *r=front()){
      out.write(reinterpret_cast<const char*>(r->bytes),RECORD_SIZE);
      pop();
    }
  };
  auto point=[&](int32_t lat_e7,int32_t lon_e7,uint32_t gnss,uint32_t local){
    uint8_t p[92]{};u32(p,gnss);p[20]=3;p[21]=1;p[23]=12;
    u32(p+24,static_cast<uint32_t>(lon_e7));u32(p+28,static_cast<uint32_t>(lat_e7));u32(p+60,10000);
    fake_us=int64_t(local)*1000;host_us=fake_us;raw_pvt(p,92,true,0,0);
    queue_result(0,local,gnss,1);consume(frame_id,local,gnss,5,1.25,12);
    b.update(&t,true,lat_e7*1e-7,lon_e7*1e-7,36,local,gnss);
    flush();
  };
  point(449999900,90000000,1000,1000);point(450000300,90000000,1040,1040);
  assert(b.last_finish_ms()==1040);
  point(450015000,90000000,1080,1080);
  point(450030000,90000000,1120,1120);
  for (uint32_t t=1160;t<10000;t+=40) point(t<5000?450030000:449970000,90003000,t,t);
  point(449999900,90000000,10000,10000);point(450000100,90000000,10040,10160);
  assert(b.last_lap_ms()==9120);
  // Corrupt frame and duplicate are retained as diagnostic evidence.
  uint8_t bad[92]{};raw_pvt(bad,92,false,2,3);queue_result(1,10161,10040,0);
  uint8_t extended[250]{};u32(extended,10080);raw_pvt(extended,250,true,4,5);
  stats(END);
  flush();
  assert(out.good());
  std::puts("PASS: DIAG1/DIAG3 equivalence (20000 samples), overflow, duplicate, no RAM, binary fixture");
}
