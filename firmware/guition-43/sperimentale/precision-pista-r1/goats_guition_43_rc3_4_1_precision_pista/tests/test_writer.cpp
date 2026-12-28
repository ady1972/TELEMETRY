#define GOATS_DIAG_HOST
#include "goats_timing_diag.h"
#include <cassert>
#include <cstdlib>
#include <vector>
#include <string>
#include <algorithm>
using UINT=unsigned;
using FRESULT=int;
constexpr int FR_OK=0,FR_EXIST=8,FR_DISK_ERR=1,FA_WRITE=2,FA_CREATE_NEW=4;
constexpr int MALLOC_CAP_SPIRAM=1,MALLOC_CAP_8BIT=2;
struct FIL{};
static std::vector<uint8_t> disk;
static std::vector<std::string> paths;
static bool existing=false,short_write=false,fail_sync=false,allocation_fail=false;
static unsigned io_calls=0,closes=0;
static bool discard_data=false;
static size_t part_bytes=0;
uint32_t millis(){return goats_timing_diag::host_us/1000;}
void *heap_caps_calloc(size_t n,size_t size,int){return allocation_fail?nullptr:std::calloc(n,size);}
FRESULT f_mkdir(const char*){++io_calls;return FR_EXIST;}
FRESULT f_open(FIL*,const char *name,int flags){++io_calls;paths.emplace_back(name);part_bytes=0;assert(flags==(FA_WRITE|FA_CREATE_NEW));return existing?FR_EXIST:FR_OK;}
FRESULT f_write(FIL*,const void *data,UINT n,UINT *written){++io_calls;*written=short_write?n-1:n;
  const auto*p=static_cast<const uint8_t*>(data);if(!discard_data)disk.insert(disk.end(),p,p+*written);
  part_bytes+=*written;return FR_OK;}
FRESULT f_sync(FIL*){++io_calls;return fail_sync?FR_DISK_ERR:FR_OK;}
FRESULT f_close(FIL*){++io_calls;++closes;return FR_OK;}
namespace goats_sd_storage {
inline bool mounted=true,writeable=true;
inline bool ready(){return mounted;}
inline bool writable(){return writeable;}
}
#include "goats_timing_diag_sd.h"
static void reset(){
  using namespace goats_timing_diag_sd;
  std::free(goats_timing_diag::ring);goats_timing_diag::ring=nullptr;
  opened=stopped=failed=false;last_sync=last_stats=bytes_written=next_name=0;
  state="ATTESA SD";existing=short_write=fail_sync=allocation_fail=false;
  disk.clear();paths.clear();io_calls=closes=0;goats_sd_storage::mounted=true;
  goats_sd_storage::writeable=true;goats_timing_diag::host_us=0;
}
int main(){
  using namespace goats_timing_diag;namespace writer=goats_timing_diag_sd;
  writer::setup();assert(ring && !accepting && io_calls==0);
  uint8_t p[92]{};raw_pvt(p,92,true,0,0);queue_result(0,1000,1000,1);consume(frame_id,1000,1000,5);
  assert(io_calls==0 && used==0); // Acquisition observers perform no SD calls.
  goats_sd_storage::mounted=false;writer::tick();assert(io_calls==0);
  goats_sd_storage::mounted=true;existing=true;writer::tick();assert(!writer::opened);
  existing=false;writer::tick();assert(writer::opened && paths.size()==2);
  assert(paths[0]!=paths[1]);assert(paths[1].find("D000001.BIN")!=std::string::npos);
  raw_pvt(p,92,true,0,0);assert(used>0);
  close_storage();assert(!writer::opened && writer::stopped && !accepting && closes==1 && used==0);
  assert(disk.size()%RECORD_SIZE==0);
  const auto *last=disk.data()+disk.size()-RECORD_SIZE;
  assert(last[4]==END && crc32(last,124)==uint32_t(last[124]|uint32_t(last[125])<<8|uint32_t(last[126])<<16|uint32_t(last[127])<<24));
  const auto old_calls=io_calls;writer::tick();assert(io_calls==old_calls);
  reset();writer::setup();short_write=true;writer::tick();
  assert(writer::failed && writer::stopped && !accepting && closes==1);
  reset();writer::setup();writer::tick();fail_sync=true;host_us=6000000;writer::tick();
  assert(writer::failed && writer::stopped && !accepting && closes==1);
  reset();writer::setup();writer::tick();goats_sd_storage::writeable=false;writer::tick();
  assert(writer::failed && writer::stopped && !accepting && closes==1);
  reset();writer::setup();writer::tick();
  assert(writer::opened && accepting);
  writer::bytes_written=writer::MAX_BYTES-2*RECORD_SIZE;
  const auto seq=counts.attempted;
  raw_pvt(p,92,true,0,0);
  writer::tick();
  assert(writer::bytes_written==writer::MAX_BYTES-RECORD_SIZE && used==1);
  writer::tick();
  assert(writer::opened && accepting && closes==1 && paths.size()==2);
  assert(writer::bytes_written==RECORD_SIZE && used==0 && counts.attempted==seq+2);
  close_storage();
  assert(closes==2);
  reset();allocation_fail=true;writer::setup();assert(!accepting && writer::failed);
  writer::tick();assert(io_calls==0);
  reset();writer::setup();writer::tick();
  for(uint32_t i=1;i<=2000;++i){
    host_us=uint64_t(i)*40000;
    raw_pvt(p,92,true,0,0);
    queue_result(0,i*40,i*40,1);
    consume(frame_id,i*40,i*40,5,1.25,12);
    engine_state(i*40,i*40,true,true,true,0,0,1);
    if(i==1999 || i==2000){
      engine_event(0,COMPLETE_LAP,i*40,50000,1,45,7,45.001,7);
      precision_event(3,COMPLETE_LAP,1,15000,50000,15000,15010,50000,50010,0);
    }
    engine_seed();
    if(i>1000 && i%10==0)writer::tick();
  }
  assert(counts.shed_state && counts.shed_aux && counts.shed_raw_frames);
  assert(counts.dropped==0 && counts.high_water<CAPACITY);
  close_storage();
  unsigned events=0,precision=0;
  for(size_t offset=0;offset<disk.size();offset+=RECORD_SIZE){
    const auto *r=disk.data()+offset;
    if(r[4]==EVENT){
      ++events;
      assert(r[6]==88 && r[24+56+14]==1 && r[24+72+14]==1);
      assert(r[24+56+12]==12 && r[24+72+12]==12);
    }
    if(r[4]==PRECISION)++precision;
  }
  assert(events==2 && precision==2 && counts.written==counts.attempted);
  std::puts("PASS: delayed writer sheds bulk records, keeps crossing snapshots and A/B/C sequence");
  reset();discard_data=true;writer::setup();writer::tick();
  for(uint32_t time=0;time<90*60*1000;time+=40){
    host_us=uint64_t(time)*1000;
    raw_pvt(p,92,true,0,0);
    queue_result(0,time,time,1);
    consume(frame_id,time,time,5);
    engine_state(time,time,true,true,true,0,0,1);
    writer::tick();
    assert(part_bytes<=writer::MAX_BYTES && !writer::failed);
  }
  close_storage();
  assert(paths.size()==3 && closes==3 && !writer::failed && counts.dropped==0);
  assert(counts.written==counts.attempted);
  std::puts("PASS: 90 simulated minutes at 25 Hz, 3 files <=32 MiB, zero queue loss");
  std::puts("PASS: writer no-SD/RAM failure, CREATE_NEW, no I/O in observers, drain/END/close, partial write and sync failure");
}
