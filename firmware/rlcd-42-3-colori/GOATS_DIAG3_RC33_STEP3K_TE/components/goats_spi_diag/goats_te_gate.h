#pragma once
#include <cstdint>
// Cooperative frame-start gate; ISR only captures edges/time.
struct GoatsTeGate {
 uint32_t armed=0,seen=0,synced=0,fallback=0;bool pending=false;
 void arm(uint32_t now,uint32_t edges){armed=now;seen=edges;pending=true;}
 bool ready(uint32_t now,uint32_t edges,uint32_t edge_at){
  if(!pending)return true;
  if(edges!=seen){seen=edges;if(uint32_t(now-edge_at)<=2000u){pending=false;++synced;return true;}}
  if(uint32_t(now-armed)>=1500000u){pending=false;++fallback;return true;}
  return false;
 }
 void cancel(){pending=false;}
};
