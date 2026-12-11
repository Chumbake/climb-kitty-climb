#pragma bank 255
#include <gbdk/platform.h>
#include <string.h>
const unsigned char ck_score_rows[] = {
60,60,194,194,198,198,218,226,226,194,194,60,24,24,56,56,24,24,24,24,24,24,24,60,60,60,194,194,2,2,4,24,24,32,32,254,252,252,2,2,2,2,60,2,2,2,2,252,4,4,28,28,36,36,196,254,254,4,4,4,254,254,192,192,192,192,252,2,2,2,2,252,60,60,192,192,192,192,252,194,194,194,194,60,254,254,2,2,4,4,24,32,32,32,32,32,60,60,194,194,194,194,60,194,194,194,194,60,60,60,194,194,194,194,62,2,2,2,2,60
};
void ck_draw_score(UBYTE *pixels,UBYTE *dirty,UINT16 value) BANKED {
 UBYTE digits[5],n=5,start=0,x,y,shift,bits;UINT16 offset;const UBYTE *rows;
 do{digits[--n]=value%10;value/=10;}while(n);
 while(start<4&&!digits[start])start++;
 for(n=12;n<24;n++){memset(pixels+(UINT16)n*16,0,16);dirty[n]=1;}
 for(n=0;n<8;n++){pixels[192+n*2+1]=128;pixels[288+n*2+1]=128;}x=(48-((5-start)*8-1))/2;
 // Pre-scaled row masks replace hundreds of per-pixel SRAM writes/divisions.
 for(n=start;n<5;n++,x+=8){
  rows=ck_score_rows+(UINT16)digits[n]*12;shift=x&7;
  for(y=0;y<12;y++){
   offset=((UINT16)((20+y)>>3)*6+(x>>3))*16+((20+y)&7)*2;
   bits=rows[y]>>shift;pixels[offset]|=bits;pixels[offset+1]|=bits;
   if(shift){bits=rows[y]<<(8-shift);pixels[offset+16]|=bits;pixels[offset+17]|=bits;}
  }
 }
}
