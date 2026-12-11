#pragma bank 255
#include <gbdk/platform.h>
#include <gb/cgb.h>
#include <string.h>
#include "palette.h"
void ck_palettes(UBYTE biome,UWORD sky) BANKED {
 UWORD p[32];UBYTE i;

 for(i=0;i<8;i++){p[i*4]=sky;p[i*4+1]=RGB(29,30,26);p[i*4+2]=RGB(11,18,22);p[i*4+3]=RGB(4,5,10);}
 p[4]=RGB(8,6,13);p[5]=RGB(31,26,17);p[6]=RGB(26,15,7);p[7]=RGB(8,6,13);
 p[8]=RGB(9,5,13);p[9]=RGB(31,23,25);p[10]=RGB(24,10,16);p[11]=RGB(9,5,13);
 p[12]=RGB(5,8,15);p[13]=RGB(25,30,30);p[14]=RGB(13,22,24);p[15]=RGB(5,8,15);
 p[16]=RGB(7,5,13);p[17]=RGB(31,28,18);p[18]=RGB(23,17,10);p[19]=RGB(7,5,13);
 p[20]=RGB(4,7,13);p[21]=RGB(22,31,26);p[22]=RGB(8,21,17);p[23]=RGB(4,7,13);
 p[24]=sky;p[25]=biome==0?RGB(15,25,30):(biome==1?RGB(13,21,28):RGB(10,14,24));p[26]=RGB(12,21,18);p[27]=RGB(5,9,13);
 p[28]=RGB(4,5,11);p[29]=RGB(31,26,17);p[30]=RGB(21,17,23);p[31]=RGB(31,29,23);
 for(i=1;i<6;i++)p[i*4]=sky;
 memcpy(BkgPalette,p,64);set_bkg_palette(0,8,p);
 // Transparent sprite index 0, white muzzle, gray fur, charcoal stripes.
 p[0]=0;p[1]=RGB(30,30,29);p[2]=RGB(18,19,21);p[3]=RGB(5,6,8);
 for(i=1;i<7;i++){p[i*4]=0;}
 p[4]=0;p[5]=RGB(31,26,17);p[6]=RGB(26,15,7);p[7]=RGB(8,6,13);
 p[28]=0;p[29]=RGB(31,28,9);p[30]=RGB(31,9,12);p[31]=RGB(7,4,10);
 // Palette 6 is reserved for visibly black curse balloons.
 p[24]=0;p[25]=RGB(12,13,16);p[26]=RGB(2,2,3);p[27]=RGB(0,0,0);
 memcpy(SprPalette,p,64);set_sprite_palette(0,8,p);
}
