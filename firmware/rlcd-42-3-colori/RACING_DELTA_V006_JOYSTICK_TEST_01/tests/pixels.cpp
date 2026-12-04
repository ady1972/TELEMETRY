#include <cassert>
#include <cstdint>
#include <cstring>
#include <cstdio>
#include <utility>
#include <vector>
#include <random>
#include "reference_v006_pixel_pack.h"
std::vector<std::pair<int,int>> trace;
void delay(unsigned n){trace.push_back({2,int(n)});}
class GoatsSpiDiag {
 public:
 static constexpr uint8_t BLACK=1,RED=2;
 uint8_t framebuffer_[30000];
 void pixel_(int,int,uint8_t);void pixel_old_(int,int,uint8_t);
 void controller_init_();
 void cmd_(uint8_t v){trace.push_back({0,v});}
 void data_(uint8_t v){trace.push_back({1,v});}
};
#include "actual_impl.h"
#include "expected_sequence.h"
uint8_t touch[30000];
void compare(const GoatsSpiDiag &s){
 // The V006 writes its mirrored buffer by absolute row; our full-window
 // MY=1 stream sends row 0 to RAM199, row1 to198, etc.
 for(unsigned row=0;row<200;++row)
  assert(!memcmp(s.framebuffer_+row*150,touch+(199-row)*150,150));
}
void put(GoatsSpiDiag &s,int x,int y,uint8_t c){
 s.pixel_(x,y,c);
 esphome::goats_st7306::pack_pixel(touch,399-x,y,c);
}
int main(){GoatsSpiDiag s,old;s.controller_init_();assert(trace==expected_sequence);
 for(uint8_t c=0;c<3;++c){
  memset(s.framebuffer_,0xcc,30000);memset(touch,0xcc,30000);
  for(int y=0;y<300;++y)for(int x=0;x<400;++x)put(s,x,y,c);
  compare(s);const uint8_t solid[]={0xcc,0xff,0x33};
  for(auto v:s.framebuffer_)assert(v==solid[c]);
 }
 memset(s.framebuffer_,0xcc,30000);memset(old.framebuffer_,0xcc,30000);memset(touch,0xcc,30000);
 std::mt19937 rng(17);
 for(int i=0;i<20000;++i){int x=rng()%400,y=rng()%300;uint8_t c=rng()%3;
  put(s,x,y,c);old.pixel_old_(x,y,c);
 }
 for(int y:{0,1,298,299})for(int x:{0,1,398,399}){
  const uint8_t c=uint8_t((x+y)%3);put(s,x,y,c);old.pixel_old_(x,y,c);
 }
 compare(s);
 bool mismatch=false;for(int row=0;row<200;++row)
  mismatch |= memcmp(old.framebuffer_+row*150,touch+(199-row)*150,150)!=0;
 assert(mismatch); // Omitting the XDE adaptation must not pass.
 uint8_t before[30000];memcpy(before,s.framebuffer_,30000);
 s.pixel_(-1,0,1);s.pixel_(400,0,1);s.pixel_(0,-1,1);s.pixel_(0,300,1);
 assert(!memcmp(before,s.framebuffer_,30000));
 puts("PASS: exact V006 init/attese; white/black/red solids; 20000 asymmetric pixels and corners match touch RAM under full-window MY=1; old packing rejected; bounds safe");
}
