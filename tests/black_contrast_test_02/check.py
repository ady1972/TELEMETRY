from pathlib import Path
b=Path(__file__).resolve().parents[2]/'firmware/rlcd-42-3-colori';a=b/'BLACK_CONTRAST_TEST_01/components';z=b/'BLACK_CONTRAST_TEST_02/components'
for p in a.rglob('*'):
 if not p.is_file() or '__pycache__' in p.parts:continue
 s=p.read_text();t=(z/p.relative_to(a)).read_text()
 if p.name=='goats_spi_diag.cpp':
  assert s.count('cmd_(0x3a);\n data_(0x1);')==1
  t=t.replace('cmd_(0x3a);\n data_(0x11);','cmd_(0x3a);\n data_(0x1);').replace('BLACK CONTRAST TEST 02','BLACK CONTRAST TEST 01')
 assert t==s,p
print('PASS: only DTFORM 0x01 -> 0x11 and test number differ; voltages, all other registers, palette, GPS, core, racing, menu and static-update logic unchanged')
