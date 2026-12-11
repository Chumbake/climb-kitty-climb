"""Import title illustration to exact GBC tiles: <=8 palettes, 4 colors/tile.
The detailed concept is retained; title-native.png is the actual ROM artwork.
"""
from pathlib import Path
from itertools import combinations
import ast,json
import numpy as np
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
VERSION='V29'
SOURCE=ROOT/'art/title-v9/concept.png'
ART=ROOT/'art'/f'title-{VERSION.lower()}'
ART.mkdir(exist_ok=True)
im=Image.open(SOURCE).convert('RGB').resize((160,144),Image.Resampling.NEAREST)
# Hand-authored native footer guarantees readable prompt and version at 1x.
tree=ast.parse((ROOT/'tools/make_art.py').read_text())
raw=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='raw' for t in n.targets))
d=ImageDraw.Draw(im);d.rectangle((0,128,159,143),fill='#243653')
def text(label,x,y):
 for c in label:
  if c!=' ':
   for yy,row in enumerate(raw[c].split()):
    for xx,v in enumerate(row):
     if v=='1':im.putpixel((x+xx,y+yy),(255,242,205))
  x+=6
for y, label in [(129,'START SOLO'), (137,'SELECT 2-PLAYER')]:
 text(label,(160-(len(label)*6-1))//2,y)
text(VERSION,160-len(VERSION)*6,137)
# Quantize to twelve colors, snap to the hardware 15-bit color space.
q=im.quantize(colors=12,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
idx=np.array(q,dtype=np.int32);colors=np.array(q.getpalette()[:36],dtype=np.int32).reshape(12,3)
colors=(colors*31+127)//255;rgb=(colors*255+15)//31
combos=np.array(list(combinations(range(12),4)))
dist=((rgb[:,None,:]-rgb[None,:,:])**2).sum(axis=2)
err=dist[:,combos].min(axis=2).T
hist=np.stack([np.bincount(idx[y:y+8,x:x+8].ravel(),minlength=12) for y in range(0,144,8) for x in range(0,160,8)])
loss=hist@err.T
selected=[];best=np.full(360,np.inf)
for _ in range(8):
 k=int(np.minimum(best[:,None],loss).sum(axis=0).argmin());selected.append(k);best=np.minimum(best,loss[:,k])
for _ in range(8):
 assigned=loss[:,selected].argmin(axis=1)
 for slot in range(8):
  mask=assigned==slot
  if mask.any():selected[slot]=int(loss[mask].sum(axis=0).argmin())
assigned=loss[:,selected].argmin(axis=1);palettes=combos[selected]
native=np.zeros((144,160,3),dtype=np.uint8);tiles=[];tile_ids=[];attrs=[];tilecache={}
for cell,slot in enumerate(assigned):
 y=(cell//20)*8;x=(cell%20)*8;pal=palettes[slot]
 local=dist[idx[y:y+8,x:x+8]][:,:,pal].argmin(axis=2)
 native[y:y+8,x:x+8]=rgb[pal[local]]
 data=bytes(sum(((int(local[yy,xx])>>bit)&1)<<(7-xx) for xx in range(8)) for yy in range(8) for bit in (0,1))
 key=data
 if key not in tilecache:tilecache[key]=len(tiles);tiles.append(data)
 t=tilecache[key];tile_ids.append(t&255);attrs.append(int(slot)|(8 if t>=256 else 0))
assert len(tiles)<=360 and len(palettes)==8
Image.fromarray(native).save(ART/'title-native.png')
Image.fromarray(native).resize((640,576),Image.Resampling.NEAREST).save(ART/'title-preview.png')
def arr(name,vals,ctype='unsigned char'):
 return 'const '+ctype+' '+name+'[]={\n'+','.join(str(int(v)) for v in vals)+'\n};\n'
packed=[int(c[0])|(int(c[1])<<5)|(int(c[2])<<10) for pal in palettes for c in colors[pal]]
src='#pragma bank 255\n#include <gbdk/platform.h>\n#include <string.h>\n#include "palette.h"\n'
src+=arr('ck_title_tiles',b''.join(tiles))+arr('ck_title_map',tile_ids)+arr('ck_title_attrs',attrs)+arr('ck_title_palettes',packed,'unsigned short')
src+='''void ck_load_title(void) BANKED {
 DISPLAY_OFF;
 LCDC_REG &= ~LCDCF_BG8000;
 VBK_REG=0;
 set_bkg_data(0,128,ck_title_tiles);
'''
n=len(tiles)
if n>128:src+=f' set_bkg_data(128,{min(n-128,128)},ck_title_tiles+2048);\n'
if n>256:src+=f' VBK_REG=1;set_bkg_data(0,{n-256},ck_title_tiles+4096);\n'
src+=''' VBK_REG=1;set_win_tiles(0,0,20,18,ck_title_attrs);
 VBK_REG=0;set_win_tiles(0,0,20,18,ck_title_map);
 memcpy(BkgPalette,ck_title_palettes,64);set_bkg_palette(0,8,ck_title_palettes);
 DISPLAY_ON;
}
'''
(ROOT/'plugins/kitten/engine/src/core/kitten_title.c').write_text(src)
(ART/'conversion.json').write_text(json.dumps(dict(version=VERSION,width=160,height=144,uniqueTiles=n,paletteCount=8,colorsPerTile=4,source='../title-v9/concept.png',native='title-native.png',method='nearest native sampling, twelve source colors, eight optimized four-color tile palettes, no dithering'),indent=2)+'\n')
print(f'{VERSION}: {n} unique tiles, 8 palettes, exact 160x144')
