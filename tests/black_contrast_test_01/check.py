from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parents[2];b=r/'firmware/rlcd-42-3-colori';d=b/'BLACK_CONTRAST_TEST_01/components/goats_spi_diag';o=b/'GOATS_DIAG3_RC33_STEP3N_RACING/components/goats_spi_diag'
s=(d/'goats_spi_diag.cpp').read_text();old=(o/'goats_spi_diag.cpp').read_text()
def section(t,a,z):return t[t.index(a):t.index(z)]
for a,z in [('void GoatsSpiDiag::controller_init_()','#include "goats_font_bitmap.h"'),('void GoatsSpiDiag::gps_poll_()','void GoatsSpiDiag::menu_draw_()'),('void GoatsSpiDiag::loop()','void GoatsSpiDiag::contrast_draw_()')]:
 if 'loop' in a:continue
 assert section(s,a,z)==section(old,a,z)
for n in ['goats_racing_step2.h','goats_laptimer.h','goats_step3_store.h','goats_step3_runtime.h','goats_m9n_cfg.h']:
 assert (d/n).read_bytes()==(o/n).read_bytes(),n
assert section(s,'void GoatsSpiDiag::flicker_tick_()','void GoatsSpiDiag::alignment_draw_()').count('cmd_(')==0
raw=section(s,'void GoatsSpiDiag::raw_pixel_(','void GoatsSpiDiag::contrast_draw_()')
code='''#include <cstdint>
#include <cassert>
#include <cstring>
struct GoatsSpiDiag{uint8_t framebuffer_[30000];void raw_pixel_(int,int,uint8_t);};
'''+raw+'''
int main(){GoatsSpiDiag c;
for(unsigned value=0;value<4;value++){
 memset(c.framebuffer_,0,sizeof(c.framebuffer_));
 for(int y=0;y<300;y++)for(int x=0;x<400;x++)c.raw_pixel_(x,y,value);
 for(int y=0;y<300;y++)for(int x=0;x<400;x++){
  int px=299-y,py=x,index=(py/2)*150+px/2,bit=7-((px&1)*4+(py&1));
  assert(((((c.framebuffer_[index]>>bit)&1)*2)+((c.framebuffer_[index]>>(bit-2))&1))==value);
 }
 auto before=c.framebuffer_[0];c.raw_pixel_(-1,0,3);c.raw_pixel_(0,-1,3);c.raw_pixel_(400,0,3);c.raw_pixel_(0,300,3);assert(c.framebuffer_[0]==before);
}}
'''
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'test.cpp').write_text(code);subprocess.run(['g++','-std=c++17','-fsanitize=address,undefined',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
# Same loop and frame streaming; only static test renderer/periodic-test tick differ.
assert section(s,'void GoatsSpiDiag::loop()','void GoatsSpiDiag::raw_pixel_(')==section(old,'void GoatsSpiDiag::loop()','void GoatsSpiDiag::flicker_draw_()')
assert section(s,'void GoatsSpiDiag::racing_draw_()','// DIAG3 stability page').replace('if(flicker_test_)contrast_draw_();','if(flicker_test_)flicker_draw_();')==section(old,'void GoatsSpiDiag::racing_draw_()','// DIAG3 stability page')
print('PASS: all 120000 pixels x four raw codes round-trip; Osptek init/GPS/racing/core/menu loop/stream unchanged; no periodic writes in static mode')
