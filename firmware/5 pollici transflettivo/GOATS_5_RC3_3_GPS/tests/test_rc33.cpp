#include "goats_rc33_gps.h"
#include <cassert>
#include <cstring>
#include <iostream>
using esphome::goats_rc33_gps::Rc33Gps;
using esphome::uart::UARTComponent;
using Bytes=std::vector<uint8_t>;
void put(Bytes &p,size_t off,uint32_t v,int n=4){for(int i=0;i<n;i++)p[off+i]=uint8_t(v>>(8*i));}
Bytes frame(uint8_t cls,uint8_t id,const Bytes &p){
 Bytes f={0xb5,0x62,cls,id,uint8_t(p.size()),uint8_t(p.size()>>8)};
 f.insert(f.end(),p.begin(),p.end());uint8_t a=0,b=0;
 for(size_t i=2;i<f.size();i++){a+=f[i];b+=a;}f.push_back(a);f.push_back(b);return f;
}
Bytes pvt(uint32_t tow,uint8_t type=3,bool ok=true,uint8_t used=12,int speed=27778){
 Bytes p(92);put(p,0,tow);p[20]=type;p[21]=ok;p[23]=used;
 put(p,24,124964000);put(p,28,419028000);put(p,40,620);put(p,60,uint32_t(speed));
 return frame(1,7,p);
}
void add(UARTComponent &u,const Bytes&b){u.rx.insert(u.rx.end(),b.begin(),b.end());}
int main(){
 UARTComponent u;u.baud=230400;Rc33Gps c;c.set_uart_parent(&u);
 clock_ms=1000;c.update();assert(c.status_text().find("NESSUN BYTE")==0);
 assert(c.visible_text()=="--"&&c.used_text()=="--"&&c.hdop_text()=="--"&&c.speed_text()=="--");
 add(u,{'$','G','P','G','G','A',',','0'});c.update();assert(c.status_text().find("BYTE RICEVUTI")==0);
 auto f=pvt(1000);add(u,{f.begin(),f.begin()+30});c.update();assert(!c.fresh());
 add(u,{f.begin()+30,f.end()});c.update();assert(c.fresh());
 assert(c.status_text().find("FIX VALIDO RC3.3")==0 && c.used_text()=="12"&&c.speed_text()=="100.0");
 assert(c.position_text().find("41.9028000")!=std::string::npos);
 assert(c.position_text().find("hAcc 0.62")!=std::string::npos);
 for(unsigned i=1;i<=150;i++){clock_ms+=40;add(u,pvt(1000+40*i));c.update();}
 assert(goats_diag::data().pvt_hz>=24.5 && goats_diag::data().pvt_hz<=25.5);
 assert(goats_rc33_observer::gps.gap_max==40);
 clock_ms+=40;add(u,pvt(7000));c.update();assert(goats_rc33_observer::gps.duplicates==1);
 Bytes sat(8+12*7);sat[5]=7;
 const uint8_t ids[]={0,0,2,3,6,1,1};const uint8_t cn[]={40,0,20,0,12,0,5};
 for(size_t i=0;i<7;i++){sat[8+i*12]=ids[i];sat[10+i*12]=cn[i];}
 add(u,frame(1,0x35,sat));Bytes dop(18);put(dop,12,75,2);add(u,frame(1,4,dop));c.update();
 assert(c.visible_text()=="4" && c.hdop_text()=="0.75");
 assert(c.detail_text()=="GPS 1 | GAL 1 | BDS 0 | GLO 1 | SBAS 1");
 auto broken=pvt(8000);broken.back()^=1;add(u,broken);c.update();assert(goats_diag::data().bad==1);
 add(u,pvt(9000,3,false));c.update();assert(c.speed_text()=="--" && c.position_text().find("LAT --")==0);
 add(u,pvt(9040,2,true));c.update();assert(c.status_text().find("ATTESA FIX")==0);
 add(u,pvt(9080,3,true,3));c.update();assert(c.speed_text()=="--");
 add(u,pvt(9120,3,true,12,0));c.update();assert(c.speed_text()=="0.0");
 clock_ms+=3000;c.update();assert(!c.fresh() && c.used_text()=="--" && c.speed_text()=="--");
 assert(c.visible_text()=="4");clock_ms+=2000;c.update();assert(c.visible_text()=="--"&&c.hdop_text()=="--");
 assert(c.detail_text().find("SCADUTO")!=std::string::npos);
 // The original per-poll budget remains 4096 bytes; the following update drains the rest.
 add(u,Bytes(5000,0));auto before=u.reads;c.update();assert(u.reads-before==4096);
 c.update();assert(u.reads==u.rx.size());
 clock_ms=0xfffffff0;add(u,pvt(604799960));c.update();
 clock_ms=24;add(u,pvt(0));c.update();assert(c.fresh()&&goats_rc33_observer::gps.itow==0);
 assert(u.writes.empty()&&u.bauds.empty()&&u.baud==230400);
 std::cout<<"PASS: original RC3.3 parser, fixed passive UART, fragmented UBX, fix criteria, speed, C/N0 satellite count, HDOP, expiry, budget, checksum and rollover\n";
}
