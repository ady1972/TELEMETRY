from pathlib import Path
import tempfile,subprocess
b=Path(__file__).resolve().parents[2]/'firmware/rlcd-42-3-colori';folder=b/'BLACK_CONTRAST_TEST_07';old=b/'BLACK_CONTRAST_TEST_01';d=folder/'components/goats_spi_diag'
text=(d/'goats_spi_diag.cpp').read_text();reference=(old/'components/goats_spi_diag/goats_spi_diag.cpp').read_text()
def init(t):return t[t.index('void GoatsSpiDiag::controller_init_()'):t.index('#include "goats_font_bitmap.h"')]
normalized=text.replace(init(text),init(reference)).replace('BLACK CONTRAST TEST 07','BLACK CONTRAST TEST 01');assert normalized==reference
for p in (old/'components').rglob('*'):
 if p.is_file() and p.name!='goats_spi_diag.cpp' and '__pycache__' not in p.parts:assert p.read_bytes()==(folder/p.relative_to(old)).read_bytes(),p
native='''#include <vector>
#include <cstdint>
#include <cassert>
#define ESP_LOGI(...)
std::vector<unsigned>*active;void delay(unsigned n){active->push_back(100000+n);}
struct GoatsSpiDiag{bool lcd_high_power_=true,fast_display_=true,lcd_data_swap_=true;std::vector<unsigned> trace;void cmd_(unsigned n){trace.push_back(n);}void data_(unsigned n){trace.push_back(256+n);}void controller_init_();void refB();void refO();};
'''+init(text)
for name,source in [('refB','GOATS_DIAG3_RC33_STEP3B_SMOOTH'),('refO','GOATS_DIAG3_RC33_STEP3N_RACING')]:
 native+=init((b/source/'components/goats_spi_diag/goats_spi_diag.cpp').read_text()).replace('controller_init_',name)
native+='''
int main(){GoatsSpiDiag c;active=&c.trace;
c.lcd_high_power_=false;c.controller_init_();auto b=c.trace;c.trace.clear();c.refB();assert(c.trace==b);
c.trace.clear();c.lcd_high_power_=true;c.controller_init_();auto o=c.trace;c.trace.clear();c.refO();assert(c.trace==o);assert(b!=o);}
'''
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'test.cpp').write_text(native);subprocess.run(['g++','-std=c++17','-fsanitize=address,undefined',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS: complete command/data/delay sequences byte-identical to original STEP3B and stable STEP3N; same static scene, palette A, GPS and all other driver/runtime sources')
