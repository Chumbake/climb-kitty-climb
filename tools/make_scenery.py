"""Static low-contrast native panoramas; 55 reusable VRAM tiles per stage."""
from pathlib import Path
from PIL import Image,ImageDraw
import json
R=Path(__file__).resolve().parents[1];OUT=R/'art/scenery-v21';OUT.mkdir(exist_ok=True)
palettes=[[(12,24,30),(14,25,30),(16,26,30),(19,27,30)],[(10,19,28),(12,21,28),(14,22,28),(17,24,29)],[(12,22,27),(13,23,27),(15,24,28),(18,26,29)],[(8,12,23),(10,14,24),(12,16,25),(15,19,27)],[(3,5,13),(5,8,16),(7,11,19),(10,15,22)],[(2,3,10),(5,7,14),(8,11,18),(12,15,22)],[(2,2,8),(4,6,12),(7,10,16),(11,14,20)],[(1,1,6),(4,4,11),(7,7,16),(11,11,21)]]
names=['ROOFTOPS','CITY','MOUNTAINS','HIGH SKY','ORBIT','MOON','SPACE BASE','DEEP SPACE']
slots=[(t,0) for t in [41,42,44,45,46,47,48]+list(range(231,256))]+[(t,8) for t in range(233,256)]
def encode(im):return bytes(sum(((im.getpixel((x,y))>>bit)&1)<<(7-x) for x in range(8)) for y in range(8) for bit in (0,1))
def flipped(im,f):
 if f&1:im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
 if f&2:im=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
 return im
alltiles=[];allmaps=[];allattrs=[];counts=[]
for stage in range(8):
 im=Image.new('P',(112,256),0);d=ImageDraw.Draw(im)
 if stage<4:
  for x,y in [(8,24),(64,72),(24,168),(76,208)]:
   d.ellipse((x,y,x+24,y+7),fill=1);d.ellipse((x+6,y-4,x+17,y+5),fill=1)
 if stage==0:
  for x,y,w in [(0,220,24),(32,232,24),(72,208,24),(96,224,16)]:
   d.rectangle((x,y,x+w-1,255),fill=1);d.polygon([(x-2,y),(x+w//2,y-10),(x+w+1,y)],fill=2)
 elif stage==1:
  for x,y,w in [(0,176,16),(20,216,24),(48,192,16),(68,160,24),(96,200,16)]:
   d.rectangle((x,y,x+w-1,255),fill=1);d.line((x+w//2,y-12,x+w//2,y),fill=2)
   for yy in range(y+8,256,16):
    for xx in range(x+4,x+w-3,8):d.rectangle((xx,yy,xx+1,yy+3),fill=2)
 elif stage==2:
  d.polygon([(0,192),(32,128),(48,160),(80,96),(111,158),(111,255),(0,255)],fill=1)
  d.polygon([(24,144),(32,128),(40,144),(32,140)],fill=2)
  d.polygon([(72,112),(80,96),(88,112),(80,108)],fill=2)
  d.polygon([(0,255),(24,207),(40,239),(64,191),(96,255)],fill=2)
 elif stage==3:
  d.ellipse((32,96,88,116),fill=1);d.ellipse((48,88,72,112),fill=1)
  d.ellipse((-16,196,72,220),fill=1);d.ellipse((8,184,40,212),fill=1)
 else:
  for x,y in [(12,12),(84,36),(36,76),(100,124),(20,180),(68,228)]:d.point((x,y),2)
  if stage==4:
   d.ellipse((-16,160,128,304),fill=1);d.ellipse((-10,166,122,298),fill=2)
   d.polygon([(0,189),(18,178),(37,186),(30,202),(52,208),(45,225),(22,215),(12,204)],fill=1)
   d.polygon([(67,185),(83,178),(105,190),(94,211),(78,203)],fill=1)
  elif stage==5:
   d.ellipse((24,64,88,128),fill=2)
   for box in [(36,78,50,92),(60,98,78,116),(62,76,70,84),(40,110,48,118)]:d.ellipse(box,fill=1)
   d.arc((27,67,85,125),100,260,fill=3,width=2)
  elif stage==6:
   # Station silhouette: central hub, narrow trusses, large photovoltaic wings.
   d.polygon([(48,96),(56,88),(64,96),(64,112),(56,120),(48,112)],fill=2)
   d.line((16,104,96,104),fill=2,width=2)
   for x in [8,76]:
    d.polygon([(x,88),(x+24,96),(x+24,128),(x,120)],fill=1)
    for k in [8,16]:d.line((x+k,91+k//3,x+k,122+k//3),fill=2)
    d.line((x,104,x+24,112),fill=2)
   d.line((56,88,56,72),fill=2);d.arc((48,66,64,78),0,180,fill=3)
  else:
   d.ellipse((30,60,78,108),fill=2)
   d.arc((18,72,90,96),0,360,fill=1,width=3)

   d.ellipse((80,184,104,208),fill=1);d.arc((82,186,102,206),110,260,fill=2)
 lookup={};tiles=[];mp=[];at=[]
 for yy in range(32):
  for xx in range(14):
   tile=im.crop((xx*8,yy*8,xx*8+8,yy*8+8));key=encode(tile)
   if key not in lookup:
    idx=len(tiles);tiles.append(key)
    for f in range(4):lookup.setdefault(encode(flipped(tile,f)),(idx,(32 if f&1 else 0)|(64 if f&2 else 0)))
   idx,flip=lookup[key];assert idx<55,(names[stage],len(tiles))
   t,bank=slots[idx];mp.append(t);at.append(6|bank|flip)
 counts.append(len(tiles));alltiles.extend(b''.join(tiles)+bytes((55-len(tiles))*16));allmaps.extend(mp);allattrs.extend(at)
 rgb=Image.new('RGB',im.size);rgb.putdata([tuple((v*255+15)//31 for v in palettes[stage][c]) for c in im.get_flattened_data()]);rgb.save(OUT/(str(stage)+'.png'))
def arr(name,data,typ='unsigned char'):return 'const '+typ+' '+name+'[]={'+','.join(map(str,data))+'};\n'
src='#pragma bank 255\n#include <gbdk/platform.h>\n#include <string.h>\n#include "palette.h"\n'
src+=arr('scenery_data',alltiles)+arr('scenery_maps',allmaps)+arr('scenery_attrs',allattrs)
src+=arr('scenery_colors',[c[0]|(c[1]<<5)|(c[2]<<10) for p in palettes for c in p],'unsigned short')
src+=(R/'tools/scenery_runtime.c').read_text()
(R/'plugins/kitten/engine/src/core/kitten_scenery.c').write_text(src)
(OUT/'allocation.json').write_text(json.dumps(dict(uniqueTiles=counts,slots=slots),indent=2));print(dict(zip(names,counts)))
