from pathlib import Path
b=Path(__file__).resolve().parents[2]/'firmware/rlcd-42-3-colori';a=b/'BLACK_CONTRAST_TEST_01/components';d=b/'BLACK_CONTRAST_TEST_04/components'
for p in a.rglob('*'):
 if not p.is_file() or '__pycache__' in p.parts:continue
 old=p.read_text();new=(d/p.relative_to(a)).read_text()
 if p.name=='goats_spi_diag.cpp':
  for reg in [0xc1,0xc2,0xc4,0xc5]:
   begin=old.index(f' cmd_({hex(reg)});');end=old.index(' cmd_(',begin+1)
   start=new.index(f' cmd_({hex(reg)});');stop=new.index(' cmd_(',start+1)
   new=new[:start]+old[begin:end]+new[stop:]
  new=new.replace('BLACK CONTRAST TEST 04','BLACK CONTRAST TEST 01')
 assert new==old,p
print('PASS: only STEP3B source-voltage group and test number differ; all other source files/driver/GPS/refresh unchanged')
