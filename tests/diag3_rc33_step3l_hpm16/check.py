from pathlib import Path
import subprocess,tempfile
b=Path(__file__).resolve().parents[2]/'firmware/rlcd-42-3-colori'
s=(b/'GOATS_DIAG3_RC33_STEP3L_HPM16/components/goats_spi_diag/goats_spi_diag.cpp').read_text()
o=(b/'GOATS_DIAG3_RC33_STEP3D_FLICKER/components/goats_spi_diag/goats_spi_diag.cpp').read_text()
def section(t,a,z):return t[t.index(a):t.index(z)]
for a,z in [('void GoatsSpiDiag::gps_poll_()','void GoatsSpiDiag::menu_draw_()'),('void GoatsSpiDiag::loop()','void GoatsSpiDiag::flicker_draw_()')]:assert section(s,a,z)==section(o,a,z)
init=section(s,'void GoatsSpiDiag::controller_init_()','#include "goats_font_bitmap.h"')
tick=section(s,'void GoatsSpiDiag::flicker_tick_()','void GoatsSpiDiag::alignment_draw_()')
code='''#include <vector>
#include <algorithm>
#include <cstdint>
#include <cassert>
#define ESP_LOGI(...)
void delay(unsigned){}
struct GoatsSpiDiag{bool lcd_high_power_=false,lcd_data_swap_=true;uint8_t lpm_code_=5;std::vector<unsigned> v;void cmd_(unsigned x){v.push_back(x);}void data_(unsigned x){v.push_back(256+x);}void controller_init_();void flicker_tick_();};
'''+init+tick+'''
int main(){GoatsSpiDiag c;c.controller_init_();auto ref=c.v;
for(unsigned code=2;code<=5;code++){c.v.clear();c.lpm_code_=code;c.controller_init_();auto expected=ref;unsigned changes=0;for(unsigned i=0;i<expected.size();i++)if(i&&expected[i-1]==0xB2){expected[i]=256+code;changes++;}assert(changes==1&&expected==c.v);auto before=c.v;for(int i=0;i<10000;i++)c.flicker_tick_();assert(c.v==before);}
c.v.clear();c.lcd_high_power_=true;c.lpm_code_=3;c.controller_init_();
assert(std::count(c.v.begin(),c.v.end(),0x38)==1);assert(std::count(c.v.begin(),c.v.end(),0x39)==0);
auto at=std::find(c.v.begin(),c.v.end(),0xD8);assert(at!=c.v.end()&&at[1]==0x1A6&&at[2]==0x1E9);
auto frc=std::find(c.v.begin(),c.v.end(),0xB2);assert(frc!=c.v.end()&&frc[1]==0x103);
}
'''
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'test.cpp').write_text(code);subprocess.run(['g++','-std=c++17',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS: HPM16 OSCSET A6/E9 and HFRA=0; static tick emits no LCD commands; GNSS and loop unchanged')
