#define GOATS_RC33_STEP1_IMPL
#include "goats_rc33_step1.h"
#include "goats_step3_runtime.h"
#include "rc33_goats_postlap_ui.h"
#include <cassert>
#include <iostream>
#include <sstream>
#include <fstream>
#include <new>
using UART=esphome::uart::UARTComponent;
namespace esphome::goats_spi_diag {struct GoatsSpiDiag{UART *gps_uart_=nullptr;bool gps_configured_=true;void gps_poll_();};
ACTUAL_GPS_POLL
}
namespace st=goats_step3_store;namespace rt=goats_step3;namespace usb=goats_step3_usb;
UART uart;
static void pump(unsigned n=300){for(unsigned i=0;i<n;i++)rt::tick();}
static std::vector<uint8_t> packet(uint32_t itow,double lat,double lon,float speed,uint8_t type=3){
 std::vector<uint8_t>p(92);auto put=[&](unsigned at,uint32_t v,unsigned n=4){for(unsigned i=0;i<n;i++)p[at+i]=v>>(i*8);};
 put(0,itow);put(4,2026,2);p[6]=11;p[7]=26;p[8]=12;p[11]=3;p[20]=type;p[21]=1;p[23]=13;
 put(24,int32_t(llround(lon*1e7)));put(28,int32_t(llround(lat*1e7)));put(60,int32_t(llround(speed/.0036f)));
 return goats_m9n::frame(1,7,p);
}
static void feed(uint32_t now,double lat=44.9995,double lon=9,float speed=0,uint8_t type=3){
 clock_ms=now;const auto f=packet(now%604800000,lat,lon,speed,type);for(auto b:f)uart.rx.push_back(b);
 esphome::goats_spi_diag::GoatsSpiDiag c;c.gps_uart_=&uart;inside_pvt=true;c.gps_poll_();inside_pvt=false;
 goats_gps_diag::stability.tick(::millis());
}
static std::vector<uint8_t> transact(const std::vector<uint8_t>&bytes){usb_tx.clear();for(auto c:bytes)usb_rx.push_back(c);pump(2000);auto out=usb_tx;usb_tx.clear();return out;}
static std::string command(const std::string&s){auto v=transact(std::vector<uint8_t>(s.begin(),s.end()));return {v.begin(),v.end()};}
template<class T>void put(std::vector<uint8_t>&v,const T&x){auto*p=(const uint8_t*)&x;v.insert(v.end(),p,p+sizeof(x));}
static std::vector<uint8_t> catalog(){
 std::vector<uint8_t>v={'G','T','C','3',1,0,2,0};
 for(int k=0;k<2;k++){
  std::string name=k?"OTHER":"TEST";put(v,uint8_t(name.size()));v.insert(v.end(),name.begin(),name.end());
  put(v,45.0+k);put(v,8.9999+k);put(v,45.0+k);put(v,9.0001+k);put(v,20.f);put(v,uint8_t(0));put(v,uint8_t(0));
 }return v;
}
static void upload(const std::vector<uint8_t>&data,bool good=true){
 char c[80];snprintf(c,sizeof(c),"GTRK_BEGIN %u %08lX\n",(unsigned)data.size(),(unsigned long)(goats_b::crc32(data.data(),data.size())+(good?0:1)));
 assert(command(c)=="GTRK_READY\n");const auto reply=transact(data);
 std::string r(reply.begin(),reply.end());assert(r==(good?"GTRK_OK 2\n":"GTRK_ERR CRC\n"));
}
static void init(){goats_tracks::load();goats_rc33_step1::attach();rt::start();pump();assert(st::state().ready&&usb_installs>=1&&uart.writes==0);}
static void reboot_store(){new(&st::state())st::State();st::init();pump(2000);}
static std::string read_csv(uint32_t id){st::Reader reader;assert(reader.open(id));std::string out;uint8_t bytes[137];for(;;){size_t n=reader.read(bytes,sizeof(bytes));if(!n)break;out.append((const char*)bytes,n);}assert(!reader.error&&out.size()==st::file_size(*st::find(id)));return out;}
static uint32_t bits(float v){uint32_t n;memcpy(&n,&v,4);return n;}
static void seed(){
 auto&v=goats_b::state().tracks;v.clear();
 for(int i=0;i<50;i++){
  goats_b::Track t;t.name="T"+std::to_string(i);t.a=t.c=45+i*.002;t.b=8.9999;t.d=9.0001;t.radius=20;
  t.sectors.push_back({"S1",t.a+.0005,8.9999,t.a+.0005,9.0001});v.push_back(t);
 }
}
static void snapshot(uint32_t now){
 const auto&b=goats_b::state();
 std::cout<<b.pvt_samples<<','<<b.active_track<<','<<b.auto_candidate<<','<<unsigned(b.auto_hits)<<','<<b.running<<','<<b.laps<<','<<b.last_lap<<','<<b.best_lap<<','<<b.last_cross<<',';
 std::cout<<goats_laptimer_running()<<','<<goats_laptimer_current_ms(now)<<','<<goats_laptimer_display_current_ms(now)<<','<<goats_laptimer_lap_number()<<','<<goats_laptimer_last_lap_ms()<<','<<goats_laptimer_best_lap_ms()<<','<<goats_laptimer_last_finish_ms()<<',';
 std::cout<<bits(goats_laptimer_live_delta_seconds())<<','<<bits(goats_laptimer_display_delta_seconds(now))<<','<<bits(goats_laptimer_display_speed_delta_kmh(now))<<',';
 std::cout<<goats_laptimer_race_pace_ms()<<','<<goats_laptimer_race_pace_lap_count()<<','<<bits(goats_laptimer_race_average_speed_kmh())<<','<<bits(goats_laptimer_last_lap_average_speed_kmh())<<',';
 std::cout<<bits(goats_laptimer_post_lap_best_delta_seconds())<<','<<bits(goats_laptimer_post_lap_pace_delta_seconds())<<','<<bits(goats_laptimer_post_lap_speed_delta_kmh())<<',';
 for(unsigned k=0;k<3;k++)std::cout<<goats_laptimer_sector_status(k)<<','<<bits(goats_laptimer_sector_display_delta_seconds(k,now))<<','<<goats_laptimer_sector_display_status(k,now)<<','<<goats_laptimer_last_timing_sector_ms(k)<<',';
 std::cout<<goats_laptimer_last_text()<<','<<goats_laptimer_best_text()<<','<<goats_ui::best_time_ms()<<','<<goats_ui::best_until()<<','<<goats_ui::show_until()<<',';
 std::cout<<st::state().active<<','<<st::state().recording<<','<<st::state().queued<<','<<st::state().dropped<<'\n';
}

int main(int argc,char**argv){
 (void)argc;(void)argv;
 GoatsTrackUsb t;t.name="TEST";t.start_lat=t.finish_lat=45;t.start_lon=9.00005;t.finish_lon=9.00015;t.trigger_radius_m=20;
 t.sectors.push_back({"S1",45.0005,8.999,45.0005,9.001});t.sectors.push_back({"S2",44.9995,8.999,44.9995,9.001});
 goats_tracks::tracks.push_back(t);goats_rc33_step1::attach();rt::start();pump();
 uint32_t now=1000;
 auto run=[&](){
  for(unsigned i=0;i<4200;i++,now+=40){
   const double phase=(double(i)+.13)*6.283185307179586/1200.;
   const unsigned writes=flash_writes;
   feed(now,45+.001*std::sin(phase),9+.0001*std::cos(phase),float(50+10*std::sin(phase)));
   assert(flash_writes==writes);goats_ui::capture(now);pump(1);
  }
  assert(st::state().active&&goats_laptimer_lap_number()>=3);
  const auto id=st::state().active;
  now+=60001;feed(now,45,9.0001,0);goats_ui::capture(now);pump();
  assert(st::idle()&&!goats_session_ctl::paused()&&!goats_laptimer_running());
  return id;
 };
 const auto first=run();assert(st::find(first)&&st::find(first)->points>=2);
 auto csv=read_csv(first);assert(csv.find("lap_ms,s1_ms,s2_ms,s3_ms,delta_s,best_lap_ms,max_speed_kmh")!=std::string::npos);
 assert(csv.find("latitude")==std::string::npos&&csv.find("TEST")!=std::string::npos);
 assert(command("GSD_LIST\n").find("GSD_ITEM")!=std::string::npos);
 const auto second=run();assert(second!=first&&st::find(second)->points>=2);
 assert(read_csv(first)==csv);reboot_store();assert(read_csv(first)==csv);

 if(argc==2&&std::string(argv[1])=="--server"){
  std::string line;while(std::getline(std::cin,line)){auto reply=command(line+"\n");std::cout<<reply;std::cout.flush();}return 0;
 }
 // No point records: the new sessions contain only metadata and complete lap pairs.
 for(unsigned at=0;at<st::state().next;at+=32){st::Record rec;assert(st::read_record(at,rec));assert(rec.kind!=st::POINT);}
 // Torn lap tail is ignored on reboot: only LAP_B commits a row.
 assert(st::begin("TORN",goats_clock::latest,now,2));st::tick();const auto torn=st::state().active;assert(torn);
 st::LapA a{1,60000,20000,20000,20000,60000};assert(st::enqueue(st::record(st::LAP_A,&a,24)));st::tick();
 reboot_store();assert(st::find(torn)->points==0);

 st::Session quoted;quoted.header.year=2026;quoted.header.month=11;quoted.header.day=26;snprintf(quoted.track,sizeof(quoted.track),"A,\"B\"");
 st::LapB details{};details.delta=-1.234f;details.vmax=123.45f;char line[384];st::summary_line(quoted,a,details,line,sizeof(line));
 assert(std::string(line).find("\"A,\"\"B\"\"\"")!=std::string::npos&&std::string(line).find("-1.234")!=std::string::npos);
 // Legacy trace files remain readable, but the runtime never creates new points.
 assert(st::begin("LEGACY",goats_clock::latest,now,0));st::tick();auto legacy=st::state().active;
 st::observe(now,1,450000000,90000000,50,1,10,3);st::tick();st::stop();st::tick();
 assert(read_csv(legacy).find("latitude")!=std::string::npos);

 // Prolonged append workload with queue wrapping and streaming CSV recovery.
 assert(st::begin("STRESS",goats_clock::latest,now,2));st::tick();auto stress=st::state().active;
 for(unsigned i=1;i<=20000;i++){a.lap=i;assert(st::completed_lap(a,details));st::tick();}
 st::stop();st::tick();assert(st::find(stress)->points==20000);assert(read_csv(stress).size()>1000000);std::cerr<<"PASS: 20000 appended lap rows, queue wrap and streaming CSV recovery\n";
 // Full archive never erases or writes out of bounds.
 auto &m=st::state();m.next=m.partition->size-32;m.readonly=false;const auto erases=flash_erases;
 assert(!st::can_begin());assert(m.readonly&&flash_erases==erases);
 for(unsigned i=0;i<2600;i++,now+=40){double phase=(double(i)+.13)*6.283185307179586/1200.;feed(now,45+.001*std::sin(phase),9+.0001*std::cos(phase),60);pump(1);}
 assert(goats_laptimer_running()&&goats_laptimer_lap_number()>=2&&flash_erases==erases);
 assert(goats_ui::duration_ms()==5000&&goats_ui::best_duration_ms()==3000&&goats_ui::mode()==2);
 std::cout<<"PASS: real GNSS/core AUTO, two consecutive hands-free sessions, 60s closure/rearm, essential lap CSV, no points, reboot/torn lap/full archive and UI durations\n";
 std::ofstream("/tmp/racing-delta-sample.csv")<<csv;
}
