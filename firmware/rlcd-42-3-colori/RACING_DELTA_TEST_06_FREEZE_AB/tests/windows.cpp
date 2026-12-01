#include "goats_dirty_window.h"
#include <array>
#include <cassert>
#include <cstdio>
#include <random>
#include <algorithm>
using Buffer=std::array<uint8_t,30000>;
unsigned replay(const Buffer& frame,Buffer& panel,bool valid){
 unsigned row=0,bytes=0;goats_dirty::Window w{};
 while(goats_dirty::next(frame.data(),panel.data(),valid,row,w)){
  assert(w.x0<w.x1&&w.x1<=50&&w.y0<w.y1&&w.y1<=200);
  assert(w.y1-w.y0<=16);
  unsigned n=(w.x1-w.x0)*3;assert(n*(w.y1-w.y0)<=2400);
  for(unsigned y=w.y0;y<w.y1;++y){
   unsigned off=y*150+w.x0*3;
   if(valid)for(unsigned x=w.x0;x<w.x1;++x)assert(memcmp(frame.data()+y*150+x*3,panel.data()+y*150+x*3,3)!=0);
   std::copy_n(frame.begin()+off,n,panel.begin()+off);bytes+=n;
  }
 }
 assert(row==10000&&frame==panel);return bytes;
}
int main(){
 Buffer frame{},panel{};
 assert(replay(frame,panel,false)==30000); // initial image even when zero
 assert(replay(frame,panel,true)==0); // unchanged screen sends nothing
 for(unsigned i:{0u,2u,3u,149u,150u,29997u,29999u}){
  frame[i]^=255;assert(replay(frame,panel,true)==3); // boundary controller columns
 }
 // Local footer change: 25 controller rows, two columns -> 150 vs 30000 bytes.
 for(unsigned y=0;y<25;++y)for(unsigned x=0;x<6;++x)frame[y*150+12+x]^=85;
 assert(replay(frame,panel,true)==150);
 // Two edits far apart in the same row must not rewrite the center.
 frame[80*150]^=255;frame[80*150+147]^=255;
 assert(replay(frame,panel,true)==6);
 for(auto&v:frame)v^=255;assert(replay(frame,panel,true)==30000); // popup/inversion
 assert(replay(frame,panel,false)==30000); // invalidate/recover
 std::mt19937 rng(42);
 for(unsigned t=0;t<2000;++t){
  unsigned n=1+rng()%300;
  while(n--){auto &v=frame[rng()%frame.size()];v^=uint8_t(1+rng()%255);}
  replay(frame,panel,true);
 }
 puts("PASS: exact panel reconstruction, no-op, first frame, boundaries, local edit 150/30000 bytes, popup, invalidation, 2000 random frames; <=2400 bytes/window");
}
