from pathlib import Path
import subprocess,tempfile,re
r=Path(__file__).resolve().parent
s=(r.parent/'components/goats_spi_diag/goats_spi_diag.cpp').read_text()
a=s.index('void GoatsSpiDiag::controller_init_()');b=s.index('#include "goats_font_bitmap.h"',a)
c=s.index('void GoatsSpiDiag::pixel_(');d=s.index('void GoatsSpiDiag::rect_(',c)
pixel=s[c:d]
ref=(r/'reference_v006_init.txt').read_text();expected=[]
for fn,arg in re.findall(r'(?:this->)?(command_|delay)\((.*?)\);',ref):
 if fn=='delay':expected.append((2,int(arg)))
 else:
  v=[int(x,16) for x in re.findall(r'0x[0-9a-fA-F]+',arg)]
  expected.append((0,v[0]));expected.extend((1,x) for x in v[1:])
with tempfile.TemporaryDirectory() as t:
 Path(t,'actual_impl.h').write_text(s[a:b]+pixel+pixel.replace('GoatsSpiDiag::pixel_(', 'GoatsSpiDiag::pixel_old_(').replace('py=(x^1)','py=x'))
 Path(t,'expected_sequence.h').write_text('const std::vector<std::pair<int,int>> expected_sequence={'+','.join('{%d,%d}'%x for x in expected)+'};')
 binary=str(Path(t)/'check')
 subprocess.run(['g++','-std=c++17','-O1','-g','-fsanitize=address,undefined','-fno-omit-frame-pointer','-I'+t,'-I'+str(r),str(r/'pixels.cpp'),'-o',binary],check=True)
 subprocess.run([binary],check=True)
 binary=str(Path(t)/'joystick')
 subprocess.run(['g++','-std=c++17','-O1','-fsanitize=address,undefined','-I'+str(r.parent/'components/goats_spi_diag'),str(r/'joystick.cpp'),'-o',binary],check=True)
 subprocess.run([binary],check=True)
 a=s.index('void GoatsSpiDiag::joystick_tick_(){');b=s.index('void GoatsSpiDiag::joystick_draw_()',a)
 Path(t,'input_impl.h').write_text(s[a:b])
 binary=str(Path(t)/'input')
 subprocess.run(['g++','-std=c++17','-O1','-fsanitize=address,undefined','-I'+t,'-I'+str(r.parent/'components/goats_spi_diag'),str(r/'input_integration.cpp'),'-o',binary],check=True)
 subprocess.run([binary],check=True)
