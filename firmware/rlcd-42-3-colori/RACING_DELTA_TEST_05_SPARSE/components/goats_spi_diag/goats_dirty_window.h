#pragma once
#include <cstdint>
#include <cstring>
namespace goats_dirty {
struct Window {unsigned x0,x1,y0,y1;};
// 10000 addressable 3-byte tiles; do not bridge any unchanged tile.
inline bool next(const uint8_t *frame,const uint8_t *sent,bool valid,
                 unsigned &cursor,Window &out) {
 auto dirty=[&](unsigned y,unsigned x){return !valid ||
  std::memcmp(frame+y*150+x*3,sent+y*150+x*3,3)!=0;};
 while(cursor<10000 && !dirty(cursor/50,cursor%50))++cursor;
 if(cursor==10000)return false;
 const unsigned y=cursor/50,lo=cursor%50;
 unsigned hi=lo+1;
 while(hi<50 && dirty(y,hi))++hi;
 out={lo,hi,y,y+1};cursor=y*50+hi;
 auto exact_run=[&](unsigned row){
  for(unsigned x=0;x<50;++x)
   if(dirty(row,x)!=(x>=lo&&x<hi))return false;
  return true;
 };
 // Merge vertically only if each row has exactly this run of changed tiles.
 // Already-sent tiles are clean, so no pending run can be skipped.
 if(exact_run(y)){
  while(out.y1<200 && out.y1-out.y0<16 && exact_run(out.y1))++out.y1;
  cursor=out.y1*50;
 }
 return true;
}
}
