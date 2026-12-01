#pragma once
#include <cstdint>
#include <cstring>
namespace goats_dirty {
// ST7306: 50 addressable columns of 3 bytes, 200 rows (6x2 physical pixels).
// Never split a controller column; one transfer is bounded to 2400 bytes.
struct Window {unsigned x0,x1,y0,y1;};
inline bool next(const uint8_t *frame,const uint8_t *sent,bool valid,
                 unsigned &row,Window &out) {
 auto bounds=[&](unsigned y,unsigned &lo,unsigned &hi) {
  lo=0;hi=50;
  if(!valid)return true;
  const unsigned base=y*150;
  while(lo<50 && !std::memcmp(frame+base+lo*3,sent+base+lo*3,3))++lo;
  if(lo==50)return false;
  while(hi>lo && !std::memcmp(frame+base+(hi-1)*3,sent+base+(hi-1)*3,3))--hi;
  return true;
 };
 unsigned lo=0,hi=0;
 while(row<200 && !bounds(row,lo,hi))++row;
 if(row==200)return false;
 out={lo,hi,row,row+1};
 while(out.y1<200 && out.y1-out.y0<16) {
  unsigned a,b;if(!bounds(out.y1,a,b)||a!=lo||b!=hi)break;
  ++out.y1;
 }
 row=out.y1;return true;
}
}
