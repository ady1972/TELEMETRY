#pragma once

#include <cstddef>
#include <cstdint>

namespace goats_pitwall {
inline constexpr int16_t missing=INT16_MIN;
struct State {
  uint16_t position=0;
  int16_t ahead=missing, behind=missing, leader=missing;
};

inline uint16_t read_u16(const uint8_t *bytes){
  return bytes[0] | (uint16_t(bytes[1])<<8);
}

inline bool decode(const uint8_t *data,size_t size,State &result){
  if((size!=8 && size!=10) || data[0]!=(size==8?1:2) || data[1]>1)return false;
  State state{};
  if(data[1]){
    state.position=read_u16(data+2);
    if(!state.position)return false;
    state.ahead=static_cast<int16_t>(read_u16(data+4));
    state.behind=static_cast<int16_t>(read_u16(data+6));
    if(state.position==1)state.leader=0;
    else if(size==10)state.leader=static_cast<int16_t>(read_u16(data+8));
  }
  result=state;
  return true;
}
}
