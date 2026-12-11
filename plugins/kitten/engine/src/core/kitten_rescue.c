#pragma bank 255
#include <gbdk/platform.h>
UBYTE ck_bubbles,ck_bubble;
UBYTE ck_rescue_tick(INT16 *x,INT16 *h,UINT16 *pile,UBYTE pressed) BANKED {
 UBYTE i,best=0;UINT16 top=0;INT16 target;
 if(pressed&&!ck_bubble&&ck_bubbles){--ck_bubbles;ck_bubble=1;}
 if(!ck_bubble)return 0;
 for(i=0;i<14;i++)if(pile[i]>top){top=pile[i];best=i;}
 if(best>12)best=12;
 target=(top+24)*16;
 if(*h<target){*h+=32;if(*h>target)*h=target;}
 else {target=best*128;if(*x<target){*x+=16;if(*x>target)*x=target;}else if(*x>target){*x-=16;if(*x<target)*x=target;}else ck_bubble=0;}
 return 1;
}
