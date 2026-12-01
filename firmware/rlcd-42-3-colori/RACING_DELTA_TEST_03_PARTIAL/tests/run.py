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
