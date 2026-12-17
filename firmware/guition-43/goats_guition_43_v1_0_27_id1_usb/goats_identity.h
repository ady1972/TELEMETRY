#pragma once
#include <string>
#include <cstdio>
#include "esp_mac.h"
#include "nvs.h"

namespace goats_identity {
using std::string;
inline string factory(){
 uint8_t bytes[6];
 if(esp_efuse_mac_get_default(bytes)!=ESP_OK)return "";
 char text[13];
 snprintf(text,sizeof text,"%02X%02X%02X%02X%02X%02X",bytes[0],bytes[1],bytes[2],bytes[3],bytes[4],bytes[5]);
 return text;
}
struct Record {
 string mac=factory(), serial="-", category="-";
 bool ready=false;
 bool valid(const string& s,const string& c) const {
  return mac.size()==12 && s.size()==16 && s.compare(0,10,"GOATS-G43-")==0 &&
    s.find_first_not_of("0123456789",10)==string::npos && s!="GOATS-G43-000000" &&
    (c=="DEV"||c=="BETA"||c=="PRODUCTION");
 }
 void load(){
  ready=false; serial="-"; category="-";
  nvs_handle_t h;
  auto err=nvs_open("goats_id",NVS_READONLY,&h);
  if(err==ESP_ERR_NVS_NOT_FOUND){ready=true;return;}
  if(err!=ESP_OK)return;
  char data[64]={}; size_t n=sizeof data;
  err=nvs_get_str(h,"record",data,&n);
  nvs_close(h);
  if(err==ESP_ERR_NVS_NOT_FOUND){ready=true;return;}
  string line=data;
  if(err!=ESP_OK || line.size()<31 || line.substr(0,13)!=mac+" " || line[29]!=' ')return;
  auto s=line.substr(13,16), c=line.substr(30);
  if(valid(s,c)){serial=s;category=c;ready=true;}
 }
 string handle(const string& cmd,bool open){
  if(mac.empty()||!ready)return "GID_ERR NVS_MAC";
  if(cmd=="GID_GET")return "GID_DATA G43 "+mac+" "+serial+" "+category;
  if(!open)return "GID_ERR MENU";
  if(cmd.size()<39 || cmd.substr(0,8)!="GID_SET " || cmd.substr(8,13)!=mac+" " || cmd[37]!=' ')return "GID_ERR FORMAT";
  auto s=cmd.substr(21,16), c=cmd.substr(38);
  if(!valid(s,c))return "GID_ERR FORMAT";
  if(serial!="-"&&serial!=s)return "GID_ERR CONFLICT";
  if(serial!=s||category!=c){
   nvs_handle_t h;
   if(nvs_open("goats_id",NVS_READWRITE,&h)!=ESP_OK)return "GID_ERR NVS";
   bool ok=nvs_set_str(h,"record",cmd.substr(8).c_str())==ESP_OK && nvs_commit(h)==ESP_OK;
   nvs_close(h);
   load();
   if(!ok||!ready||serial!=s||category!=c)return "GID_ERR NVS";
  }
  return "GID_OK "+mac+" "+serial+" "+category;
 }
};
// Set immediately before consuming USB commands; the screen alone is not enough.
inline bool &write_allowed(){static bool allowed=false;return allowed;}
inline void set_write_allowed(bool allowed){write_allowed()=allowed;}
inline Record& current(){static Record r;static bool loaded=(r.load(),true);(void)loaded;return r;}
inline std::string display_text(){
 const auto &r=current();
 if(!r.ready)return "Identita: errore NVS/MAC";
 return "MAC "+r.mac+"\nS/N "+r.serial+"\nCAT "+r.category;
}
}
