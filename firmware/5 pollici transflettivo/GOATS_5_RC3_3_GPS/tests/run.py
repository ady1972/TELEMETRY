#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,subprocess,tempfile
BASE=Path(__file__).resolve().parents[1]
COMP=BASE/'components/goats_rc33_gps'
manifest=json.loads((BASE/'ORIGINE.json').read_text())
assert hashlib.sha256((COMP/'m9n_passive.h').read_bytes()).hexdigest()==manifest['parser_sha256']
with tempfile.TemporaryDirectory(prefix='goats-rc33-gps-') as folder:
    exe=Path(folder)/'rc33'
    subprocess.run(['g++','-std=c++17','-Wall','-Wextra','-Wno-misleading-indentation',
        '-fsanitize=address,undefined','-fno-omit-frame-pointer',
        '-I'+str(BASE/'tests/stubs'),'-I'+str(COMP),str(BASE/'tests/test_rc33.cpp'),
        str(COMP/'goats_rc33_gps.cpp'),'-o',str(exe)],check=True)
    subprocess.run([str(exe)],check=True)
print('PASS: parser byte-identical to monochrome RLCD RC3.3')
