from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parent
s=(r.parent/'components/goats_spi_diag/goats_spi_diag.cpp').read_text()
a=s.index('void GoatsSpiDiag::joystick_tick_(){');b=s.index('void GoatsSpiDiag::joystick_draw_()',a)
with tempfile.TemporaryDirectory() as t:
 Path(t,'input_impl.h').write_text(s[a:b])
 for name in ['joystick','input_integration']:
  binary=str(Path(t)/name)
  subprocess.run(['g++','-std=c++17','-O1','-fsanitize=address,undefined','-I'+t,'-I'+str(r.parent/'components/goats_spi_diag'),str(r/(name+'.cpp')),'-o',binary],check=True)
  subprocess.run([binary],check=True)
