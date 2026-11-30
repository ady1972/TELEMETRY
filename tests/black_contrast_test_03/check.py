from pathlib import Path
b=Path(__file__).resolve().parents[2]/'firmware/rlcd-42-3-colori';a=b/'BLACK_CONTRAST_TEST_01/components';z=b/'BLACK_CONTRAST_TEST_03/components'
for p in a.rglob('*'):
 if not p.is_file() or '__pycache__' in p.parts:continue
 s=p.read_text();t=(z/p.relative_to(a)).read_text()
 if p.name=='goats_spi_diag.cpp':
  assert s.count('cmd_(0xb8);\n data_(0x29);')==1
  t=t.replace('cmd_(0xb8);\n data_(0x9);','cmd_(0xb8);\n data_(0x29);').replace('BLACK CONTRAST TEST 03','BLACK CONTRAST TEST 01')
 assert t==s,p
print('PASS: only B8 0x29 -> 0x09 and test number differ; voltages, all other registers, palette, GPS, core, racing, menu and static-update logic unchanged')
