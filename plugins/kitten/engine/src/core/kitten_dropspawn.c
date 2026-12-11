#pragma bank 255
#include "kitten_drop.h"
#include "kitten_art.h"
#define CK_FIELD_TILES 14
static UBYTE spawn_rand(UINT16 *seed){UINT16 v=*seed;v^=v<<7;v^=v>>9;v^=v<<8;*seed=v;return (UBYTE)v;}
void ck_start_drop(Drop *o,UINT16 *seed,const UINT16 *heights,UBYTE *opening,UBYTE biome) BANKED {

 UBYTE k,x,w,j,a,bestx,choice;UINT16 high,best=0;
 k=spawn_rand(seed)%((*opening)<5?13:CK_OBJECT_COUNT);if((*opening)<5)(*opening)++;o->art_step=0;w=ck_object_widths[k];bestx=spawn_rand(seed)%(CK_FIELD_TILES+1-w);
 // Three quarters random, one quarter builds an existing tower. No valley
 // filling; four bounded candidates keep spawning cheaper than before.
 choice=spawn_rand(seed)&3;
 if(!choice)for(a=0;a<4;a++){
  x=spawn_rand(seed)%(CK_FIELD_TILES+1-w);high=0;
  for(j=0;j<w;j++)if(heights[x+j]>high)high=heights[x+j];
  if(high>best){best=high;bestx=x;}
 }
 o->kind=k;o->w=w;o->x=bestx;o->state=1;o->warning=46-(biome*2);o->speed=2+(biome>>1);
}
