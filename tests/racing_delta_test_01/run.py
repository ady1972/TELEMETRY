from pathlib import Path
import ast,subprocess,tempfile,importlib.util,hashlib
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'firmware/rlcd-42-3-colori'
OLD=BASE/'GOATS_DIAG3_RC33_STEP3F_BACKEND/components/goats_spi_diag';NEW=BASE/'GOATS_DIAG3_RC33_STEP3G_CORELOAD/components/goats_spi_diag'
tree=ast.parse((ROOT/'tests/diag3_rc33_step1/run.py').read_text())
files=next(ast.literal_eval(n.value) for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='files' for t in n.targets))
spec=importlib.util.spec_from_file_location('coreload_sdk',ROOT/'tests/diag3_rc33_step3/sdk.py');sdk=importlib.util.module_from_spec(spec);spec.loader.exec_module(sdk);files.update(sdk.FILES)
files['Arduino.h']+='\ninline uint32_t micros(){return clock_ms*1000u;}\n'

STEP=BASE/'RACING_DELTA_TEST_01/components/goats_spi_diag'
source=(ROOT/'tests/racing_delta_test_01/test.cpp').read_text()
with tempfile.TemporaryDirectory(prefix='racing-delta-') as tmp:
 t=Path(tmp)
 for name,data in files.items():
  p=t/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(data)
 cpp=(STEP/'goats_spi_diag.cpp').read_text();poll=cpp[cpp.index('void GoatsSpiDiag::gps_poll_()'):cpp.index('void GoatsSpiDiag::menu_draw_()')]
 p=t/'test.cpp';p.write_text(source.replace('ACTUAL_GPS_POLL',poll));exe=t/'test'
 subprocess.run(['g++','-std=c++17','-O1','-g','-fsanitize=address,undefined','-fno-omit-frame-pointer','-I'+str(t),'-I'+str(STEP),str(p),'-o',str(exe)],check=True)
 subprocess.run([str(exe)],check=True)
 # Exercise the shipped downloader against the real firmware protocol, not a CSV mock.
 import importlib.util,csv
 spec=importlib.util.spec_from_file_location('download_csv',BASE/'RACING_DELTA_TEST_01/tools/scarica_csv.py');client=importlib.util.module_from_spec(spec);spec.loader.exec_module(client)
 proc=subprocess.Popen([str(exe),'--server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
 class Link:
  def write(self,v):return proc.stdin.write(v)
  def flush(self):proc.stdin.flush()
  def readline(self):return proc.stdout.readline()
 try:
  saved=client.download(Link(),t/'download')
  assert len(saved)==2
  for path in saved:
   rows=list(csv.DictReader(path.open()));assert len(rows)>=2 and all(float(v['max_speed_kmh'])>=50 for v in rows)
   assert 'latitude' not in rows[0]
  print('PASS: shipped PC USB downloader lists/downloads actual essential CSV with size/CRC validation')
 finally:
  proc.stdin.close();proc.wait(timeout=10);assert proc.returncode==0

