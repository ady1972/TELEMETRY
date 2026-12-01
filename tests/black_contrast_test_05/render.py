from pathlib import Path
import re,tempfile,subprocess
from PIL import Image
r=Path(__file__).resolve().parents[2];b=r/'firmware/rlcd-42-3-colori';d=b/'BLACK_CONTRAST_TEST_05';s=(d/'components/goats_spi_diag/goats_spi_diag.cpp').read_text();main=(b/'.esphome/build/goats-black-contrast-05/src/main.cpp').read_text();sizes=[13,16,20,28,36,42,44,52,60,64,72,78,82]
with tempfile.TemporaryDirectory() as tmp:
 t=Path(tmp);data=[];init=[]
 for size in sizes:
  args=re.search(r'new\(f'+str(size)+r'\) font::Font\(([^;]+)\);',main).group(1);name=args.split(',')[0]
  glyph=re.search(r'static const font::Glyph '+name+r'\[\] = .*?;',main).group(0);name=re.search(r'\((\w+) \+ 0\)',glyph).group(1)
  bitmap=re.search(r'(?:static )?constexpr uint8_t '+name+r'\[\].*?= \{.*?\};',main,re.S).group(0).replace('PROGMEM','');data.extend([bitmap,glyph]);init.append(f'static font::Font f{size}({args});')
 (t/'glyphs.h').write_text('\n'.join(data+init)+'\nfont::Font *fonts[]={'+','.join('&f'+str(v) for v in sizes)+'};')
 code='''#include "graphics.h"
using namespace esphome;
#include "glyphs.h"
struct GoatsSpiDiag{uint8_t framebuffer_[30000]{};font::Font *fonts_[13];
struct Canvas:display::Display{GoatsSpiDiag *owner;Canvas(GoatsSpiDiag*p):owner(p){}void draw_pixel_at(int x,int y,Color c)override{owner->raw_pixel_(x,y,c.is_red()?1:c.is_on()?3:2);display::Display::draw_pixel_at(x,y,c);}}canvas_{this};
GoatsSpiDiag(){std::copy(std::begin(::fonts),std::end(::fonts),fonts_);}void raw_pixel_(int,int,uint8_t);void contrast_draw_();};
'''+s[s.index('void GoatsSpiDiag::raw_pixel_('):s.index('void GoatsSpiDiag::flicker_draw_()')]+'''
int main(int argc,char**argv){assert(argc==2);GoatsSpiDiag c;c.contrast_draw_();assert(c.canvas_.has("NERO SU BIANCO")&&c.canvas_.has("BIANCO SU NERO")&&c.canvas_.has("ROSSO SU BIANCO"));
auto pixel=[&](int x,int y){int px=299-y,py=x,i=(py/2)*150+px/2,k=7-((px&1)*4+(py&1));return 2*((c.framebuffer_[i]>>k)&1)+((c.framebuffer_[i]>>(k-2))&1);};
assert(pixel(10,80)==3&&pixel(210,80)==3);assert(pixel(10,120)==2&&pixel(210,120)==0);assert(pixel(10,205)==1&&pixel(210,205)==2);
for(int y=65;y<115;y++)for(int x=7;x<193;x++)assert(pixel(x,y)==3&&pixel(x+200,y)==3);
std::ofstream out(argv[1],std::ios::binary);out<<"P6\\n400 300\\n255\\n";
for(int y=0;y<300;y++)for(int x=0;x<400;x++){int px=299-y,py=x,i=(py/2)*150+px/2,k=7-((px&1)*4+(py&1));unsigned v=2*((c.framebuffer_[i]>>k)&1)+((c.framebuffer_[i]>>(k-2))&1);
// 00 is intentionally unknown optically: shown blue in software preview.
if(x>=202&&x<398&&y>=24){if(v==0)v=2;else if(v==2)v=1;else if(v==1)v=0;}
if(v==3)out.write("\\0\\0\\0",3);else if(v==2)out.write("\\377\\377\\377",3);else if(v==1)out.write("\\377\\0\\0",3);else out.write("\\0\\0\\377",3);}}
'''
 (t/'scene.cpp').write_text(code);subprocess.run(['g++','-std=c++17','-I'+str(t),'-I'+str(r/'tests/diag3_rc33_step3h_racing'),str(t/'scene.cpp'),'-o',str(t/'scene')],check=True)
 subprocess.run([str(t/'scene'),str(t/'scene.ppm')],check=True);Image.open(t/'scene.ppm').save(d/'PREVIEW.png')
print('PASS: static scene and text rendered with real ESPHome glyphs; actual raw 2bpp codes verified in both panels; preview uses each proposed palette, not predicted optical output')
