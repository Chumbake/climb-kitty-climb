"""Verify the generated C title decodes exactly to the native PNG."""
from pathlib import Path
import re
from PIL import Image
root=Path(__file__).resolve().parents[1]
version=re.search(r"VERSION='(V[0-9]+)'",(root/'tools/make_title.py').read_text())[1].lower()
s=(root/'plugins/kitten/engine/src/core/kitten_title.c').read_text()
def arr(name):return [int(v) for v in re.search(name+r'\[\]=\{\s*([\d,\s]+)\s*\}',s)[1].split(',')]
tiles=arr('ck_title_tiles');tilemap=arr('ck_title_map');attrs=arr('ck_title_attrs');pal=arr('ck_title_palettes')
assert len(tiles)%16==0 and len(tiles)//16<=360 and len(tilemap)==len(attrs)==360 and len(pal)==32
out=Image.new('RGB',(160,144))
for cell,(tile,attr) in enumerate(zip(tilemap,attrs)):
 tile+=256 if attr&8 else 0;assert tile<len(tiles)//16 and not attr&0xf0
 for y in range(8):
  lo,hi=tiles[tile*16+y*2:tile*16+y*2+2]
  for x in range(8):
   color=((lo>>(7-x))&1)|(((hi>>(7-x))&1)<<1);rgb=pal[(attr&7)*4+color]
   out.putpixel(((cell%20)*8+x,(cell//20)*8+y),tuple((((rgb>>shift)&31)*255+15)//31 for shift in (0,5,10)))
assert out.tobytes()==Image.open(root/f'art/title-{version}/title-native.png').convert('RGB').tobytes()
print('PASS: exact title tile/palette round-trip, 160x144, <=360 tiles, 8 palettes')
