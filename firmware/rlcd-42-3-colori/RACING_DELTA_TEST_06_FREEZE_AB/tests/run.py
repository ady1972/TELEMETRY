from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as t:
 binary=str(Path(t)/'windows')
 subprocess.run(['g++','-std=c++17','-O1','-g','-fsanitize=address,undefined','-fno-omit-frame-pointer','-I'+str(r.parent/'components/goats_spi_diag'),str(r/'windows.cpp'),'-o',binary],check=True)
 subprocess.run([binary],check=True)
 source=(r.parent/'components/goats_spi_diag/goats_spi_diag.cpp').read_text()
 start=source.index('void GoatsSpiDiag::racing_flush_(){')
 end=source.index('void GoatsSpiDiag::racing_cancel_()',start)
 Path(t,'sender_impl.h').write_text(source[start:end])
 binary=str(Path(t)/'sender')
 subprocess.run(['g++','-std=c++17','-O1','-g','-fsanitize=address,undefined','-fno-omit-frame-pointer','-I'+t,'-I'+str(r.parent/'components/goats_spi_diag'),str(r/'sender.cpp'),'-o',binary],check=True)
 subprocess.run([binary],check=True)
 # Regression proof: the previous TEST03 sender must fail against real MY=1 order.
 corrected=source[start:end]
 old=corrected.replace('data_(TH-w.y1);data_(TH-1-w.y0);','data_(w.y0);data_(w.y1-1);')
 assert old!=corrected
 Path(t,'sender_impl.h').write_text(old)
 binary=str(Path(t)/'sender_old')
 subprocess.run(['g++','-std=c++17','-O1','-I'+t,'-I'+str(r.parent/'components/goats_spi_diag'),str(r/'sender.cpp'),'-o',binary],check=True)
 import resource
 def no_core():resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 result=subprocess.run([binary],capture_output=True,preexec_fn=no_core)
 assert result.returncode!=0 and b'panel_matches' in result.stderr,result.stderr
 print('PASS: TEST03 reproduces wrong panel mapping under MY=1; corrected TEST04 matches full-window reference')
 start=source.index('void GoatsSpiDiag::flicker_tick_(){')
 end=source.index('void GoatsSpiDiag::alignment_draw_()',start)
 Path(t,'freeze_impl.h').write_text(source[start:end])
 binary=str(Path(t)/'freeze')
 subprocess.run(['g++','-std=c++17','-O1','-fsanitize=address,undefined','-I'+t,str(r/'freeze.cpp'),'-o',binary],check=True)
 subprocess.run([binary],check=True)
