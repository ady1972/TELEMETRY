from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4,landscape
from reportlab.lib.colors import HexColor,white,black
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Table,TableStyle,Paragraph
from reportlab.lib.styles import ParagraphStyle
p=Path(__file__).resolve().parents[1]/'SCHEMA_COLLEGAMENTI_JOYSTICK.pdf'
pdfmetrics.registerFont(TTFont('DV','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DVB','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
c=canvas.Canvas(str(p),pagesize=landscape(A4));W,H=landscape(A4)
c.setTitle('GOATS RLCD non touch V006 — collegamenti joystick digitale')
navy=HexColor('#15324c');gray=HexColor('#eff3f6');blue=HexColor('#1565aa');red=HexColor('#b52d22')
style=ParagraphStyle('body',fontName='DV',fontSize=9,leading=13,textColor=navy)
def text(x,y,s,size=10,bold=False):
 c.setFillColor(navy);c.setFont('DVB' if bold else 'DV',size);c.drawString(x,y,s)
def para(x,y,s,width=240):
 q=Paragraph(s,style);_,h=q.wrap(width,1000);q.drawOn(c,x,y-h);return y-h

def box(x,y,w,h,title,rows):
 c.setFillColor(gray);c.setStrokeColor(navy);c.setLineWidth(1);c.roundRect(x,y,w,h,7,fill=1)
 text(x+12,y+h-24,title,11,True)
 yy=y+h-46
 for row in rows:text(x+12,yy,row,9);yy-=19

def arrow(x,y,xx,yy,label,color=blue):
 c.setStrokeColor(color);c.setFillColor(color);c.setLineWidth(1.7);c.line(x,y,xx,yy)
 from math import atan2,cos,sin
 a=atan2(yy-y,xx-x)
 for da in [-.5,.5]:c.line(xx,yy,xx-7*cos(a+da),yy-7*sin(a+da))
 text(min(x,xx)+2,max(y,yy)+7,label,8)
def header(sub):
 text(24,H-33,'GOATS • RLCD 4.2” non touch + joystick digitale',18,True)
 text(24,H-55,sub,10)
 text(24,20,'V006 JOYSTICK TEST 01 • 04/12/2026 • GPIO = numero serigrafato, non posizione sul connettore',8)
header('Schema a blocchi — il dettaglio filo per filo è a pagina 2')
box(24,356,230,126,'GPS MG902 / M9N (modulo 5V)',['TX → GPIO1 (RX ESP32)','RX ← GPIO2 (TX ESP32)','VCC 5V • GND comune • logica 3,3V'])
box(304,178,224,304,'ESP32-S3 DevKitC-1 N16R8',['Flash 16MB / PSRAM 8MB','','LCD: CLK12, MOSI11, CS10','DC9, RST8, VCC da 3V3','','GNSS: RX1, TX2','','JOY: SU4 / GIÙ5 / SX6','DX15 / CENTRO7','','5V ingresso • 3V3 uscita','GND comune a tutti i moduli'])
box(578,356,240,126,'DISPLAY ST7306 300×400',['VCC 3,3V • GND comune','CLK12 / MOSI11 / CS10','DC9 / RST8 • TE non utilizzato'])
box(578,111,240,205,'JOYSTICK digitale 5 vie',['SU → GPIO4','GIÙ → GPIO5','SINISTRA → GPIO6','DESTRA → GPIO15','CENTRO → GPIO7','COM → GND','Contatti NO, attivi LOW','Nessun VCC per soli contatti'])
box(24,111,230,205,'ALIMENTAZIONE MH-CD42',['BAT → batteria + (Li-ion/LiPo 1S)','GND → batteria − e massa comune','VIN → ingresso ricarica 5V','OUT → bus 5V ESP32 + modulo GPS','','Display: dal 3V3 della DevKit','Non da OUT 5V e non da BAT','USB: una sola sorgente 5V'])
arrow(254,414,304,414,'UART')
arrow(528,414,578,414,'SPI + 3V3')
arrow(578,231,528,231,'5 segnali')
arrow(254,238,304,238,'5V',red)
para(24,91,'Tutte le masse devono essere comuni. Per flash USB scollegare OUT dal bus 5V del progetto, salvo isolamento verificato. Non parallellare direttamente OUT e USB.',790)
c.showPage()
header('Dettaglio collegamenti e comandi — nessuna microSD richiesta')
rows=[['MODULO / SEGNALE','ESP32-S3 / DESTINAZIONE'],['Display VCC / GND','3V3 / GND comune'],['Display CLK (SCK/SCL SPI)','GPIO12'],['Display DIN/SDA/MOSI','GPIO11'],['Display CS','GPIO10'],['Display DC/A0','GPIO9'],['Display RST/RES','GPIO8'],['Display TE','Non gestito (eventuale filo GPIO14)'],['GPS VCC / GND','5V modulo predisposto / GND'],['GPS TX → RX ESP','GPIO1'],['GPS RX ← TX ESP','GPIO2'],['Joystick SU','GPIO4'],['Joystick GIÙ','GPIO5'],['Joystick SINISTRA','GPIO6'],['Joystick DESTRA','GPIO15'],['Joystick CENTRO','GPIO7'],['Joystick COM','GND'],['MH-CD42 OUT / GND','Bus 5V / GND comune'],['MH-CD42 BAT','Batteria +, negativo a GND'],['MH-CD42 VIN','Ricarica 5V secondo modulo']]
table=Table(rows,colWidths=[218,260],rowHeights=[24]+[21]*19)
table.setStyle(TableStyle([('FONTNAME',(0,0),(-1,-1),'DV'),('FONTSIZE',(0,0),(-1,-1),9),('FONTNAME',(0,0),(-1,0),'DVB'),('BACKGROUND',(0,0),(-1,0),navy),('TEXTCOLOR',(0,0),(-1,0),white),('ROWBACKGROUNDS',(0,1),(-1,-1),[gray,white]),('GRID',(0,0),(-1,-1),.3,HexColor('#aab7c2')),('VALIGN',(0,0),(-1,-1),'MIDDLE')]))
table.wrapOn(c,500,500);table.drawOn(c,24,H-87-423)
y=H-92
for title,body in [('Comandi in racing','SINISTRA: DELTA.<br/>DESTRA: LAP TIME.<br/>CENTRO: menu sotto 3 km/h.'),('Comandi nei menu','SU/GIÙ: navigazione.<br/>CENTRO o DESTRA: conferma.<br/>SINISTRA: indietro / gara.<br/>Info GPS e circuiti: CENTRO/DX torna al menu.'),('Funzioni disponibili','Schermate DELTA/LAP TIME, Info GPS, elenco circuiti Manager in sola lettura e Info dispositivo. AUTO SESSION e GPS continuano.'),('Prima di saldare','Verificare il pinout del joystick con tester, a circuito spento: ogni direzione deve chiudere verso COM/GND. Non è compatibile con VRx/VRy analogici.'),('Livelli elettrici','GPIO solo a 3,3V. Un modulo joystick con VCC va verificato e alimentato a 3V3; a soli contatti non richiede VCC. Display mai a 5V. GPS 5V solo se previsto dal modulo.')]:
 text(530,y,title,11,True);y=para(530,y-10,body,286)-19
c.showPage();c.save()
print(p)
