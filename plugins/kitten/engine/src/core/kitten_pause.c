#pragma bank 255
#include <gbdk/platform.h>
#include <string.h>
static const UBYTE paws_font[]={120,68,68,120,64,64,64,56,68,68,124,68,68,68,68,68,68,84,84,84,40,60,64,64,56,4,4,120};
void ck_pause_art(void) BANKED {
 UBYTE data[32],i,y;VBK_REG=1;
 for(i=0;i<4;i++){memset(data,0,32);for(y=0;y<7;y++)data[y*2]=paws_font[i*7+y];set_sprite_data(14+i*2,2,data);}VBK_REG=0;
}
void ck_refill_art(void) BANKED {
 static const UWORD ring[]={0x07E0,0x1818,0x2004,0x4602,0x4902,0x8901,0x8801,0x8001,0x8001,0x4002,0x4002,0x2004,0x1818,0x07E0,0x0180,0x0100};
 UBYTE data[32],half,y;VBK_REG=1;
 for(half=0;half<2;half++){memset(data,0,32);for(y=0;y<16;y++)data[y*2]=half?(UBYTE)ring[y]:(UBYTE)(ring[y]>>8);set_sprite_data(22+half*2,2,data);}VBK_REG=0;
}
