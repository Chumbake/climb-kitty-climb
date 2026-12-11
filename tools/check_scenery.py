"""Decode shipped scenery tiles/maps/flip flags and compare to source PNGs."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import re,json
R=Path(__file__).resolve().parents[1];A=R/'art/scenery-v21'
s=(R/'plugins/kitten/engine/src/core/kitten_scenery.c').read_text()
def array(name):return list(map(int,re.search(name+r'\[\]=\{([\d,]+)\}',s)[1].split(',')))
data=array('scenery_data');maps=array('scenery_maps');attrs=array('scenery_attrs');colors=array('scenery_colors')
slots=json.loads((A/'allocation.json').read_text())['slots'];inverse={tuple(v):i for i,v in enumerate(slots)}
assert len(slots)==55 and not any(t==43 and bank==0 for t,bank in slots)
assert not any(bank and t<=232 for t,bank in slots)
names=['ROOFTOPS','CITY','MOUNTAINS','HIGH SKY','ORBIT','MOON','SPACE STATION','DEEP SPACE'];crops=[112,112,80,72,112,32,40,32]
sheet=Image.new('RGB',(992,704),'#172331');draw=ImageDraw.Draw(sheet);font=ImageFont.load_default(size=16)
for stage in range(8):
 im=Image.new('RGB',(112,256))
 for cell in range(448):
  attr=attrs[stage*448+cell];assert attr&7==6
  idx=inverse[(maps[stage*448+cell],attr&8)];start=stage*880+idx*16
  for y in range(8):
   for x in range(8):
    xx=7-x if attr&32 else x;yy=7-y if attr&64 else y
    lo,hi=data[start+yy*2:start+yy*2+2];v=((lo>>(7-xx))&1)|(((hi>>(7-xx))&1)<<1);c=colors[stage*4+v]
    im.putpixel((cell%14*8+x,cell//14*8+y),tuple((((c>>shift)&31)*255+15)//31 for shift in (0,5,10)))
 assert im.tobytes()==Image.open(A/f'{stage}.png').convert('RGB').tobytes(),stage
 x=12+stage%4*248;y=8+stage//4*352
 draw.text((x,y),names[stage],font=font,fill='#ffffff');draw.text((x,y+22),f'{stage*100}-{stage*100+99} m' if stage<7 else '700 m and higher',font=font,fill='#acbdcf')
 sheet.paste(im.crop((0,crops[stage],112,crops[stage]+144)).resize((224,288),Image.Resampling.NEAREST),(x,y+48))
sheet.save(A/'all-stages.png');print('PASS: all 8 native panoramas round-trip, fixed55 tile budget, no HUD/furniture VRAM overlap')
