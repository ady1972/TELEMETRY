#pragma once

#include <algorithm>
#include <initializer_list>
#include <limits>
#include "esphome/components/font/font.h"
#include "esphome/components/unicode/unicode.h"

namespace goats_pitwall_text {
using esphome::Color;
using esphome::display::Display;
using esphome::font::Font;
using esphome::font::Glyph;

struct Box { int x,y,w,h; };

template<typename Draw>
bool glyphs(const Font &font,const char *text,Draw draw){
  int cursor=0;
  while(*text){
    size_t bytes=0;
    const auto code=esphome::unicode::extract_unicode_codepoint(text,&bytes);
    if(!bytes)return false;
    const auto *glyph=font.find_glyph(code);
    if(!glyph)return false;
    draw(*glyph,cursor+glyph->offset_x,glyph->offset_y);
    cursor+=glyph->advance;
    text+=bytes;
  }
  return true;
}

inline void fit(Display &display,std::initializer_list<Font*> fonts,const char *text,
                Box box,Color ink,bool ccw=false){
  for(auto *font:fonts){
    int left=std::numeric_limits<int>::max(),top=left;
    int right=std::numeric_limits<int>::min(),bottom=right;
    if(!glyphs(*font,text,[&](const Glyph &g,int x,int y){
      if(g.width && g.height){
        left=std::min(left,x);top=std::min(top,y);
        right=std::max(right,x+g.width);bottom=std::max(bottom,y+g.height);
      }
    }) || left>=right || top>=bottom)continue;
    const int width=right-left,height=bottom-top;
    const int draw_width=ccw?height:width,draw_height=ccw?width:height;
    if(draw_width>box.w || draw_height>box.h)continue;
    const int x0=box.x+(box.w-draw_width)/2,y0=box.y+(box.h-draw_height)/2;
    if(!ccw){
      font->print(x0-left,y0-top,&display,ink,text,ink);
    }else{
      // The PitWall fonts use a continuous, MSB-first 1-bit glyph bitmap.
      glyphs(*font,text,[&](const Glyph &g,int x,int y){
        for(int gy=0;gy<g.height;++gy){
          for(int gx=0;gx<g.width;++gx){
            const int bit=gy*g.width+gx;
            if(esphome::progmem_read_byte(g.data+(bit>>3)) & (0x80>>(bit&7)))
              display.draw_pixel_at(x0+y+gy-top,y0+right-1-x-gx,ink);
          }
        }
      });
    }
    return;
  }
}
}
