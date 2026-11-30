from pathlib import Path
import subprocess,tempfile
b=Path(__file__).resolve().parents[2]/'firmware/rlcd-42-3-colori';old=b/'GOATS_DIAG3_RC33_STEP3H_RACING/components/goats_spi_diag';new=b/'GOATS_DIAG3_RC33_STEP3J_2HZ/components/goats_spi_diag'
for p in old.iterdir():
 if p.is_file() and p.name!='goats_spi_diag.cpp':assert (new/p.name).read_text()==p.read_text().replace('STEP3H','STEP3J'),p.name
s=(new/'goats_spi_diag.cpp').read_text();o=(old/'goats_spi_diag.cpp').read_text()
n=s.replace('STEP3J','STEP3H').replace('cmd_(0xB2); data_(0x13); // HFRA unchanged; LFRA=3: LPM 2 Hz.','cmd_(0xB2); data_(fast_display_?0x15:0x12);').replace('now-last_ui_>=500u','now-last_ui_>=(fast_display_?125u:100u)')
n=n.replace('// LFRA=3 selects nominal LPM 2 Hz, verified with the static diagnostic.','// LFRA=5 -> LPM 8Hz; legacy LFRA=2 limited the panel to 1Hz.')
assert n==o,'only frequency/cadence and version may change'
def init(s):return s[s.index('void GoatsSpiDiag::controller_init_()'):s.index('#include "goats_font_bitmap.h"')]
code='''#include <vector>
#include <cstdint>
#include <cassert>
#define ESP_LOGI(...)
void delay(unsigned){}
struct GoatsSpiDiag{bool lcd_high_power_=false,lcd_data_swap_=true,fast_display_=true;std::vector<unsigned> v;void cmd_(unsigned x){v.push_back(x);}void data_(unsigned x){v.push_back(256+x);}void controller_init_();};
'''+init(s)+'''
int main(){GoatsSpiDiag c;c.controller_init_();unsigned count=0;for(unsigned i=1;i<c.v.size();i++)if(c.v[i-1]==0xB2){assert(c.v[i]==0x113);count++;}assert(count==1);}
'''
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'test.cpp').write_text(code);subprocess.run(['g++','-std=c++17',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS: production controller emits FRCTRL=0x13; Racing cadence 500ms; renderer/red palette/GNSS/core/Manager unchanged from STEP3H')
