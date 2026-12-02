from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parent
s=(r.parent/'components/goats_spi_diag/goats_spi_diag.cpp').read_text()
a=s.index(' if(diagnostics_){if(now-last_ui_>=1000)')
b=s.index(' if(millis()-stat_start_',a)
with tempfile.TemporaryDirectory() as t:
 Path(t,'gate_impl.h').write_text(s[a:b])
 out=str(Path(t)/'gate')
 subprocess.run(['g++','-std=c++17','-fsanitize=address,undefined','-I'+t,str(r/'static_gate.cpp'),'-o',out],check=True)
 subprocess.run([out],check=True)
