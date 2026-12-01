from pathlib import Path
r=Path(__file__).resolve().parents[2];b=r/'firmware/rlcd-42-3-colori';old=b/'BLACK_CONTRAST_TEST_01/components';new=b/'BLACK_CONTRAST_TEST_06/components'
for p in old.rglob('*'):
 if not p.is_file() or '__pycache__' in p.parts:continue
 a=p.read_text();z=(new/p.relative_to(old)).read_text()
 if p.name=='goats_spi_diag.cpp':
  begin='void GoatsSpiDiag::contrast_draw_()';end='void GoatsSpiDiag::flicker_draw_()'
  z=z[:z.index(begin)]+a[a.index(begin):a.index(end)]+z[z.index(end):]
 assert z==a,p
print('PASS: only static diagnostic scene differs; every register/init/driver/refresh/GPS/racing source unchanged')
