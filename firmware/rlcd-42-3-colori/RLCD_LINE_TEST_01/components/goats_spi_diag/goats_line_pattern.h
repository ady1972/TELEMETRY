#pragma once
namespace goats_line_pattern {
// Geometry uses filled rectangles: text bold cannot alter line thickness.
template<class Canvas,class Font> void draw(Canvas &it,Font **fonts){
 using esphome::display::TextAlign;
 const auto black=esphome::display::COLOR_ON;
 const auto white=esphome::display::COLOR_OFF;
 const esphome::Color red(255,0,0);
 it.fill(white);
 it.print(200,2,fonts[1],black,TextAlign::TOP_CENTER,"LINE TEST 01 - 1/2/3/4 PX");
 for(int band=0;band<2;++band){
  const int dy=band*128;
  const auto ink=band?red:black;
  it.print(98,25+dy,fonts[0],black,TextAlign::TOP_CENTER,band?"VERT. ROSSO":"VERT. NERO");
  it.print(298,25+dy,fonts[0],black,TextAlign::TOP_CENTER,band?"ORIZ. ROSSO":"ORIZ. NERO");
  for(int n=1;n<=4;++n){
   const int x=8+(n-1)*48;
   const char *labels[]={"1px","2px","3px","4px"};
   it.print(x+20,44+dy,fonts[0],black,TextAlign::TOP_CENTER,labels[n-1]);
   // Six different x alignments: stride 7 covers all positions modulo 6.
   for(int phase=0;phase<6;++phase)it.filled_rectangle(x+3+7*phase,65+dy,n,74,ink);
   it.print(209,63+(n-1)*20+dy,fonts[0],black,TextAlign::TOP_LEFT,labels[n-1]);
   for(int phase=0;phase<3;++phase)it.filled_rectangle(241,65+(n-1)*20+6*phase+dy,151,n,ink);
  }
 }
 it.print(200,282,fonts[0],black,TextAlign::TOP_CENTER,"IMMAGINE FERMA - GPS ATTIVO");
}
}
