#define GOATS_DIAG_HOST
#include "goats_replay_usb.h"
#include "goats_track_types.h"
#include <cassert>
#include <cmath>
#include <fstream>
#include <iterator>
#include <iostream>
#include <vector>

uint32_t fake_ms=0;
uint32_t millis(){return fake_ms;}
#include "goats_laptimer.h"

static uint32_t u32(const uint8_t *p){
  return uint32_t(p[0]) | uint32_t(p[1])<<8 | uint32_t(p[2])<<16 | uint32_t(p[3])<<24;
}

int main(int argc,char **argv){
  assert(argc==2);
  std::ifstream input(argv[1],std::ios::binary);
  std::vector<uint8_t> data((std::istreambuf_iterator<char>(input)),{});
  using namespace goats_replay_usb;
  assert(data.size()==851200 && valid_stream(data.data(),data.size()));
  data[15]^=1;
  assert(!valid_stream(data.data(),data.size()));
  data[15]^=1;
  assert(!valid_stream(data.data(),data.size()-1));

  Replay player;
  player.data=data.data();
  player.size=data.size();
  player.state=State::READY;
  assert(!player.start(0));
  player.allow_start=true;
  assert(player.start(0));
  uint8_t frame[FRAME_BYTES];
  assert(!player.read(player.start_us-1,frame));

  GoatsTrackUsb track;
  track.name="TAURUS";
  track.start_lat=45.075564382764426;
  track.start_lon=7.5576549768447885;
  track.finish_lat=45.075537865285504;
  track.finish_lon=7.557950019836426;
  track.sectors={
    {"S1",45.07435403672557,7.557274103164673,45.07411916222386,7.557284832000733},
    {"S2",45.07625572697956,7.556984424591065,45.076248150649946,7.5573062896728525}
  };
  using namespace goats_timing_diag;
  static Record memory[CAPACITY];
  attach(memory);
  GoatsLaptimerEngine timing;
  std::vector<Record> precision_records;
  for(size_t i=0;i<data.size()/FRAME_BYTES;++i){
    const auto at=player.start_us+i*PERIOD_US;
    for(auto &byte:frame)assert(player.read(at,&byte));
    assert(!player.read(at,frame));
    auto *p=frame+6;
    fake_ms=at/1000;host_us=at;
    raw_pvt(p,92,true,frame[98],frame[99]);
    consume(frame_id,fake_ms,u32(p),5,0,p[23]);
    timing.update(&track,(p[21]&1) && p[20]>=3 && p[23]>=4,
                  int32_t(u32(p+28))*1e-7,int32_t(u32(p+24))*1e-7,
                  int32_t(u32(p+60))*0.0036f,fake_ms,u32(p));
    while(const auto *record=front()){
      if(record->bytes[4]==PRECISION)precision_records.push_back(*record);
      pop();
    }
  }
  assert(player.state==State::DONE && player.finish_pending && player.max_late_us==0);
  assert(!player.start(500000000) && counts.dropped==0);
  constexpr double expected[][2]={
    {53680,53672.680967414}, {52680,52694.835632006},
    {49400,49414.449511178}, {59720,59692.518433686},
    {61200,61222.620750588}, {46240,46240.979685044}
  };
  size_t lap=0;
  for(const auto &record:precision_records){
    const auto *p=record.bytes+24;
    if(p[2]==COMPLETE_LAP){
      double b,c;
      std::memcpy(&b,p+32,8);std::memcpy(&c,p+40,8);
      assert(lap<6 && std::abs(b-expected[lap][0])<0.001 && std::abs(c-expected[lap][1])<0.001);
      std::cout << lap+1 << ',' << u32(p+12) << ',' << std::hexfloat << b << ',' << c << '\n';
      ++lap;
    }
  }
  assert(lap==6);
}
