from pathlib import Path
import re
r=Path(__file__).resolve().parents[1]
s=(r/'plugins/kitten/engine/src/core/kitten_score.c').read_text();rows=list(map(int,re.search(r'ck_score_rows\[\] = \{\s*([\d,]+)',s)[1].split(',')))
tiles=[]
for d in range(10):
 for y in range(16):
  v=rows[d*12+y-2] if 2<=y<14 else 0;tiles.extend([v,v])
src='#pragma bank 255\n#include <gbdk/platform.h>\nconst UBYTE score_tiles[]={'+','.join(map(str,tiles))+'};\n'
src+='''void ck_score_init(void) BANKED {UBYTE blank[16]={0};VBK_REG=1;set_bkg_data(108,20,score_tiles);set_bkg_data(128,1,blank);VBK_REG=0;}
void ck_score_map(UINT16 value) BANKED {
 UBYTE digits[5],n=0,i,row,map[6];
 do{digits[n++]=value%10;value/=10;}while(value&&n<5);
 for(row=0;row<2;row++){
  for(i=0;i<6;i++)map[i]=128;
  for(i=0;i<n;i++)map[(6-n)/2+i]=108+digits[n-1-i]*2+row;
  CRITICAL {VBK_REG=0;set_win_tiles(0,2+row,6,1,map);}
 }
}
'''
(r/'plugins/kitten/engine/src/core/kitten_scoremap.c').write_text(src)
