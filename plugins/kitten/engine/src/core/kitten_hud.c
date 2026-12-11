#pragma bank 255
#include <gbdk/platform.h>
#include <string.h>
#define CK_ENABLE_BONUS_DATA
#include "kitten_art.h"
void ck_flush_hud(UBYTE *pixels,UBYTE *dirty) BANKED{
 UBYTE tile;
 for(tile=0;tile<108;tile++)if(dirty[tile]){
  CRITICAL {VBK_REG=1;set_bkg_data(tile,1,pixels+(UINT16)tile*16);VBK_REG=0;}dirty[tile]=0;
 }
 VBK_REG=0;
}

void ck_bubble_hud(UBYTE *pixels,UBYTE count, UBYTE highlight) BANKED {
 static const UBYTE ring[]={60,66,165,133,129,129,66,60};
 UBYTE i,y,x,bit;UINT16 off;
 for(i=0;i<count&&i<3;i++)for(y=0;y<8;y++)for(x=0;x<8;x++)if(ring[y]&(128>>x)){
  bit=8+i*12+x;off=((UINT16)48+(bit>>3))*16+y*2;
  pixels[off]|=128>>(bit&7);
  if(highlight&&i+1==count)pixels[off+1]|=128>>(bit&7);
 }
}

#define HUD_PIXELS ((UBYTE *)0xA800)
#define HUD_DIRTY ((UBYTE *)0xAF00)
static void asset_ink(UBYTE x,UBYTE y,UBYTE color){
 UINT16 tile,offset;UBYTE bit;
 if(x>=48||y>=144)return;
 tile=(UINT16)(y>>3)*6+(x>>3);offset=tile*16+(y&7)*2;bit=128>>(x&7);
 HUD_PIXELS[offset]=(HUD_PIXELS[offset]&~bit)|((color&1)?bit:0);
 HUD_PIXELS[offset+1]=(HUD_PIXELS[offset+1]&~bit)|((color&2)?bit:0);
 HUD_DIRTY[tile]=1;
}
static void hud_band(UBYTE first,UBYTE count){
 UBYTE row,x,yy;UINT16 tile;
 for(row=first;row<first+count;row++)for(x=0;x<6;x++){
  tile=(UINT16)row*6+x;memset(HUD_PIXELS+tile*16,0,16);HUD_DIRTY[tile]=1;
  if(x==0)for(yy=0;yy<8;yy++)HUD_PIXELS[tile*16+yy*2+1]=128;
 }
}
static void hud_box(void){
 UBYTE x,y;
 for(x=9;x<40;x++){asset_ink(x,76,1);asset_ink(x,107,1);}
 for(y=77;y<107;y++){asset_ink(8,y,1);asset_ink(40,y,1);}
}
void ck_bonus_icon(UBYTE held) BANKED {
 UBYTE x,y,t,lo,hi,color;UINT16 offset;
 hud_band(10,3);hud_box();
 if(!held)return;
 for(y=0;y<16;y++)for(x=0;x<16;x++){
  t=CK_BONUS+(held-1)*4+(y>>3)*2+(x>>3);offset=(UINT16)(t-CK_BONUS)*16+(y&7)*2;
  lo=ck_bonus_data[offset];hi=ck_bonus_data[offset+1];
  color=((lo>>(7-(x&7)))&1)|(((hi>>(7-(x&7)))&1)<<1);
  asset_ink(16+x,84+y,color);
 }
}
void ck_hud_hearts(UBYTE lives) BANKED {
 UBYTE i,x,y,v,left=(48-(lives*8-1))/2;
 hud_band(6,2);
 for(i=0;i<lives;i++)for(y=0;y<7;y++){
  v=ck_font_data[39u*16u+y*2u]; // The + glyph is the heart.
  for(x=0;x<5;x++)if(v&(64>>x))asset_ink(left+i*8+x+1,54+y,1);
 }
}
void ck_active_icon(UBYTE item,UBYTE left,UBYTE y) BANKED {
 UBYTE x,yy,t,lo,hi,c;UINT16 off;
 for(yy=0;yy<8;yy++)for(x=0;x<8;x++){
  t=CK_BONUS+(item-1)*4+(yy>>2)*2+(x>>2);off=(UINT16)(t-CK_BONUS)*16+((yy*2)&7)*2;
  lo=ck_bonus_data[off];hi=ck_bonus_data[off+1];c=((lo>>(7-((x*2)&7)))&1)|(((hi>>(7-((x*2)&7)))&1)<<1);
  asset_ink(left+x,y+yy,c);
 }
}

void ck_hud_band(UBYTE first, UBYTE count) BANKED { hud_band(first,count); }
void ck_hud_box(void) BANKED { hud_box(); }

void ck_link_bubble_icon(UBYTE y,UBYTE available,UBYTE highlight) BANKED {
 static const UBYTE ring[]={60,66,165,133,129,129,66,60};
 UBYTE x,yy;if(!available)return;
 for(yy=0;yy<8;yy++)for(x=0;x<8;x++)if(ring[yy]&(128>>x))asset_ink(20+x,y+yy,highlight?3:1);
 if(highlight){
  for(x=0;x<3;x++)asset_ink(31+x,y+3,3);
  asset_ink(32,y+2,3);asset_ink(32,y+4,3);
  for(yy=1;yy<6;yy++)asset_ink(37,y+yy,3);
  asset_ink(36,y+2,3);
 }
}

// Small labels and standard item names share the sidebar font.
void ck_hud_center(const char *label,UBYTE y,UBYTE mode,UBYTE color) BANKED {
 static const char alphabet[]=" ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!-+/";
 UBYTE x,w,h,xx,yy,g,v;UINT16 row;const char *p=label;
 w=mode==0?3:5;h=mode==0?5:7;
 x=(48-(strlen(label)*(w+1)-1))/2;
 while(*p){g=0;if(mode){while(alphabet[g]&&alphabet[g]!=*p)g++;if(!alphabet[g])g=0;}for(yy=0;yy<h;yy++){
  if(mode==0)v=(*p>='A'&&*p<='Z')?ck_small_font[(*p-'A')*5+yy]:0;
  else{row=(UINT16)g*16+(UINT16)yy*2;v=ck_font_data[row];}
  for(xx=0;xx<w;xx++)if(mode==0?(v&(4>>xx)):(v&(64>>xx)))asset_ink(x+xx,y+yy,color);
 }x+=w+1;p++;}
}

UBYTE ck_milestone_art(UINT16 height, char *label) BANKED {
 UBYTE digits[5], count=0, i, y, glyph, data[32];
 do {digits[count++]=height%10;height/=10;} while(height&&count<5);
 for(i=0;i<count;i++)label[i]='0'+digits[count-i-1];
 label[count]=' ';
 label[count+1]='M';
 label[count+2]=0;
 count+=2;
 VBK_REG=1;
 for(i=0;i<count;i++){
  glyph=i<count-2?27+label[i]-'0':(label[i]=='M'?13:0);
  memset(data,0,sizeof(data));
  for(y=0;y<8;y++)data[y*2]=ck_font_data[(UINT16)glyph*16+y*2];
  set_sprite_data(i*2,2,data);
 }
 VBK_REG=0;
 return count;
}
