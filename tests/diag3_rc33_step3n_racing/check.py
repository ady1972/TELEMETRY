from pathlib import Path
import json,re,subprocess,tempfile
b=Path(__file__).resolve().parents[2]/'firmware/rlcd-42-3-colori';folder=b/'GOATS_DIAG3_RC33_STEP3N_RACING';d=folder/'components/goats_spi_diag';o=b/'GOATS_DIAG3_RC33_STEP3L_HPM16/components/goats_spi_diag'
s=(d/'goats_spi_diag.cpp').read_text();old=(o/'goats_spi_diag.cpp').read_text()
def section(t,a,z):return t[t.index(a):t.index(z)]
h=b/'GOATS_DIAG3_RC33_STEP3H_RACING/components/goats_spi_diag'
for p in h.iterdir():
 if p.is_file() and p.name!='goats_spi_diag.cpp':assert (d/p.name).read_text()==p.read_text().replace('STEP3H','STEP3N'),p.name
producer=b/'GOATS_DIAG3_RC33_STEP3M_OSPTEK/components/goats_spi_diag/goats_spi_diag.cpp'
assert section(s,'void GoatsSpiDiag::controller_init_()','#include "goats_font_bitmap.h"')==section(producer.read_text(),'void GoatsSpiDiag::controller_init_()','#include "goats_font_bitmap.h"')
old=(h/'goats_spi_diag.cpp').read_text()
for start,end in [('void GoatsSpiDiag::loop()','void GoatsSpiDiag::flicker_draw_()'),('void GoatsSpiDiag::gps_poll_()','void GoatsSpiDiag::menu_draw_()'),('void GoatsSpiDiag::racing_draw_()','// DIAG3 stability page')]:assert section(s,start,end)==section(old,start,end)
meta=json.loads((folder/'OSPTEK_PROFILE.json').read_text());p=meta['producer_commands'];a=meta['adapted_commands'];diff=[i for i,(x,y) in enumerate(zip(p,a)) if x!=y];assert len(p)==len(a) and len(diff)==2
for i in diff:assert p[i-1] in [['cmd',0x36],['cmd',0x3A]]
regs={};current=None
for kind,value in a:
 if kind=='cmd':current=value;regs[current]=[]
 elif kind=='param':regs[current].append(value)
assert regs[0xC0]==[0x12,0x0A] and regs[0xC1]==[115,0x3E,0x3C,0x3C]
assert regs[0xD8]==[0xA6,0xE9] and regs[0xB2]==[0x12]
assert regs[0x62]==[0x32,3,0x1F] and regs[0xB8]==[0x29] and len(regs[0xB4])==8
assert 0x38 in regs and 0x39 not in regs and regs[0xBB]==[0x4F]
init=section(s,'void GoatsSpiDiag::controller_init_()','#include "goats_font_bitmap.h"')
expected=','.join(str(v+(256 if k=='param' else 100000 if k=='delay' else 0)) for k,v in a)
code='''#include <vector>
#include <cassert>
std::vector<unsigned> out;void delay(unsigned n){out.push_back(100000+n);}
struct GoatsSpiDiag{void cmd_(unsigned n){out.push_back(n);}void data_(unsigned n){out.push_back(256+n);}void controller_init_();};
'''+init+'\nint main(){GoatsSpiDiag d;d.controller_init_();const std::vector<unsigned> expected={'+expected+'};assert(out==expected);}\n'
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'test.cpp').write_text(code);subprocess.run(['g++','-std=c++17','-fsanitize=address,undefined',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS: complete Osptek command/data/delay trace, only two orientation adaptations, HPM32 voltages/gate/panel settings; GNSS/loop/packing/core unchanged')
