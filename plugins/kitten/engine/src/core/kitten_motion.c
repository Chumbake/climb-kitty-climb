#pragma bank 255
#include "kitten.h"
#include "kitten_motion.h"

void ck_move_kitten(KittenMotion *kitten, const INT16 *row_tags, UBYTE left_held,
                    UBYTE right_held, UBYTE jump_held, UBYTE jump_pressed, UBYTE *sound_timer) BANKED {
 INT16 oldh,newh,nx,top,oldx;UBYTE j,c,l,r,input=0;INT16 gravity;
 kitten->drop_old_ph=kitten->ph;
 if(jump_pressed)kitten->jump_buffer=7;else if(kitten->jump_buffer)--kitten->jump_buffer;
 if(kitten->grounded)kitten->coy=6;else if(kitten->coy)--kitten->coy;
 if(kitten->land_time)--kitten->land_time;
 if(kitten->jump_buffer&&kitten->coy){kitten->vy=(kitten->curse_time&&kitten->curse_kind==7)?64:92;kitten->grounded=0;kitten->coy=0;kitten->jump_buffer=0;ck_sfx(1,sound_timer);}
 if(left_held)input=1;if(right_held)input=2;if(kitten->curse_time&&kitten->curse_kind!=7)input=input==1?2:(input==2?1:0);
 if(input==1){kitten->vx-=5;if(kitten->vx<-(30))kitten->vx=-(30);kitten->facing=1;}
 else if(input==2){kitten->vx+=5;if(kitten->vx>(30))kitten->vx=30;kitten->facing=0;}
 else if(kitten->vx>0){kitten->vx-=6;if(kitten->vx<0)kitten->vx=0;}else if(kitten->vx<0){kitten->vx+=6;if(kitten->vx>0)kitten->vx=0;}
 oldx=kitten->px;nx=kitten->px+kitten->vx;if(nx<0)nx=0;if(nx>(CK_FIELD_WIDTH-16)*16)nx=(CK_FIELD_WIDTH-16)*16;
 oldh=kitten->ph>>4;
 // Probe ABOVE the feet. Probing below them mistakes the supporting
 // platform for a wall and blocks grounded walking. Body excludes the tail.
 if(oldh>=0&&!kitten->hurt){l=((nx>>4)+3)>>3;r=((nx>>4)+12)>>3;for(c=l;c<=r;c++){for(j=0;j<2;j++){top=oldh+2+j*10;if(top>=0&&ck_tile_at(row_tags,top>>3,c)){nx=oldx;kitten->vx=0;}}}}
 kitten->px=nx;
 if(kitten->boost_time)--kitten->boost_time;
 gravity=((jump_held||kitten->boost_time)&&kitten->vy>0)?4:7;if(kitten->effect==5&&kitten->effect_time&&kitten->vy<0)gravity=2;
 kitten->vy-=gravity;if(kitten->vy<-72)kitten->vy=-72;if(kitten->effect==5&&kitten->effect_time&&kitten->vy<-22)kitten->vy=-22;
 // Ease out of ascent on release; avoid a one-frame velocity cut.
 if(!jump_held&&!kitten->boost_time&&kitten->vy>40)kitten->vy-=3;
 newh=(kitten->ph+kitten->vy)>>4;kitten->grounded=0;
 if(kitten->vy<=0){
  l=((kitten->px>>4)+3)>>3;r=((kitten->px>>4)+12)>>3;
  for(c=l;c<=r;c++){
   if(oldh>=0&&newh<=0){newh=0;kitten->grounded=1;}
   top=((oldh-1)>>3)*8;
   for(j=0;j<3;j++){if(top>=0&&oldh>=top+8&&newh<=top+8&&ck_tile_at(row_tags,top>>3,c)){newh=top+8;kitten->grounded=1;break;}top-=8;}
  }
  if(kitten->grounded){if(kitten->vy<-20)kitten->land_time=4;kitten->vy=0;kitten->ph=newh*16;}else kitten->ph+=kitten->vy;
 }else{
  l=((kitten->px>>4)+3)>>3;r=((kitten->px>>4)+12)>>3;for(c=l;c<=r;c++)if(!kitten->hurt&&newh+14>=0&&ck_tile_at(row_tags,(newh+14)>>3,c)){kitten->vy=0;break;}kitten->ph+=kitten->vy;
 }
}
