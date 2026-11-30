from pathlib import Path
import tempfile,subprocess
b=Path(__file__).resolve().parents[2]/'firmware/rlcd-42-3-colori';d=b/'GOATS_DIAG3_RC33_STEP3K_TE/components/goats_spi_diag'
s=(d/'goats_spi_diag.cpp').read_text();o=(b/'GOATS_DIAG3_RC33_STEP3J_2HZ/components/goats_spi_diag/goats_spi_diag.cpp').read_text()
def section(s,a,z):return s[s.index(a):s.index(z)]
assert section(s,'void GoatsSpiDiag::gps_poll_()','void GoatsSpiDiag::menu_draw_()')==section(o,'void GoatsSpiDiag::gps_poll_()','void GoatsSpiDiag::menu_draw_()')
assert 'cmd_(0x35);data_(0x00)' in s
assert s.index('!te_gate_.ready')<s.index('if(flush_row_==0){')
assert 'te_gate_.arm(::micros(),te_edges_)' in s and 'te_gate_.cancel()' in s
for n in ['goats_racing_step2.h','goats_m9n_cfg.h','goats_laptimer.h','goats_step3_runtime.h','goats_step3_store.h']:
 assert (d/n).read_bytes()==(b/'GOATS_DIAG3_RC33_STEP3J_2HZ/components/goats_spi_diag'/n).read_bytes(),n
code='''#include "goats_te_gate.h"
#include <cassert>
int main(){GoatsTeGate g;g.arm(100,5);assert(!g.ready(200,5,190));assert(!g.ready(4000,6,1000));assert(!g.ready(4500,6,4400));assert(g.ready(5000,7,4990));assert(g.synced==1&&g.fallback==0);assert(g.ready(6000,7,4990));assert(g.synced==1);g.arm(10000,7);assert(!g.ready(1509999,7,0));assert(g.ready(1510000,7,0));assert(g.fallback==1);g.arm(0xfffffff0,8);assert(g.ready(30,9,20));g.arm(100,9);g.cancel();assert(g.ready(101,9,0));g.arm(1000,9);assert(g.ready(1501000,9,0));}
'''
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'test.cpp').write_text(code);subprocess.run(['g++','-std=c++17','-fsanitize=address,undefined','-I'+str(d),str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS: fresh/stale/consumed/no edges, timeout, wrap, cancel, continuous frame; GNSS/core/render/store unchanged')
