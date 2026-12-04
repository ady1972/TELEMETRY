#pragma once
#include <cstdint>
namespace goats_joystick {
constexpr uint8_t UP=1,DOWN=2,LEFT=4,RIGHT=8,CENTER=16;
// Contacts to GND with INPUT_PULLUP. A held key at startup is not a press.
class Filter {
 bool begun_=false,armed_=false;uint8_t raw_=0,stable_=0;uint32_t changed_=0,repeat_=0;
 public:
 uint8_t sample(uint8_t mask,uint32_t now){
  if(!begun_){begun_=true;armed_=mask==0;raw_=stable_=mask;changed_=now;repeat_=now+450;return 0;}
  if(!armed_){if(mask)return 0;armed_=true;raw_=stable_=0;changed_=now;return 0;}
  if(mask!=raw_){raw_=mask;changed_=now;}
  if(uint32_t(now-changed_)>=35 && stable_!=raw_){
   const uint8_t pressed=raw_&uint8_t(~stable_);stable_=raw_;repeat_=now+450;
   if(stable_ && !(stable_&(stable_-1)))return pressed;
   return 0;
  }
  if(raw_==stable_ && (stable_==UP||stable_==DOWN) && int32_t(now-repeat_)>=0){
   repeat_=now+150;return stable_;
  }
  return 0;
 }
};
enum class Page:uint8_t {RACING,MENU,GPS,TRACKS,INFO};
class Ui {
 public:
 Page page=Page::RACING;int focus=0,track=0;
 bool handle(uint8_t key,bool &delta,float speed,unsigned tracks){
  if(!key || (key&(key-1)))return false;
  if(page==Page::RACING){
   if(key==LEFT){if(delta)return false;delta=true;return true;}
   if(key==RIGHT){if(!delta)return false;delta=false;return true;}
   if(key==CENTER && speed<3.0f){page=Page::MENU;focus=0;return true;}
   return false;
  }
  if(key==LEFT){page=page==Page::MENU?Page::RACING:Page::MENU;return true;}
  if(page==Page::MENU){
   if(key==UP){focus=(focus+5)%6;return true;}
   if(key==DOWN){focus=(focus+1)%6;return true;}
   if(key==CENTER||key==RIGHT){
    switch(focus){
     case 0:delta=true;page=Page::RACING;break;
     case 1:delta=false;page=Page::RACING;break;
     case 2:page=Page::GPS;break;
     case 3:track=0;page=Page::TRACKS;break;
     case 4:page=Page::INFO;break;
     default:page=Page::RACING;break;
    }return true;
   }
  }else if(page==Page::TRACKS && tracks && (key==UP||key==DOWN)){
   if(track<0||unsigned(track)>=tracks)track=0;
   track=key==UP?(track+int(tracks)-1)%int(tracks):(track+1)%int(tracks);return true;
  }else if(key==CENTER||key==RIGHT){page=Page::MENU;return true;}
  return false;
 }
};
}
