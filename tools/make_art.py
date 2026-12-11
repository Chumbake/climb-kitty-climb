"""Deterministic native 2bpp artwork; run with Pillow. No raster resizing."""
from PIL import Image, ImageDraw
from pathlib import Path
import json, uuid, difflib
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'plugins/kitten/engine/include'
C=['#ffffff','#f5f5f2','#929aa5','#292e38']

def img(w,h):return Image.new('P',(w,h),0)
def drawcat(pose):
 im=img(16,16);d=ImageDraw.Draw(im)
 bob=1 if pose in (2,4,6,7,10) else 0
 # curly striped tail, compact body and prominent ears
 d.line([(4,10+bob),(1,9+bob),(0,6+bob),(1,4+bob)],fill=3,width=2)
 d.point((1,6+bob),fill=1)
 d.ellipse((3,7+bob,12,13+bob),fill=3);d.ellipse((4,8+bob,11,12+bob),fill=2)
 d.polygon([(8,6+bob),(7,1+bob),(10,3+bob),(13,1+bob),(15,5+bob),(15,10+bob),(10,11+bob),(7,9+bob)],fill=3)
 d.polygon([(8,5+bob),(8,3+bob),(10,5+bob),(13,3+bob),(14,6+bob),(14,9+bob),(10,10+bob),(8,8+bob)],fill=2)
 d.polygon([(10,8+bob),(14,8+bob),(14,9+bob),(11,10+bob),(10,9+bob)],fill=1)
 d.line((10,11+bob,10,12+bob),fill=1)
 for x in [9,11,13]:d.line((x,5+bob,x,6+bob),fill=3)
 d.point((10,5+bob),3);d.point((12,5+bob),3)
 if pose==1:d.line((12,7+bob,14,7+bob),fill=3)
 elif pose==11:d.line((12,7+bob,14,8+bob),fill=3);d.point((14,7+bob),3)
 else:d.rectangle((12,7+bob,13,8+bob),fill=3);d.point((13,7+bob),1)
 d.point((15,9+bob),3)
 for x in [5,8]:d.line((x,8+bob,x+1,10+bob),fill=3)
 if pose in (3,5):legs=[(4,13,3,15),(10,13,12,15)]
 elif pose in (4,6):legs=[(5,13,7,14),(10,13,9,15)]
 elif pose in (8,9):legs=[(4,12,3,13),(10,12,13,13)]
 else:legs=[(5,12+bob,5,15),(10,12+bob,10,15)]
 for leg in legs:d.line(leg,fill=3,width=2)
 if pose==2:d.point((1,3),3)
 return im
cats=[drawcat(i) for i in range(12)]
# 32x16 objects, four tiles wide; shapes have clear individual silhouettes.
objects=[]
for k in range(8):
 im=img(32,16);d=ImageDraw.Draw(im)
 if k==0: # carton
  d.rectangle((0,0,23,15),fill=3);d.rectangle((1,1,22,14),fill=2);d.line((0,5,23,5),fill=3);d.rectangle((10,1,13,14),fill=1);d.line((11,7,11,10),fill=3)
 elif k==1: # sofa
  d.rounded_rectangle((2,0,29,13),radius=3,fill=3);d.rectangle((4,2,27,9),fill=2);d.line((16,2,16,8),fill=3);d.rectangle((0,6,31,13),fill=3);d.rectangle((2,7,29,11),fill=1);d.rectangle((3,14,5,15),fill=3);d.rectangle((26,14,28,15),fill=3)
 elif k==2: # fridge
  d.rectangle((0,0,15,15),fill=3);d.rectangle((1,1,14,14),fill=1);d.line((1,6,14,6),fill=3);d.line((3,2,3,4),fill=3);d.line((3,8,3,11),fill=3)
 elif k==3: # piano
  d.rectangle((0,0,31,13),fill=3);d.rectangle((2,1,29,6),fill=2);d.rectangle((1,8,30,11),fill=1)
  for x in range(3,30,4):d.line((x,8,x,10),fill=3)
  d.rectangle((2,13,4,15),fill=3);d.rectangle((27,13,29,15),fill=3)
 elif k==4: # car
  d.polygon([(0,7),(5,6),(9,0),(22,0),(27,6),(31,8),(31,13),(0,13)],fill=3);d.rectangle((2,8,29,11),fill=2);d.polygon([(10,2),(14,2),(14,5),(8,5)],fill=1);d.polygon([(17,2),(21,2),(24,5),(17,5)],fill=1)
  for x in (6,24):d.ellipse((x-3,10,x+3,15),fill=3);d.point((x,13),1)
 elif k==5: # vending machine
  d.rectangle((0,0,23,15),fill=3);d.rectangle((1,1,22,14),fill=2);d.rectangle((3,2,14,10),fill=3)
  for y in (3,7):
   for x in (4,8,12):d.rectangle((x,y,x+1,y+2),fill=1)
  d.rectangle((17,3,20,6),fill=1);d.rectangle((5,12,14,13),fill=3)
 elif k==6: # potted plant
  d.rectangle((0,14,15,15),fill=3);d.polygon([(3,8),(12,8),(10,14),(5,14)],fill=2);d.line((8,1,8,9),fill=3);d.ellipse((0,1,7,5),fill=3);d.ellipse((9,0,15,5),fill=3);d.line((2,3,6,4),fill=1);d.line((10,3,13,2),fill=1)
 else: # milk crate
  d.rectangle((0,0,23,15),fill=3);d.rectangle((1,1,22,14),fill=1);d.rectangle((3,3,20,12),fill=2);d.line((3,3,20,12),fill=3);d.line((20,3,3,12),fill=3)
 objects.append(im)
# Compact, bottom-aligned collision profiles; at most eight BG tiles and
# four 8x16 hardware sprites per object, including the tall fridge.
profiles=[[1,1],[2,1,1,2],[4,4],[2,2,2,1],[1,2,2,1],[2,2,2],[2,3],[1,1,1]]
objects[0]=objects[0].crop((0,8,16,16))
im=img(16,32);d=ImageDraw.Draw(im)
d.rectangle((0,0,15,31),fill=3);d.rectangle((1,1,14,30),fill=1);d.line((1,11,14,11),fill=3);d.line((3,4,3,8),fill=3);d.line((3,15,3,22),fill=3)
objects[2]=im
im=img(16,24);d=ImageDraw.Draw(im)
d.rectangle((0,16,15,23),fill=3);d.rectangle((2,17,13,22),fill=2);d.line((10,3,10,17),fill=3)
d.ellipse((8,0,15,8),fill=3);d.ellipse((0,8,9,14),fill=3);d.line((9,3,13,5),fill=1);d.line((2,10,6,12),fill=1)
objects[6]=im
objects[7]=objects[7].crop((0,8,24,16))
# Five compact additions, each with its own physical upper silhouette.
profiles.extend([[2,2],[2,2,1],[1,2,2],[4,4],[2,2,1,1]])
im=img(16,16);d=ImageDraw.Draw(im);d.rounded_rectangle((0,1,15,14),radius=3,fill=3);d.rectangle((2,3,13,12),fill=2);d.line((4,3,11,3),fill=3);d.rectangle((12,5,15,7),fill=1);d.rectangle((2,15,4,15),fill=3);d.rectangle((11,15,13,15),fill=3);objects.append(im)
im=img(24,16);d=ImageDraw.Draw(im);d.rectangle((0,0,15,14),fill=3);d.rectangle((2,2,12,10),fill=1);d.rectangle((3,3,11,9),fill=2);d.rectangle((16,8,23,14),fill=3);d.point((18,10),1);d.point((21,12),1);d.line((3,15,20,15),fill=3);objects.append(im)
im=img(24,16);d=ImageDraw.Draw(im);d.rectangle((8,0,23,15),fill=3);d.rectangle((9,2,22,12),fill=2);d.line((8,14,23,14),fill=1);d.rectangle((0,8,7,15),fill=3);d.rectangle((2,10,5,13),fill=2);d.polygon([(12,6),(15,4),(18,6),(15,8)],fill=1);d.polygon([(11,6),(10,4),(10,8)],fill=1);d.point((17,6),3);d.line((20,12,20,7),fill=3);d.line((20,10,18,9),fill=3);d.point((13,2),1);objects.append(im)
im=img(16,32);d=ImageDraw.Draw(im);d.rounded_rectangle((1,0,14,31),radius=3,fill=3);d.rectangle((3,2,12,28),fill=2);d.ellipse((3,2,12,11),fill=1);d.line((8,4,8,7),fill=3);d.line((8,7,10,7),fill=3);d.rectangle((5,14,10,26),fill=3);d.line((8,15,8,22),fill=1);d.ellipse((6,22,10,26),fill=1);objects.append(im)
im=img(32,16);d=ImageDraw.Draw(im);d.polygon([(0,7),(2,0),(13,0),(16,8),(31,8),(31,13),(0,13)],fill=3);d.rectangle((3,2,10,6),fill=1);d.rectangle((2,9,29,11),fill=2);d.line((17,7,30,7),fill=3);d.line((14,2,14,7),fill=3)
for xx in (6,25):d.ellipse((xx-3,10,xx+3,15),fill=3);d.point((xx,13),1)
objects.append(im)
for k,profile in enumerate(profiles):
 w=len(profile)*8;h=max(profile)*8;im=objects[k].crop((0,0,w,h))
 # Match the stepped upper edge in the picture to its solid tile footprint.
 for col,height in enumerate(profile):
  for yy in range(h-height*8):
   for xx in range(col*8,col*8+8):im.putpixel((xx,yy),0)
 objects[k]=im
base_profiles=profiles
variants=[]
for orientation in range(4):
 for original in objects:
  variants.append(original if orientation==0 else original.transpose([Image.Transpose.ROTATE_180,Image.Transpose.ROTATE_90,Image.Transpose.ROTATE_270][orientation-1]))
profiles=[]
for im in variants:
 profile=[]
 for col in range(im.width//8):
  top=next((yy for yy in range(im.height) if any(im.getpixel((xx,yy)) for xx in range(col*8,col*8+8))),im.height-1)
  profile.append((im.height-top+7)//8)
 profiles.append(profile)
# Font uses hand-encoded 5x7 glyphs, no host font dependence.
glyphs={' ':['00000']*7}
raw={'A':'01110 10001 10001 11111 10001 10001 10001','B':'11110 10001 10001 11110 10001 10001 11110','C':'01111 10000 10000 10000 10000 10000 01111','D':'11110 10001 10001 10001 10001 10001 11110','E':'11111 10000 10000 11110 10000 10000 11111','F':'11111 10000 10000 11110 10000 10000 10000','G':'01111 10000 10000 10111 10001 10001 01111','H':'10001 10001 10001 11111 10001 10001 10001','I':'11111 00100 00100 00100 00100 00100 11111','J':'00111 00010 00010 00010 10010 10010 01100','K':'10001 10010 10100 11000 10100 10010 10001','L':'10000 10000 10000 10000 10000 10000 11111','M':'10001 11011 10101 10101 10001 10001 10001','N':'10001 11001 10101 10011 10001 10001 10001','O':'01110 10001 10001 10001 10001 10001 01110','P':'11110 10001 10001 11110 10000 10000 10000','Q':'01110 10001 10001 10001 10101 10010 01101','R':'11110 10001 10001 11110 10100 10010 10001','S':'01111 10000 10000 01110 00001 00001 11110','T':'11111 00100 00100 00100 00100 00100 00100','U':'10001 10001 10001 10001 10001 10001 01110','V':'10001 10001 10001 10001 10001 01010 00100','W':'10001 10001 10001 10101 10101 10101 01010','X':'10001 10001 01010 00100 01010 10001 10001','Y':'10001 10001 01010 00100 00100 00100 00100','Z':'11111 00001 00010 00100 01000 10000 11111','0':'01110 10001 10011 10101 11001 10001 01110','1':'00100 01100 00100 00100 00100 00100 01110','2':'01110 10001 00001 00010 00100 01000 11111','3':'11110 00001 00001 01110 00001 00001 11110','4':'00010 00110 01010 10010 11111 00010 00010','5':'11111 10000 10000 11110 00001 00001 11110','6':'01110 10000 10000 11110 10001 10001 01110','7':'11111 00001 00010 00100 01000 01000 01000','8':'01110 10001 10001 01110 10001 10001 01110','9':'01110 10001 10001 01111 00001 00001 01110','!':'00100 00100 00100 00100 00100 00000 00100','-':'00000 00000 00000 11111 00000 00000 00000','+':'01010 11111 11111 11111 01110 00100 00000','/':'00001 00010 00010 00100 01000 01000 10000'}
for c,r in raw.items():glyphs[c]=r.split()
chars=' ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!-+/'
bg=[]
for c in chars:
 im=img(8,8)
 for y,row in enumerate(glyphs[c]):
  for x,v in enumerate(row):
   if v=='1':im.putpixel((x+1,y),3)
 bg.append(im)
FONT=len(bg)
# sky, clouds, ground, architecture and stars in reusable 8x8 cells
for k in range(8):
 im=img(8,8);d=ImageDraw.Draw(im)
 if k==1:d.ellipse((0,3,7,6),fill=1);d.ellipse((2,1,5,6),fill=1)
 if k==2:d.rectangle((0,0,7,7),fill=2);d.line((0,0,7,0),fill=1);d.line((0,7,7,7),fill=3);d.point((2,4),3)
 if k==3:d.rectangle((0,0,7,7),fill=2);d.rectangle((2,2,3,4),fill=1);d.rectangle((6,2,7,4),fill=1)
 if k==4:d.polygon([(0,7),(4,0),(7,7)],fill=2);d.polygon([(2,4),(4,0),(6,4)],fill=1)
 if k==5:d.point((3,3),1);d.point((4,3),1);d.point((3,4),1)
 if k==6:d.ellipse((0,0,7,7),fill=1);d.ellipse((2,1,5,4),fill=2)
 if k==7:d.rectangle((0,2,7,5),fill=2);d.line((3,0,3,7),fill=1)
 bg.append(im)
OBJ=len(bg)
object_sprites=[]
for im in objects:
 cells=[]
 for y in range(im.height//8):
  for x in range(im.width//8):cells.append(im.crop((x*8,y*8,x*8+8,y*8+8)))
 bg.extend(cells+[img(8,8)]*(8-len(cells)))
# Each held bonus has its own 16x16 native image, also exported separately.
BONUS=len(bg)
icons=[]
for kind in range(6):
 im=img(16,16);d=ImageDraw.Draw(im)
 if kind==0: # hard hat
  d.ellipse((3,3,12,12),fill=3);d.ellipse((4,4,11,11),fill=1);d.rectangle((1,10,14,12),fill=3);d.line((2,11,13,11),fill=1);d.line((7,4,7,9),fill=3)
 elif kind==1: # milk bottle
  d.rectangle((6,1,10,3),fill=1);d.polygon([(5,4),(11,4),(13,7),(13,14),(3,14),(3,7)],fill=3);d.rectangle((4,8,12,13),fill=1);d.line((6,9,6,12),fill=2);d.line((8,10,8,12),fill=2);d.line((10,9,10,12),fill=2)
 elif kind==2: # slim rocket: five-pixel fuselage, small fins, long flame
  d.polygon([(8,0),(10,4),(10,11),(6,11),(6,4)],fill=3);d.rectangle((7,4,9,10),fill=1);d.rectangle((7,5,8,6),fill=2);d.polygon([(6,8),(4,12),(6,11)],fill=3);d.polygon([(10,8),(12,12),(10,11)],fill=3);d.line((7,12,8,15),fill=1);d.line((9,12,8,15),fill=1)
 elif kind==3: # speed boot and motion trails
  d.polygon([(7,3),(12,3),(11,9),(14,10),(14,13),(5,13),(5,9),(7,8)],fill=3);d.polygon([(8,4),(11,4),(10,10),(13,11),(13,12),(6,12),(6,10),(8,9)],fill=1);d.line((0,5,4,5),fill=3);d.line((1,8,4,8),fill=1);d.line((0,11,3,11),fill=3)
 elif kind==4: # feather
  d.ellipse((4,1,12,10),fill=3);d.ellipse((5,2,11,9),fill=1);d.line((3,14,10,4),fill=3);d.line((5,10,10,10),fill=2);d.line((7,7,11,7),fill=2)
 else: # curse skull for active-effect reference; never a held inventory item
  d.ellipse((3,1,12,11),fill=3);d.rectangle((5,9,10,13),fill=3);d.rectangle((5,5,6,7),fill=0);d.rectangle((9,5,10,7),fill=0);d.point((8,9),0);d.line((7,11,7,13),fill=0);d.line((9,11,9,13),fill=0)
 icons.append(im)
 for y in range(2):
  for x in range(2):bg.append(im.crop((x*8,y*8,x*8+8,y*8+8)))
EDGE=len(bg)
im=img(8,8);d=ImageDraw.Draw(im);d.line((0,0,0,7),fill=1);d.line((1,0,1,7),fill=2);bg.append(im)
LINE=len(bg)
im=img(8,8);d=ImageDraw.Draw(im);d.line((0,3,7,3),fill=1);d.line((0,4,7,4),fill=2);bg.append(im)
# Settling is visual only: top eight pixels compress by one pixel; collision never moves.
SETTLE=len(bg)
for original,profile in zip(objects,base_profiles):
 for col in range(4):
  tile=img(8,8)
  if col<len(profile):
   top=original.height-profile[col]*8
   for yy in range(1,8):
    for xx in range(8):tile.putpixel((xx,yy),original.getpixel((col*8+xx,top+yy-1)))
  bg.append(tile)
# Fixed eight-tile slots; sprite ordering is column then vertical 16px pair.
spr=[]
for im in cats:
 for x in range(2):
  for y in range(2):spr.append(im.crop((x*8,y*8,x*8+8,y*8+8)))
object_sprites=[]
for im in variants:
 cells=[]
 for x in range(im.width//8):
  for y in range((im.height+15)//16*2):cells.append(im.crop((x*8,y*8,x*8+8,y*8+8)))
 object_sprites.extend(cells+[img(8,8)]*(8-len(cells)))
spr.extend([img(8,8)]*16)
BAL=len(spr)
im=img(16,16);d=ImageDraw.Draw(im);d.ellipse((2,0,13,10),fill=3);d.ellipse((3,1,12,8),fill=2);d.line((5,2,5,4),fill=1);d.line((7,10,9,13),fill=3);d.rectangle((5,13,10,15),fill=1)
for x in range(2):
 for y in range(2):spr.append(im.crop((x*8,y*8,x*8+8,y*8+8)))
WARN=len(spr)
for y in range(2):
 im=img(8,8);d=ImageDraw.Draw(im)
 if y==0:d.rectangle((0,0,7,2),fill=1);d.line((0,3,3,6),fill=3);d.line((4,3,7,6),fill=3)
 spr.append(im)
HAT=len(spr)
im=img(8,16);d=ImageDraw.Draw(im);d.ellipse((1,0,6,5),fill=3);d.ellipse((2,1,5,4),fill=1);d.rectangle((0,4,7,5),fill=2);d.line((0,5,7,5),fill=3)
spr.extend([im.crop((0,0,8,8)),im.crop((0,8,8,16))])
DUST=len(spr)
for phase in range(2):
 im=img(8,16);d=ImageDraw.Draw(im)
 if phase==0:d.ellipse((0,3,4,7),fill=2);d.ellipse((3,1,7,6),fill=2)
 else:d.line((0,4,2,3),fill=2);d.point((5,1),2);d.line((5,6,7,5),fill=2)
 spr.extend([im.crop((0,0,8,8)),im.crop((0,8,8,16))])
LOST_HEART=len(spr)
im=img(8,16);d=ImageDraw.Draw(im);d.polygon([(0,1),(2,0),(3,2),(5,0),(7,1),(7,4),(3,8),(0,4)],fill=1);d.line((3,2,4,4),fill=0);d.line((4,4,3,6),fill=0)
spr.extend([im.crop((0,0,8,8)),im.crop((0,8,8,16))])
def encode(tiles):
 out=[]
 for im in tiles:
  for y in range(8):
   for bit in (0,1):out.append(sum(((im.getpixel((x,y))>>bit)&1)<<(7-x) for x in range(8)))
 return out
def arr(name,vals):return 'const unsigned char '+name+'[] = {\n'+','.join(str(v) for v in vals)+'\n};\n'
small_rows={
'A':'010 101 111 101 101','B':'110 101 110 101 110','C':'011 100 100 100 011',
'D':'110 101 101 101 110','E':'111 100 110 100 111','F':'111 100 110 100 100',
'G':'011 100 101 101 011','H':'101 101 111 101 101','I':'111 010 010 010 111',
'J':'001 001 001 101 010','K':'101 101 110 101 101','L':'100 100 100 100 111',
'M':'101 111 111 101 101','N':'101 111 111 111 101','O':'010 101 101 101 010',
'P':'110 101 110 100 100','Q':'010 101 101 111 011','R':'110 101 110 101 101',
'S':'011 100 010 001 110','T':'111 010 010 010 010','U':'101 101 101 101 111',
'V':'101 101 101 101 010','W':'101 101 111 111 101','X':'101 101 010 101 101',
'Y':'101 101 010 010 010','Z':'111 001 010 100 111'}
small_font=[int(row,2) for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' for row in small_rows[c].split()]
(OUT/'kitten_art.h').write_text('// Generated by tools/make_art.py\n#define CK_SKY '+str(FONT)+'\n#define CK_OBJECT '+str(OBJ)+'\n#define CK_BALLOON '+str(BAL)+'\n#define CK_WARNING '+str(WARN)+'\n#define CK_HAT '+str(HAT)+'\n#define CK_BONUS '+str(BONUS)+'\n#define CK_HUD_EDGE '+str(EDGE)+'\n#define CK_HUD_LINE '+str(LINE)+'\n#define CK_SETTLE '+str(SETTLE)+'\n#define CK_DUST '+str(DUST)+'\n#define CK_LOST_HEART '+str(LOST_HEART)+'\n#define CK_BG_COUNT '+str(len(bg))+'\n#define CK_SPR_COUNT '+str(len(spr))+'\n'+'#define CK_OBJECT_COUNT '+str(len(variants))+'\n'+'#define ck_object_widths ((const unsigned char *)0xB000)\n#define ck_object_heights ((const unsigned char *)0xB034)\n#define ck_object_profiles ((const unsigned char *)0xB068)\n#define ck_object_top_cols ((const unsigned char *)0xB138)\n#define ck_object_bg_tiles ((const unsigned char *)0xB2D8)\n#define ck_object_bg_attrs ((const unsigned char *)0xB478)\n#define ck_object_base ((const unsigned char *)0xB618)\n#define ck_object_orientation ((const unsigned char *)0xB64C)\n'+'static '+arr('ck_small_font',small_font)+'static '+arr('ck_font_data',encode(bg[:FONT]))+'#ifdef CK_ENABLE_BONUS_DATA\nstatic '+arr('ck_bonus_data',encode(bg[BONUS:BONUS+24]))+'#endif\nvoid ck_load_art(void) BANKED;\nvoid ck_draw_score(UBYTE *pixels,UBYTE *dirty,UINT16 value) BANKED;\n')
score_source='#pragma bank 255\n#include <gbdk/platform.h>\n#include <string.h>\n'+arr('ck_score_rows',[sum((glyphs[str(d)][y*7//12][x*5//7]=='1')<<(7-x) for x in range(7)) for d in range(10) for y in range(12)])+'void ck_draw_score(UBYTE *pixels,UBYTE *dirty,UINT16 value) BANKED {\n UBYTE digits[5],n=5,start=0,x,y,shift,bits;UINT16 offset;const UBYTE *rows;\n do{digits[--n]=value%10;value/=10;}while(n);\n while(start<4&&!digits[start])start++;\n for(n=12;n<24;n++){memset(pixels+(UINT16)n*16,0,16);dirty[n]=1;}\n for(n=0;n<8;n++){pixels[192+n*2+1]=128;pixels[288+n*2+1]=128;}x=(48-((5-start)*8-1))/2;\n // Pre-scaled row masks replace hundreds of per-pixel SRAM writes/divisions.\n for(n=start;n<5;n++,x+=8){\n  rows=ck_score_rows+(UINT16)digits[n]*12;shift=x&7;\n  for(y=0;y<12;y++){\n   offset=((UINT16)((20+y)>>3)*6+(x>>3))*16+((20+y)&7)*2;\n   bits=rows[y]>>shift;pixels[offset]|=bits;pixels[offset+1]|=bits;\n   if(shift){bits=rows[y]<<(8-shift);pixels[offset+16]|=bits;pixels[offset+17]|=bits;}\n  }\n }\n}\n'
(ROOT/'plugins/kitten/engine/src/core/kitten_score.c').write_text(score_source)
# Rescue ring: 24x24 transparent circle, padded to three 8x32 columns.
bubble=img(24,32);d=ImageDraw.Draw(bubble)
d.ellipse((0,0,23,23),outline=1);d.arc((3,3,20,20),195,245,fill=1,width=2)
bubble_tiles=[]
for xx in range(3):
 for yy in range(4):bubble_tiles.append(bubble.crop((xx*8,yy*8,xx*8+8,yy*8+8)))
# Map all four fixed poses to canonical tiles + CGB flip attributes.
rotated=[]
for im in objects:
 im=im.transpose(Image.Transpose.ROTATE_90);cells=[]
 for yy in range(im.height//8):
  for xx in range(im.width//8):cells.append(im.crop((xx*8,yy*8,xx*8+8,yy*8+8)))
 rotated.extend(cells+[img(8,8)]*(8-len(cells)))
lookup={}
for bank,atlas in [(0,bg[OBJ:OBJ+len(objects)*8]),(1,rotated)]:
 for idx,tile in enumerate(atlas):
  for flip in range(4):
   transformed=tile
   if flip&1:transformed=transformed.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
   if flip&2:transformed=transformed.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
   lookup.setdefault(bytes(encode([transformed])),(OBJ+idx if not bank else 129+idx,bank*8+(32 if flip&1 else 0)+(64 if flip&2 else 0)))
map_tiles=[];map_attrs=[]
for im in variants:
 cells=[]
 for yy in range(im.height//8):
  for xx in range(im.width//8):cells.append(im.crop((xx*8,yy*8,xx*8+8,yy*8+8)))
 for tile in cells+[img(8,8)]*(8-len(cells)):
  t,a=lookup[bytes(encode([tile]))];map_tiles.append(t);map_attrs.append(a)
tables=[len(p) for p in profiles]+[max(p) for p in profiles]+[v for p in profiles for v in p+[0]*(4-len(p))]+[(idx%len(p) if idx<len(p)*max(p) and idx//len(p)==max(p)-p[idx%len(p)] else 255) for p in profiles for idx in range(8)]+map_tiles+map_attrs+[k%13 for k in range(52)]+[k//13 for k in range(52)]
assert len(tables)==1664 and len(rotated)==104
art_source='#pragma bank 255\n#include <gbdk/platform.h>\n#include <string.h>\n'+arr('ck_bg_data',encode(bg))+arr('ck_spr_data',encode(spr))+arr('ck_bubble_data',encode(bubble_tiles))+arr('ck_object_sprites',encode(object_sprites))+arr('ck_rotated_bg',encode(rotated))+arr('ck_object_tables',tables)
art_source+='void ck_load_art(void) BANKED { VBK_REG=0;set_bkg_data(0,128,ck_bg_data);set_bkg_data(128,'+str(len(bg)-128)+',ck_bg_data+2048);set_sprite_data(0,'+str(len(spr))+',ck_spr_data);VBK_REG=1;set_sprite_data(32,12,ck_bubble_data);set_bkg_data(129,104,ck_rotated_bg);VBK_REG=0;*(volatile unsigned char*)0=10;*(volatile unsigned char*)0x4000=1;memcpy((void*)0xB000,ck_object_tables,1664); }\n'
art_source+='void ck_object_load(UBYTE kind,UBYTE slot) BANKED { CRITICAL {VBK_REG=0;set_sprite_data(48+slot*8,8,ck_object_sprites+(UINT16)kind*128);} }\n'
art_source+='void ck_object_load_part(UBYTE kind,UBYTE slot,UBYTE part) BANKED { CRITICAL {VBK_REG=0;set_sprite_data(48+slot*8+part*2,2,ck_object_sprites+(UINT16)kind*128+part*32);} }\n'
(ROOT/'plugins/kitten/engine/src/core/kitten_art.c').write_text(art_source)
# Editable visual source sheets in standard native palette.
def sheet(ims,w,h,name):
 out=Image.new('RGB',(w,h),C[0]);x=y=0
 for im in ims:
  rgb=Image.new('RGB',im.size)
  pal=['65ff00','e0f8cf','86c06c','071821'] if 'sprites/' in name else ['e0f8cf','86c06c','306850','071821'];rgb.putdata([tuple(bytes.fromhex(pal[v])) for v in im.get_flattened_data()]);out.paste(rgb,(x,y));x+=im.width
  if x>=w:x=0;y+=im.height
 out.save(ROOT/name)
sheet(cats,192,16,'assets/sprites/tabby_poses.png')
# Fixed32x32 editor slots are written below.
sheet(bg,128,((len(bg)+15)//16)*8,'assets/tilesets/climb_tiles.png')
# Small, version-bound hooks preserve upstream engine and Platformer scene identity.
engine=Path('/Users/josh/Library/Application Support/modretro-chromatic/toolchain/.local/vendor/gb-studio/appData/engine/gbvm')
for rel,needle,replacement in [('src/core/scroll.c','    INT16 x, y;','    if (ck_active) { ck_scroll(); return; }\n    INT16 x, y;'),('src/core/actor.c','    UBYTE _save = CURRENT_BANK;','    if (ck_active) { ck_render(); return; }\n    UBYTE _save = CURRENT_BANK;')]:
 source=(engine/rel).read_text();target=source.replace('#include "actor.h"','#include "actor.h"\n#include "kitten.h"',1).replace(needle,replacement,1)
 patch=''.join(difflib.unified_diff(source.splitlines(True),target.splitlines(True),fromfile=rel,tofile=rel))
 dest=ROOT/'plugins/kitten/engine'/f'{rel}.patch';dest.parent.mkdir(parents=True,exist_ok=True);patch=''.join(difflib.unified_diff((engine/rel).read_text().splitlines(True), ('#include \"kitten.h\"\n'+(engine/rel).read_text().replace(needle,replacement)).splitlines(True),fromfile=rel,tofile=rel));dest.write_text(patch)
print('Background tiles:',len(bg),'Sprite tiles:',len(spr),'balloon:',BAL,'warning:',WARN)
# Native editor sources use GB Studio's exact source shades (index 0 transparent).
native=['#65ff00','#e0f8cf','#86c06c','#071821']
for name,ims,width in [('tabby_poses',cats,192),('furniture',objects,416)]:
 out=Image.new('RGB',(width,32 if name=='furniture' else 16),native[0])
 xx=0
 for im in ims:
  rgb=Image.new('RGB',im.size);rgb.putdata([tuple(bytes.fromhex(native[v][1:])) for v in im.get_flattened_data()]);out.paste(rgb,(xx,0));xx+=32 if name=='furniture' else im.width
 out.save(ROOT/f'assets/sprites/{name}.png')
# Editor sprite resources mirror all authored runtime poses.
def uid(label):return str(uuid.uuid5(uuid.NAMESPACE_URL,'climb-kitten-climb/'+label))
for name,poses,size in [('tabby_poses',[('Idle',[0,0,0,1,0,2]),('Run',[3,4,5,6]),('Jump',[7,8]),('Fall',[9]),('Land',[10,0]),('Hit',[11,11,0])],16),('furniture',[(str(k),[k]) for k in range(len(objects))],32)]:
 states=[]
 for state,indices in poses:
  frames=[]
  for fi,idx in enumerate(indices):
   tiles=[]
   for x in range((objects[idx].width if name=='furniture' else size)//8):
    for yy in range((objects[idx].height+15)//16 if name=='furniture' else 1):tiles.append(dict(id=uid(f'{name}/{state}/{fi}/{x}/{yy}'),x=x*8,y=-yy*16,sliceX=idx*size+x*8,sliceY=yy*16,flipX=False,flipY=False,palette=0,paletteIndex=0,objPalette='OBP0',priority=False))
   frames.append(dict(id=uid(f'{name}/{state}/{fi}'),tiles=tiles))
  states.append(dict(id=uid(name+'/'+state),name=state,animationType='fixed',flipLeft=False,animations=[dict(id=uid(name+'/'+state+'/animation'),frames=frames)]))
 meta=dict(_resourceType='sprite',id=uid(name),name='Tabby Kitten' if size==16 else 'Falling Furniture',symbol='sprite_'+name,states=states,numTiles=len(cats)*4 if size==16 else len(objects)*8,canvasOriginX=0,canvasOriginY=0,canvasWidth=size,canvasHeight=32 if name=='furniture' else 16,boundsX=3,boundsY=-8,boundsWidth=size-6,boundsHeight=14,animSpeed=4,filename=name+'.png',width=192 if size==16 else 416,height=32 if name=='furniture' else 16)
 (ROOT/f'assets/sprites/{name}.png.gbsres').write_text(json.dumps(meta,indent=2)+'\n')
# Tile source sidecar (runtime uses the same exact generated cells).
(ROOT/'assets/tilesets/climb_tiles.png.gbsres').write_text(json.dumps(dict(_resourceType='tileset',id=uid('climb_tiles'),name='Climb Tiles',symbol='tileset_climb',filename='climb_tiles.png',width=128,height=((len(bg)+15)//16)*8),indent=2)+'\n')

icon_dir=ROOT/'art/bonus_icons';icon_dir.mkdir(parents=True,exist_ok=True)
preview_colors=['202838','F8D888','9A93AE','FFF2D8']
for name,im in zip(['hard_hat','milk','rocket','zoom','float','curse'],icons):
 out=Image.new('RGB',(16,16));out.putdata([tuple(bytes.fromhex(preview_colors[v])) for v in im.get_flattened_data()]);out.save(icon_dir/(name+'.png'))
