"""Download CSV over the existing USB Serial/JTAG GSD protocol, without UI."""
import argparse
from pathlib import Path
import time,zlib

def download(link,out):
 def send(s):link.write((s+'\n').encode());link.flush()
 def require(ok,message):
  if not ok:raise RuntimeError(message)
 def line():
  deadline=time.monotonic()+15
  while time.monotonic()<deadline:
   value=link.readline().decode('ascii',errors='replace').strip()
   if not value:raise RuntimeError('Timeout USB: verificare porta e firmware')
   if not value.startswith(('GSD','GREC','GTRK')):continue
   if 'ERR' in value:raise RuntimeError(value+'; fermare il dispositivo e attendere la chiusura AUTO dopo 60 secondi')
   return value
  raise RuntimeError('Nessuna risposta del protocollo USB')
 send('GSD_PING')
 if not line().startswith('GSD_PONG'):raise RuntimeError('Risposta firmware inattesa')
 send('GSD_LIST');require(line()=='GSD_LIST_BEGIN','Lista USB non valida')
 files=[]
 while True:
  value=line()
  if value.startswith('GSD_LIST_END '):break
  tag,name,size=value.split();require(tag=='GSD_ITEM','Elemento USB non valido');files.append((name,int(size)))
 out=Path(out);out.mkdir(parents=True,exist_ok=True);saved=[]
 for encoded,size in files:
  name=bytes.fromhex(encoded).decode('utf-8');require(Path(name).name==name and name.upper().endswith('.CSV'),'Nome file non valido')
  send('GSD_GET '+encoded);require(line()=='GSD_BEGIN '+str(size),'Lunghezza USB incoerente');data=bytearray()
  while True:
   send('GSD_NEXT');value=line()
   if value.startswith('GSD_END '):
    require(len(data)==size and (zlib.crc32(data)&0xffffffff)==int(value.split()[1],16),'CRC/lunghezza non valida');break
   require(value.startswith('GSD '),'Blocco USB non valido');data.extend(bytes.fromhex(value[4:]));require(len(data)<=size,'Dati USB eccedenti la lunghezza dichiarata')
  target=out/name
  if target.exists():
   if target.read_bytes()!=data:raise RuntimeError('File locale diverso gia presente: '+str(target))
  else:
   with target.open('xb') as f:f.write(data)
  saved.append(target);print(target,len(data),'byte - CRC OK')
 return saved

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--porta',required=True,help='COM5 oppure /dev/ttyACM0');p.add_argument('--cartella',default='CSV_DELTA');a=p.parse_args()
 import serial
 link=serial.Serial(port=None,baudrate=115200,timeout=5,write_timeout=5);link.dtr=False;link.rts=False;link.port=a.porta
 with link:
  time.sleep(1);link.reset_input_buffer();download(link,a.cartella)
if __name__=='__main__':main()
