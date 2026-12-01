#include "goats_dirty_window.h"
#include <cassert>
#include <algorithm>
#include <cstdint>
#include <cstring>
#include <cstdio>
constexpr int HIGH=1,LOW=0,DC=9,CS=10;
void digitalWrite(int,int){}
uint32_t millis(){return 100;}
uint32_t micros(){static uint32_t n=0;return ++n;}
struct FakeSPI {
 uint8_t panel[30000]{};unsigned command=0,lo=0,hi=0,top=0,bottom=0,col=0,row=0,param=0,bytes=0;
 void cmd(unsigned c){command=c;param=0;if(c==0x2c){col=lo;row=bottom-1;}}
 void data(unsigned v){
  if(command==0x2a){if(!param)lo=(v-5)*3;else hi=(v-5+1)*3;}
  else if(command==0x2b){if(!param)top=v;else bottom=v+1;}
  ++param;
 }
 void transferBytes(uint8_t *p,void*,unsigned size){
  assert(size<=2400&&lo<hi&&hi<=150&&top<bottom&&bottom<=200);
  while(size--){assert(row>=top&&row<bottom);panel[row*150+col]=*p++;++bytes;
   if(++col==hi){col=lo;--row;}}
 }
};
class GoatsSpiDiag {
 public:
 static constexpr unsigned TH=200;
 uint8_t framebuffer_[30000]{},sent_frame_[30000]{};
 uint16_t flush_row_=0;unsigned flush_tile_=0;bool sent_valid_=false;
 uint32_t frame_started_ms_=0,bytes_=0,spi_us_=0,max_us_=0,updates_=0,last_frame_ms_=0;
 struct {void stop(){}}display_loop_;
 FakeSPI spi_;
 void cmd_(uint8_t v){spi_.cmd(v);}void data_(uint8_t v){spi_.data(v);}
 void racing_flush_();
};
#include "sender_impl.h"
bool panel_matches(const GoatsSpiDiag &s){
 // Independently computed reference: one full-window MY=1 transfer.
 for(unsigned row=0;row<200;++row)
  if(memcmp(s.framebuffer_+row*150,s.spi_.panel+(199-row)*150,150))return false;
 return true;
}
int main(){
 GoatsSpiDiag s;
 auto finish=[&](){unsigned loops=0;while(s.flush_row_<200){s.racing_flush_();assert(++loops<=10001);}
  assert(s.sent_valid_&&!memcmp(s.framebuffer_,s.sent_frame_,30000)&&panel_matches(s));};
 finish();assert(s.spi_.bytes==30000);
 s.spi_.bytes=0;s.flush_row_=0;s.flush_tile_=0;finish();assert(s.spi_.bytes==0);
 for(unsigned k=0;k<1000;++k){
  unsigned offset=(k*19391)%30000;s.framebuffer_[offset]^=255;
  s.spi_.bytes=0;s.flush_row_=0;s.flush_tile_=0;finish();assert(s.spi_.bytes==3);
 }
 s.framebuffer_[80*150]^=255;s.framebuffer_[80*150+147]^=255;
 s.spi_.bytes=0;s.flush_row_=0;s.flush_tile_=0;finish();assert(s.spi_.bytes==6);
 memset(s.framebuffer_,0x55,30000);s.flush_row_=0;s.flush_tile_=0;finish();
 s.sent_valid_=false;s.flush_row_=0;s.flush_tile_=0;s.spi_.bytes=0;finish();assert(s.spi_.bytes==30000);
 puts("PASS: actual racing_flush_ RAMWR addressing and payload reconstruct panel; unchanged frame, single tile, full popup and recovery");
}
