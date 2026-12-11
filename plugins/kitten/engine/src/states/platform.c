#pragma bank 255
/* Endless Platformer scene extension for GB Studio 4.3.0-e1.
 * Coordinates: upward-positive pixels, 4 fractional bits for the kitten.
 * Landed furniture lives in a 64-row tile ring, never in OAM. */
#include "states/platform.h"
#include "kitten.h"
#include "kitten_coop.h"
#include "kitten_link.h"
#include "kitten_screen.h"
#include "kitten_art.h"
#include <gb/cgb.h>
#include <string.h>
#include "actor.h"
#include "input.h"
#include "scroll.h"
#include "ui.h"
#include "palette.h"
#include "interrupts.h"
#include "fade_manager.h"
#include "music_manager.h"

// Retain the ABI symbols emitted by GB Studio engine field initialization.
WORD plat_walk_vel;
WORD plat_run_vel;
WORD plat_climb_vel;
WORD plat_min_vel;
WORD plat_walk_acc;
WORD plat_run_acc;
WORD plat_dec;
WORD plat_jump_vel;
WORD plat_grav;
WORD plat_hold_grav;
WORD plat_max_fall_vel;
UBYTE plat_camera_block;
UBYTE plat_drop_through_active;
WORD plat_jump_hold_vel;
UBYTE plat_jump_hold_frames;
UBYTE plat_extra_jumps;
WORD plat_jump_reduction;
UBYTE plat_coyote_frames;
UBYTE plat_jump_buffer_frames;
UBYTE plat_wall_jump_max;
UBYTE plat_wall_slide;
WORD plat_wall_slide_vel;
WORD plat_wall_kick;
UBYTE plat_float_active;
WORD plat_float_vel;
UBYTE plat_air_control;
UBYTE plat_turn_control;
WORD plat_air_dec;
WORD plat_turn_acc;
WORD plat_run_boost;
UBYTE plat_dash_active;
UBYTE plat_dash_from;
UBYTE plat_dash_jump_from;
UBYTE plat_dash_mask;
WORD plat_dash_dist;
UBYTE plat_dash_frames;
UBYTE plat_dash_ready_frames;
UBYTE plat_dash_deadzone;
WORD plat_knockback_vel_x;
WORD plat_knockback_vel_y;
UBYTE plat_knockback_frames;
WORD plat_blank_grav;
UBYTE plat_state;
UBYTE plat_next_state;
WORD plat_vel_x;
WORD plat_vel_y;
WORD plat_delta_x;
WORD plat_delta_y;
UBYTE plat_coyote_timer;
UBYTE plat_jump_buffer_timer;
UBYTE plat_wall_coyote_timer;
UBYTE plat_hold_jump_timer;
UBYTE plat_extra_jumps_counter;
UBYTE plat_wall_jump_counter;
UBYTE plat_knockback_timer;
UBYTE plat_drop_timer;
UBYTE plat_nocontrol_h_timer;
BYTE plat_wall_col;
BYTE plat_last_wall_col;
UBYTE plat_dash_pressed;
UBYTE plat_dash_cooldown_timer;
WORD plat_dash_per_frame;
UBYTE plat_dash_currentframe;
BYTE plat_tap_timer;
UBYTE plat_is_actor_attached;
UWORD plat_attached_prev_x;
UWORD plat_attached_prev_y;
WORD plat_jump_vel_per_frame;
WORD plat_jump_reduction_vel;
BYTE plat_camera_deadzone_x;
UBYTE plat_grounded;
UBYTE plat_on_slope;
UBYTE plat_slope_y;
UBYTE plat_ladder_block_h;
UBYTE plat_ladder_block_v;
UBYTE plat_anim_dirty;
BYTE plat_run_stage;
UBYTE plat_jump_type;
UBYTE ck_active;
static UBYTE ready, ck_mode, ticks, lives, slot, title_loaded;
static UINT16 shield;
static UBYTE death_delay,shown_bubbles,death_item,death_word,opening_drops;
static UINT16 shield_total;
static UBYTE shown_bars[3], shown_effects[3], shown_milestone;
static UBYTE lost_heart_time, lost_heart_x, milestone_time, milestone_len, hit_reaction;
static INT16 lost_heart_h;
static UINT16 milestone_height, milestone_next;
static char milestone_label[8];
typedef struct {UBYTE timer,x,w,kind;UINT16 surface;} LandingFx;
static LandingFx landing_fx[2];
static UBYTE landing_cursor;
#define CK_GROUND_Y 136
static UBYTE hud_layout;
static UINT16 shown_score;
static UBYTE shown_lives, shown_slot, shown_status, shown_zone;
static const char * const zone_short[]={"ROOF","CITY","MTNS","SKY","ORBIT","MOON","BASE","SPACE"};
static const char * const item_short[]={"EMPTY","HAT","MILK","BOOST","ZOOM","FLOAT"};
static UINT16 skies[8]={RGB(12,24,30),RGB(10,19,28),RGB(12,22,27),RGB(8,12,23),RGB(3,5,13),RGB(2,3,10),RGB(2,2,8),RGB(1,1,6)};
static KittenMotion solo_kitten;

static UBYTE pause_game;
static UBYTE coop_active, host_versus, replay_role, replay_results;
static UBYTE refill_time, refill_player, hint_seen, hint_active, new_best;
// Scratch ring and tile cache use SRAM bank 1; bank 0 retains the best score.
#define cache_attr(r) ((UBYTE *)(0xB680u + (UINT16)(r)*14u))
#define cache_row(r) ((UBYTE *)(0xA500u + (UINT16)(r)*20u))
static UBYTE attrs[20], rowbuf[20];
static UINT16 heights[20], cam, peak, score, best, base_meters, floor_cam;
static INT16 row_tags[64], map_tags[32];
static UBYTE map_dirty;
static UINT16 last_map_cam;
static UINT16 rng, clock_frames, spawn_timer, balloon_timer, rescue_timer;
static UBYTE drops, biome, hud_dirty, music_step, sound_timer, tone_tick;
static UINT16 balloon_h;
static UBYTE balloon_x, balloon_type, balloon_on;
#define object_widths ck_object_widths
static UBYTE scanline[18];
#include "kitten_drop.h"
static Drop fall[2];

static UBYTE rand8(void) { rng ^= rng<<7; rng ^= rng>>9; rng ^= rng<<8; return (UBYTE)rng; }
static void save_best(void) {
 volatile UBYTE *p=(volatile UBYTE*)0xBFF0;
 ENABLE_RAM; SWITCH_RAM(0);
 p[0]='C';p[1]='K';p[2]=best&255;p[3]=best>>8;p[4]=p[2]^p[3]^0xA7;
 DISABLE_RAM;
}
static void load_best(void) {
 volatile UBYTE *p=(volatile UBYTE*)0xBFF0;
 ENABLE_RAM; SWITCH_RAM(0);best=0;
 if(p[0]=='C'&&p[1]=='K'&&p[4]==(UBYTE)(p[2]^p[3]^0xA7))best=p[2]|((UINT16)p[3]<<8);
 DISABLE_RAM;
}
static void audio_claim(void){music_global_mute_mask=MUSIC_CH_1|MUSIC_CH_4;music_effective_mute=driver_set_mute_mask(music_global_mute_mask);}
#define sfx(kind) ck_sfx(kind,&sound_timer)
#define palettes() ck_palettes(biome,skies[biome])
static UBYTE object_pal(UBYTE k){static const UBYTE colors[]={1,2,3,4,5,1,2,3,4,5,3,1,2};return colors[ck_object_base[k]];}
// Sidebar raster tiles live in unused CGB VRAM bank 1. SRAM is scratch only.
#define HUD_PIXELS ((UBYTE *)0xA800)
#define HUD_DIRTY ((UBYTE *)0xAF00)
#define WORLD_DIRTY ((UBYTE *)0xAF80)
static void hud_ink(UBYTE x,UBYTE y,UBYTE color){
 UINT16 tile,offset;UBYTE bit;
 if(x>=48||y>=144)return;
 tile=(UINT16)(y>>3)*6+(x>>3);offset=tile*16+(y&7)*2;bit=128>>(x&7);
 HUD_PIXELS[offset]=(HUD_PIXELS[offset]&~bit)|((color&1)?bit:0);
 HUD_PIXELS[offset+1]=(HUD_PIXELS[offset+1]&~bit)|((color&2)?bit:0);
 HUD_DIRTY[tile]=1;
}
#define hud_score(value) ck_score_map(value)
static UBYTE timer_width(UINT16 left,UINT16 total){
 if(!left)return 0;if(!total)total=480;if(left>total)left=total;
 return (UBYTE)(((UINT16)left*12+total-1)/total);
}
static void effect_timers(void){
 UBYTE widths[3],items[3],i,x,y,changed=0,count=0,left;
 widths[0]=timer_width(solo_kitten.curse_time,480);items[0]=widths[0]?6:0;
 widths[1]=timer_width(shield,shield_total);items[1]=widths[1]?1:0;
 widths[2]=timer_width(solo_kitten.effect_time,960);items[2]=widths[2]?solo_kitten.effect:0;
 for(i=0;i<3;i++)if(shown_bars[i]!=widths[i]||shown_effects[i]!=items[i])changed=1;
 if(!changed)return;
 ck_hud_band(15,3);
 for(i=0;i<3;i++)if(items[i])count++;
 left=(48-count*16)/2;
 for(i=0;i<3;i++){
  shown_bars[i]=widths[i];shown_effects[i]=items[i];if(!items[i])continue;
  ck_active_icon(items[i],left+4,120);
  for(y=0;y<3;y++)for(x=0;x<12;x++)hud_ink(left+2+x,130+y,x<widths[i]?(items[i]==6?3:1):2);
  left+=16;
 }
 ck_hud_center(solo_kitten.curse_time?(solo_kitten.curse_kind==7?"HEAVY":"REVERSE"):zone_short[biome],137,0,2);
}
static void milestone_hud(void){
 if(shown_milestone==(milestone_time!=0))return;
 shown_milestone=milestone_time!=0;ck_hud_band(4,2);
 if(milestone_time)ck_hud_center(milestone_label,38,1,1);else ck_hud_center("METERS",40,0,2);
}
#define hud_flush() ck_flush_hud(HUD_PIXELS,HUD_DIRTY)
static void sidebar_frame(void){
 UBYTE y,x;
 memset(HUD_PIXELS,0,1728);memset(HUD_DIRTY,1,108);
 for(y=0;y<18;y++){
  for(x=0;x<6;x++){rowbuf[x]=y*6+x;attrs[x]=15;}
  VBK_REG=1;set_win_tiles(0,y,6,1,attrs);VBK_REG=0;set_win_tiles(0,y,6,1,rowbuf);
 }
 for(y=0;y<144;y++)hud_ink(0,y,2);
 ck_hud_center("SCORE",9,0,2);ck_hud_center("METERS",40,0,2);ck_hud_box();
 memset(shown_bars,255,3);memset(shown_effects,255,3);shown_milestone=255;
 ck_score_init();shown_score=65535;shown_lives=shown_slot=shown_status=shown_zone=255;
}
static void hud(void){
 UBYTE status,initial=hud_layout,previous_status=shown_status;
 if(!hud_dirty)return;hud_dirty=0;
 if(ck_mode==0){if(!title_loaded){ck_load_title();title_loaded=1;}return;}
 if(ck_mode>=CK_COOP_LOBBY){ck_coop_menu(replay_results?replay_results:ck_mode,ck_mode<=CK_COOP_WAIT?host_versus:link_versus,score,replay_results!=0);return;}
 if(ck_mode==3)return;
 if(ck_mode==2){ck_solo_results(death_item,death_word,score,best,new_best);return;}
 if(hud_layout){DISPLAY_OFF;sidebar_frame();hud_layout=0;}
 if(shown_score!=score){hud_score(score);shown_score=score;}
 if(coop_active){
  if(initial || shown_status!=pause_game){
   ck_hud_band(8,10);ck_hud_center("TEAM",67,0,2);
   if(pause_game){
    ck_hud_center("START",99,0,2);ck_hud_center("RESUME",107,0,2);
    ck_hud_center("SELECT",121,0,2);ck_hud_center("MAIN MENU",129,0,2);
   }
   if(link_versus){shown_lives=255;ck_hud_band(6,2);}
   shown_status=pause_game;
  }
  if(link_versus){
   status=link_hearts[0]|(link_hearts[1]<<2)|(link_charges[0]<<4)|(link_charges[1]<<5)|(refill_time?refill_player<<6:0);
   if(initial||shown_lives!=status){
    if(!pause_game){
     ck_hud_band(6,10);
     ck_hud_center("GRAY",49,0,2);ck_hud_center(&"+++"[3-link_hearts[0]],56,1,1);
     ck_hud_center("BUBBLE",65,0,2);ck_link_bubble_icon(74,link_charges[0],refill_time&&refill_player==1);
     ck_hud_center("ORANGE",89,0,2);ck_hud_center(&"+++"[3-link_hearts[1]],96,1,1);
     ck_hud_center("BUBBLE",105,0,2);ck_link_bubble_icon(114,link_charges[1],refill_time&&refill_player==2);
    }
    shown_lives=status;
   }
  }else if(shown_lives!=lives){ck_hud_hearts(lives);shown_lives=lives;}
  hud_flush();if(initial){DISPLAY_ON;}return;
 }
 status=ck_bubbles|(refill_time?4:0);
 if(shown_bubbles!=status){ck_hud_band(8,1);ck_bubble_hud(HUD_PIXELS,ck_bubbles,refill_time!=0);shown_bubbles=status;}
 if(shown_lives!=lives){ck_hud_hearts(lives);shown_lives=lives;}
 if(shown_slot!=slot){ck_bonus_icon(slot);ck_hud_band(14,1);ck_hud_center(item_short[slot],112,1,3);shown_slot=slot;}
 if(shown_zone!=biome){shown_bars[0]=255;shown_zone=biome;}
 status=pause_game?7:hint_active?8:(solo_kitten.curse_time?6:(shield?1:(solo_kitten.effect_time?solo_kitten.effect:0)));
 if(status!=shown_status){shown_status=status;shown_bars[0]=255;}
 milestone_hud();
 if(status!=8)effect_timers();
 if(status==8&&previous_status!=8){ck_hud_band(15,3);ck_hud_center("A JUMP",120,0,1);ck_hud_center("B ITEM",126,0,1);ck_hud_center("SELECT",133,0,1);ck_hud_center("RESCUE",139,0,1);shown_bars[0]=255;}
 if(pause_game){ck_hud_band(15,3);ck_hud_center("START RESUME",122,0,1);ck_hud_center("SELECT MENU",134,0,2);shown_bars[0]=255;}
 hud_flush();if(initial){DISPLAY_ON;}
}
static void invalidate(void){ENABLE_RAM;SWITCH_RAM(1);memset(WORLD_DIRTY,1,32);map_dirty=1;}
static void dirty_world_row(INT16 row){WORLD_DIRTY[(16-row)&31]=1;map_dirty=1;}
static void reset_game(void){
 UBYTE from_title=title_loaded;coop_active=0;if(from_title){DISPLAY_OFF;ck_load_art();title_loaded=0;}ENABLE_RAM;SWITCH_RAM(1);memset((void*)0xA000,0,1280);memset(heights,0,sizeof(heights));memset(fall,0,sizeof(fall));
 memset(row_tags,255,sizeof(row_tags));memset(map_tags,255,sizeof(map_tags));floor_cam=0;cam=peak=score=base_meters=0;solo_kitten.px=48*16;solo_kitten.ph=solo_kitten.drop_old_ph=0;solo_kitten.vy=solo_kitten.vx=0;solo_kitten.bubble=0;solo_kitten.grounded=1;solo_kitten.coy=6;solo_kitten.hurt=0;lives=3;slot=shield=solo_kitten.effect_time=solo_kitten.curse_time=0;
 memset((void*)0xA500,255,640);memset((void*)0xB680,255,448);hud_layout=1;
 memset(landing_fx,0,sizeof(landing_fx));landing_cursor=0;lost_heart_time=milestone_time=hit_reaction=0;milestone_next=100;shield_total=960;
 ck_refill_art();replay_results=refill_time=hint_active=new_best=0;opening_drops=0;death_item=255;ck_bubbles=3;ck_bubble=0;shown_bubbles=255;solo_kitten.curse_kind=0;solo_kitten.boost_time=0;ticks=0;spawn_timer=65;balloon_timer=750;rescue_timer=0;balloon_on=0;drops=0;biome=0;ck_mode=1;pause_game=0;clock_frames=0;
 ck_window_clear();win_pos_x=win_dest_pos_x=CK_FIELD_WIDTH;win_pos_y=win_dest_pos_y=0;hud_dirty=1;invalidate();palettes();ck_load_scenery(0);if(from_title){DISPLAY_ON;}
}
static void start_solo(void){
 reset_game();
 if(!hint_seen)hint_seen=hint_active=1;
}
static void die(void){if(ck_mode!=1)return;ck_mode=3;death_delay=90;death_word=rand8()%6;hud_dirty=0;new_best=score>best;if(new_best){best=score;save_best();}audio_claim();NR10_REG=0x5E;NR11_REG=0x80;NR12_REG=0xF3;NR13_REG=0x80;NR14_REG=0x86;sound_timer=90;}
static void damage(void){if(solo_kitten.hurt||ck_bubble||ck_mode!=1)return;hit_reaction=8;if(shield){shield=0;solo_kitten.hurt=120;solo_kitten.vy=64;solo_kitten.boost_time=14;solo_kitten.grounded=0;sfx(3);}else{if(lives)--lives;lost_heart_time=36;lost_heart_x=(solo_kitten.px>>4)+4;lost_heart_h=(solo_kitten.ph>>4)+20;solo_kitten.hurt=120;solo_kitten.vy=64;solo_kitten.boost_time=14;solo_kitten.grounded=0;sfx(2);if(!lives)die();}hud_dirty=1;}
#define SCENERY_MAP ((const UBYTE *)0xB840)
#define SCENERY_ATTRS ((const UBYTE *)0xBA00)
static INT16 scenery_row(INT16 row){INT16 y;if(ck_scenery_stage==7)return 17+(cam>>3)-row;y=row+(base_meters>>1)-(UINT16)ck_scenery_stage*50;return 31-y;}
static UBYTE sky_at(INT16 row,UBYTE x){INT16 y=scenery_row(row);return y<0||y>31?41:SCENERY_MAP[y*14+x];}
void ck_scroll(void) BANKED {
 INT16 r,start;UBYTE x,m,t,p,dirty,i,original,k,col,index,orientation;INT16 sy;
 if(!ready)return;
 ENABLE_RAM;SWITCH_RAM(1);
 draw_scroll_x=0;draw_scroll_y=-(INT16)cam;scroll_x=scroll_y=0;
 if(!map_dirty && last_map_cam==(cam>>3))return;
 last_map_cam=cam>>3;
 start=(INT16)(cam>>3)-1;
 for(r=start;r<start+19;r++){
  m=(16-r)&31;dirty=0;
  if(!WORLD_DIRTY[m] && map_tags[m]==r)continue;
  WORLD_DIRTY[m]=0;
  map_tags[m]=r;sy=scenery_row(r);
  for(x=0;x<CK_FIELD_TILES;x++){
   t=ck_tile_at(row_tags,r,x);if(r<0) t=CK_SKY+2;p=0;
   original=t;
   if(!t){if(sy<0||sy>31){t=41;p=6;}else{t=SCENERY_MAP[sy*14+x];p=SCENERY_ATTRS[sy*14+x];}}else if(t>=CK_OBJECT)p=object_pal((t-CK_OBJECT)>>3);else p=4;
   if(original>=CK_OBJECT&&original<CK_OBJECT+13*8){
    orientation=(terrain_row(r&63)[14+(x>>2)]>>((x&3)*2))&3;
    k=((original-CK_OBJECT)>>3)+orientation*13;
    // The logical art index needs 9 bits across 52 poses.
    {UINT16 art=(UINT16)k*8+((original-CK_OBJECT)&7);
     t=ck_object_bg_tiles[art];p=object_pal(k)|ck_object_bg_attrs[art];col=ck_object_top_cols[art];
    }
    if(!orientation&&col!=255){
     for(i=0;i<2;i++)if(landing_fx[i].timer>14&&landing_fx[i].kind==k&&x==landing_fx[i].x+col&&r==(INT16)(landing_fx[i].surface>>3)+ck_object_profiles[k*4+col]-1)t=CK_SETTLE+k*4+col;
    }
   }
   rowbuf[x]=t;attrs[x]=p;if(cache_row(m)[x]!=t||cache_attr(m)[x]!=p){cache_row(m)[x]=t;cache_attr(m)[x]=p;dirty=1;}
  }
  if(dirty){VBK_REG=1;set_bkg_tiles(0,m,CK_FIELD_TILES,1,attrs);VBK_REG=0;set_bkg_tiles(0,m,CK_FIELD_TILES,1,rowbuf);}
 }
 map_dirty=0;
}
static void sprite(INT16 x,INT16 y,UBYTE tile,UBYTE pal,UBYTE flip){
 UBYTE s,k;INT16 a,b;OAM_item_t *oam;
 if(x<-7||x>=CK_FIELD_WIDTH||y<-15||y>143)return;
 a=y<0?0:y;b=y+15;if(b>143)b=143;
 // Conservative eight-line bands bound OAM accounting while respecting the
 // hardware ten-sprites-per-line limit. The kitten is submitted first.
 a>>=3;b>>=3;
 for(k=a;k<=b;k++)if(scanline[k]>=10)return;
 s=allocated_hardware_sprites;if(s>=40)return;
 for(k=a;k<=b;k++)scanline[k]++;
 oam=(OAM_item_t *)((UINT16)__render_shadow_OAM<<8);oam[s].tile=tile;oam[s].prop=pal|flip;oam[s].x=x+8;oam[s].y=y+16;allocated_hardware_sprites++;
}
static void draw_bubble(INT16 x,INT16 y){
 UBYTE i,j;
 for(i=0;i<3;i++)for(j=0;j<2;j++)sprite(x-4+i*8,y-4+j*16,32+i*4+j*2,8,0);
}
static void draw_partner(void){
 const KittenMotion *cat=&coop_kitten;
 UBYTE pose=0,flip=cat->facing?S_FLIPX:0;
 INT16 x=cat->px>>4,y=CK_GROUND_Y-((cat->ph>>4)-(INT16)cam)-16;
 if(!cat->bubble&&cat->hurt&&cat->hurt<=112&&!(cat->hurt&4))return;
 if(!cat->grounded)pose=cat->vy>80?7:(cat->vy>0?8:9);
 else if(cat->land_time)pose=10;
 else if(cat->vx)pose=3+((ticks>>2)&3);
 sprite(x,y,pose*4+(cat->facing?2:0),4,flip);
 sprite(x+8,y,pose*4+(cat->facing?0:2),4,flip);
 if(cat->bubble)draw_bubble(x,y);
}
static void return_to_title(void){
 ck_link_stop();coop_active=0;pause_game=0;if(score>best){best=score;save_best();}
 sound_timer=0;music_global_mute_mask=0;music_effective_mute=driver_set_mute_mask(0);
 ck_mode=0;title_loaded=0;hud_dirty=1;win_pos_x=win_dest_pos_x=0;hud();
}
void ck_render(void) BANKED {
 UBYTE pose,i,j,row,rows,flip=0;INT16 x,y;
 if(!ready)return;memset(scanline,0,sizeof(scanline));
 if(ck_mode!=1&&ck_mode!=3)return;
 if(pause_game){for(i=0;i<4;i++)sprite(40+i*8,68,14+i*2,15,0);return;}
 if(ck_mode==1||ck_mode==3){
  pose=0;if(hit_reaction)pose=11;else if(!solo_kitten.grounded)pose=solo_kitten.vy>80?7:(solo_kitten.vy>0?8:9);else if(solo_kitten.land_time)pose=10;else if(solo_kitten.vx)pose=3+((ticks>>2)&3);else if((ticks&127)>100)pose=1+((ticks>>3)&1);
  x=solo_kitten.px>>4;y=CK_GROUND_Y-((solo_kitten.ph>>4)-(INT16)cam)-16;
  if(solo_kitten.facing)flip=S_FLIPX;
  if(ck_mode==3||ck_bubble||solo_kitten.bubble||!solo_kitten.hurt||solo_kitten.hurt>112||(solo_kitten.hurt&4)){if(shield&&(shield>90||(ticks&4)))sprite(x+(solo_kitten.facing?1:7),y-3,CK_HAT,7,0);sprite(x,y,pose*4+(solo_kitten.facing?2:0),0,flip);sprite(x+8,y,pose*4+(solo_kitten.facing?0:2),0,flip);}
  if(coop_active)draw_partner();
  if(ck_bubble||solo_kitten.bubble)draw_bubble(x,y);
  if(lost_heart_time&&(lost_heart_time>12||(ticks&2)))sprite(lost_heart_x,CK_GROUND_Y-(lost_heart_h-(INT16)cam),CK_LOST_HEART,7,0);
  if(milestone_time){for(i=0;i<milestone_len;i++)if(milestone_label[i]!=' ')sprite((CK_FIELD_WIDTH-milestone_len*6)/2+i*6,24,i*2,15,0);}
  for(i=0;i<2;i++)if(fall[i].state){
   if(fall[i].state==1){if(fall[i].warning>12||!(fall[i].warning&2))for(j=0;j<fall[i].w;j++)sprite(fall[i].x*8+j*8,2,CK_WARNING,7,0);}
   else {rows=(ck_object_heights[fall[i].kind]+1)>>1;y=CK_GROUND_Y-(fall[i].h-(INT16)cam)-ck_object_heights[fall[i].kind]*8;
    for(j=0;j<fall[i].w;j++)for(row=0;row<rows;row++)sprite(fall[i].x*8+j*8,y+row*16,48+i*8+j*rows*2+row*2,object_pal(fall[i].kind),0);
   }
  }
  if(balloon_on){y=CK_GROUND_Y-(balloon_h-cam)-16;if(balloon_type==8){sprite(balloon_x,y,22,8,0);sprite(balloon_x+8,y,24,8,0);}else{sprite(balloon_x,y,CK_BALLOON,(balloon_type==6||balloon_type==7)?6:7,0);sprite(balloon_x+8,y,CK_BALLOON+2,(balloon_type==6||balloon_type==7)?6:7,0);}}
  for(i=0;i<2;i++)if(landing_fx[i].timer){
   y=CK_GROUND_Y-(landing_fx[i].surface-(INT16)cam)-6;
   j=landing_fx[i].timer>9?0:1;
   sprite(landing_fx[i].x*8-3-j*2,y-j*2,CK_DUST+j*2,0,0);
   sprite((landing_fx[i].x+landing_fx[i].w)*8-5+j*2,y-j*2,CK_DUST+j*2,0,S_FLIPX);
  }
 }
}
static void start_drop(UBYTE i){ck_start_drop(&fall[i],&rng,heights,&opening_drops,biome);}
static void dirty_object_tops(LandingFx *fx){
 UBYTE col;for(col=0;col<fx->w;col++)dirty_world_row((fx->surface>>3)+ck_object_profiles[fx->kind*4+col]-1);
}
static void land_drop(Drop *o,UINT16 surface){
 UBYTE j,t,r,h=ck_object_heights[o->kind],column;INT16 rr;
 // Restore an evicted squash before reusing its two-entry feedback slot.
 if(landing_fx[landing_cursor].timer>14)dirty_object_tops(&landing_fx[landing_cursor]);
 for(r=0;r<h;r++){
  rr=(surface>>3)+r;if(rr<(INT16)(cam>>3)-4)continue;if(row_tags[rr&63]!=rr){if(row_tags[rr&63]>rr)continue;memset(terrain_row(rr&63),0,20);row_tags[rr&63]=rr;}
  for(j=0;j<o->w;j++){
   column=ck_object_profiles[o->kind*4+j];
   if(r<column){UBYTE col=o->x+j,shift=(col&3)*2;UBYTE *flags=terrain_row(rr&63)+14+(col>>2);
    t=CK_OBJECT+ck_object_base[o->kind]*8+(h-1-r)*o->w+j;terrain_row(rr&63)[col]=t;
    *flags=(*flags&~(3<<shift))|(ck_object_orientation[o->kind]<<shift);}
  }
  dirty_world_row(rr);
 }
 for(j=0;j<o->w;j++)if(surface+ck_object_profiles[o->kind*4+j]*8>heights[o->x+j])heights[o->x+j]=surface+ck_object_profiles[o->kind*4+j]*8;
 landing_fx[landing_cursor].timer=18;landing_fx[landing_cursor].x=o->x;landing_fx[landing_cursor].w=o->w;landing_fx[landing_cursor].kind=o->kind;landing_fx[landing_cursor].surface=surface;landing_cursor^=1;
 o->state=0;drops++;sfx(4);
}
static void collide_drop(const Drop *drop, INT16 old_y, KittenMotion *kitten){
 UBYTE j,top=0,overlap=0;
 INT16 x=kitten->px>>4,cat=kitten->ph>>4,old_cat=kitten->drop_old_ph>>4;
 INT16 old_top,new_top;
 for(j=0;j<drop->w;j++){
  if(x+12>(drop->x+j)*8&&x+3<(drop->x+j+1)*8){
   UBYTE profile=ck_object_profiles[drop->kind*4+j];
   overlap=1;
   if(profile>top)top=profile;
  }
 }
 if(!overlap||kitten->bubble)return;
 old_top=old_y+top*8;new_top=drop->h+top*8;
 if(!ck_bubble&&kitten->vy<=0&&old_cat>=old_top&&(cat<=new_top||old_cat==old_top)){
  kitten->ph=new_top*16;kitten->vy=0;kitten->grounded=1;kitten->coy=6;
  if(old_cat!=old_top)kitten->land_time=4;
 }else if(cat+14>drop->h&&cat<new_top){
  if(coop_active){
   if(ck_link_hit(kitten,&lives,kitten==&coop_kitten,ck_object_base[drop->kind])){
    lost_heart_time=36;lost_heart_x=x+4;lost_heart_h=cat+20;hud_dirty=1;sfx(2);
   }
  }else{
   if(!kitten->hurt&&!ck_bubble)death_item=ck_object_base[drop->kind];
   damage();
  }
 }
}
static void update_drops(void){
 UBYTE i,j;UINT16 surf;INT16 y,old_y;
 if(spawn_timer)--spawn_timer;else{for(i=0;i<2;i++)if(!fall[i].state){start_drop(i);break;}spawn_timer=100-biome*8;}
 for(i=0;i<2;i++)if(fall[i].state){Drop *o=&fall[i];
  if(o->state==1){if(o->art_step<4)ck_object_load_part(o->kind,i,o->art_step++);if(o->warning)--o->warning;else{o->state=2;o->h=cam+144;}}
  else{
   surf=0;old_y=o->h;
   for(j=0;j<o->w;j++)if(heights[o->x+j]>surf)surf=heights[o->x+j];
   // Retire drops below view before they can wrap into live terrain rows.
   if(old_y+ck_object_heights[o->kind]*8<(INT16)cam-32){o->state=0;continue;}
   // A tower beyond the storage horizon must not overwrite visible rows.
   if(surf>cam+320){o->state=0;continue;}
   y=old_y-o->speed;if(y<(INT16)surf)y=surf;o->h=y;
   collide_drop(o,old_y,&solo_kitten);
   if(ck_mode!=1)return;
   if(coop_active)collide_drop(o,old_y,&coop_kitten);
   if(y<=(INT16)surf){land_drop(o,surf);}
  }
 }
}
static void powers(void){
 INT16 h=solo_kitten.ph>>4;
 if(rescue_timer)--rescue_timer;
 if(balloon_timer)--balloon_timer;else if(!balloon_on){balloon_on=1;balloon_x=4+rand8()%(CK_FIELD_WIDTH-24);balloon_h=cam;{static const UBYTE pickups[]={1,1,1,1,2,2,2,2,3,3,3,3,5,5,5,5,6,6,6,7};balloon_type=pickups[rand8()%20];if(ck_bubbles<3&&rand8()%5==0)balloon_type=8;}balloon_timer=1050+rand8()*2;}
 if(balloon_on){if(!(ticks&1))balloon_h++;if(balloon_h>cam+160)balloon_on=0;
  if(!slot&&(solo_kitten.px>>4)+14>balloon_x&&(solo_kitten.px>>4)<balloon_x+14&&h>(INT16)balloon_h-12&&h-16<(INT16)balloon_h+12){if(balloon_type==8){if(ck_bubbles<3){++ck_bubbles;refill_time=36;sfx(5);}}else if(balloon_type>=6){solo_kitten.curse_kind=balloon_type;solo_kitten.curse_time=480;shown_bars[0]=255;sfx(2);}else{slot=balloon_type;sfx(3);}balloon_on=0;hud_dirty=1;}
 }
 if(INPUT_B_PRESSED&&!ck_bubble){
  if(slot){if(slot>=4)solo_kitten.effect=slot;if(slot==1){shield=960;shield_total=960;}else if(slot==2){if(lives<5)lives++;}else if(slot==3){solo_kitten.vy=110;solo_kitten.boost_time=44;solo_kitten.grounded=0;solo_kitten.hurt=360;}else solo_kitten.effect_time=960;slot=0;hud_dirty=1;sfx(3);}
  else if(!rescue_timer){solo_kitten.vy=105;solo_kitten.boost_time=22;solo_kitten.grounded=0;solo_kitten.hurt=90;rescue_timer=900;sfx(3);}
 }
 if(shield){shield--;if(!shield)hud_dirty=1;}
 if(solo_kitten.curse_time){--solo_kitten.curse_time;if(!solo_kitten.curse_time)hud_dirty=1;}
 if(solo_kitten.effect_time){solo_kitten.effect_time--;if(!solo_kitten.effect_time){solo_kitten.effect=0;hud_dirty=1;}}
}
static void record_height(INT16 height){
 if(height>(INT16)peak){UINT16 next;peak=height;next=base_meters+(peak>>2);if(next!=score){score=next;hud_dirty=1;}}
}
static void update_solo_camera_and_fall(void){
 record_height(solo_kitten.ph>>4);
 if(solo_kitten.grounded&&(solo_kitten.ph>>4)>40&&(solo_kitten.ph>>4)-40>floor_cam)floor_cam=(solo_kitten.ph>>4)-40;
 {INT16 target=(solo_kitten.ph>>4)-40;if(target<(INT16)floor_cam)target=floor_cam;
 if(target>(INT16)cam)cam+=(target-cam>2)?2:target-cam;
 else if(target<(INT16)cam)cam-=(cam-target>2)?2:cam-target;}
 if(!ck_bubble&&(solo_kitten.ph>>4)<(INT16)cam-24){
  if(ck_rescue_tick(&solo_kitten.px,&solo_kitten.ph,heights,1)){solo_kitten.vx=solo_kitten.vy=0;solo_kitten.grounded=0;solo_kitten.hurt=90;hud_dirty=1;}
  else {death_item=255;die();}
 }
}

static void movement(void){
 ck_move_kitten(&solo_kitten, row_tags, INPUT_LEFT, INPUT_RIGHT, INPUT_A, INPUT_A_PRESSED, &sound_timer);
 update_solo_camera_and_fall();
}
static void celebrate_height(void){
 milestone_height=score/100*100;
 milestone_time=96;
 milestone_len=ck_milestone_art(milestone_height,milestone_label);
 if(!coop_active&&!(milestone_height%300)&&lives<5)lives++;hud_dirty=1;shown_milestone=255;
 audio_claim();NR10_REG=0;NR11_REG=0x80;NR12_REG=0xB3;NR13_REG=0xB0;NR14_REG=0x86;sound_timer=36;
}
static void height_progress(void){
 UBYTE z=score>=700?7:(UBYTE)(score/100);if(z!=biome){biome=z;hud_dirty=1;}
 if(ck_scenery_tick(biome,cam+base_meters*4))invalidate();
 if(score>=milestone_next&&milestone_next<=65500){celebrate_height();milestone_next=milestone_height<65500?milestone_height+100:65535;}
}
static void feedback_tick(void){
 UBYTE i;
 if(hit_reaction)--hit_reaction;
 if(refill_time&&!--refill_time)hud_dirty=1;
 if(hint_active&&clock_frames==100){hint_active=0;shown_bars[0]=255;hud_dirty=1;}
 for(i=0;i<2;i++)if(landing_fx[i].timer){--landing_fx[i].timer;if(landing_fx[i].timer==14)dirty_object_tops(&landing_fx[i]);}
 if(lost_heart_time){--lost_heart_time;if(!(ticks&1))lost_heart_h++;}
 if(milestone_time){
  --milestone_time;if(milestone_time==84||milestone_time==72){NR13_REG=milestone_time==84?0x20:0x80;NR14_REG=0x87;}
  if(!milestone_time)hud_dirty=1;
 }
 if(!coop_active&&!(clock_frames&7)&&(shown_bars[0]!=timer_width(solo_kitten.curse_time,480)||shown_bars[1]!=timer_width(shield,shield_total)||shown_bars[2]!=timer_width(solo_kitten.effect_time,960)))hud_dirty=1;
}
static void coop_screen(UBYTE mode){
 if(coop_active){
  coop_active=0;sound_timer=0;music_global_mute_mask=0;
  music_effective_mute=driver_set_mute_mask(0);
 }
 ck_mode=mode;
 win_pos_x=win_dest_pos_x=0;
 hud_dirty=1;
 hud();
}
static void versus_balloon(void){
 UBYTE collector;
 if(balloon_on){
  if(!(ticks&1))++balloon_h;
  if(balloon_h>cam+144||(INT16)balloon_h<(INT16)cam-24)balloon_on=0;
  else if((collector=ck_link_refill(&solo_kitten,balloon_x,balloon_h))!=0){
   refill_player=collector;refill_time=36;balloon_on=0;hud_dirty=1;sfx(5);
  }
 }else if(balloon_timer)--balloon_timer;
 else if(!link_charges[0]||!link_charges[1]){
  balloon_on=1;balloon_type=8;balloon_h=cam;
  balloon_x=4+rand8()%(CK_FIELD_WIDTH-24);balloon_timer=180;
 }
}
static UBYTE coop_update(void){
 UBYTE controls[2],result;
 if(!coop_active&&INPUT_SELECT_PRESSED&&ck_mode!=CK_COOP_LOBBY){
  ck_link_stop();replay_results=0;coop_screen(CK_COOP_LOBBY);return 0;
 }
 if(ck_mode==CK_COOP_LOBBY){
  if(INPUT_START_PRESSED){start_solo();hud();}
  else if(INPUT_A_PRESSED||INPUT_B_PRESSED){
   replay_role=INPUT_A_PRESSED?CK_LINK_HOST:CK_LINK_JOIN;ck_link_start(replay_role,host_versus);
   coop_screen(CK_COOP_WAIT);
  }else if(INPUT_LEFT_PRESSED||INPUT_RIGHT_PRESSED){
   host_versus=!host_versus;coop_screen(CK_COOP_LOBBY);
  }
  return 0;
 }
 if(ck_mode>=CK_COOP_LOST){if(ck_mode!=CK_COOP_LOST&&INPUT_A_PRESSED){replay_results=ck_mode;host_versus=link_versus;ck_link_start(replay_role,host_versus);coop_screen(CK_COOP_WAIT);}return 0;}
 result=ck_link_tick((INPUT_LEFT?CK_LINK_LEFT:0)|(INPUT_RIGHT?CK_LINK_RIGHT:0)|(INPUT_A?CK_LINK_JUMP:0)|((coop_active&&INPUT_SELECT)?CK_LINK_BUBBLE:0)|((coop_active&&INPUT_START)?CK_LINK_START:0),controls);
 if(result==CK_LINK_LOST){replay_results=0;coop_screen(CK_COOP_LOST);return 0;}
 if(result!=CK_LINK_STEP)return 0;
 if(ck_mode==CK_COOP_WAIT){
  rng=0xACE1;reset_game();coop_active=1;lives=5;ck_coop_reset(&solo_kitten,ck_link_versus);balloon_timer=180;
 }
 result=ck_coop_pause(controls,&pause_game);
 if(result==CK_COOP_EXIT){return_to_title();return 0;}
 if(result==CK_COOP_PAUSE_CHANGED){if(pause_game)ck_pause_art();hud_dirty=1;hud();}
 if(result!=CK_COOP_PLAY)return 0;
 ++ticks;++clock_frames;
 feedback_tick();
 ck_coop_move(&solo_kitten,row_tags,controls,&sound_timer);
 if(!solo_kitten.bubble)record_height(solo_kitten.ph>>4);
 if(!coop_kitten.bubble)record_height(coop_kitten.ph>>4);
 if(!ck_coop_camera(&solo_kitten,&cam,&floor_cam,heights)){
  ck_link_stop();coop_screen(link_versus?CK_VERSUS_OVER:CK_COOP_OVER);return 0;
 }
 if(link_versus&&(shown_lives&48)!=((link_charges[0]<<4)|(link_charges[1]<<5)))hud_dirty=1;
 update_drops();
 if(link_versus){
  if(link_defeat[0]!=CK_LINK_ALIVE||link_defeat[1]!=CK_LINK_ALIVE){
   ck_link_stop();coop_screen(CK_VERSUS_OVER);return 0;
  }
  versus_balloon();
 }
 if(!lives){ck_link_stop();coop_screen(CK_COOP_NO_HEARTS);return 0;}
 return 1;
}
void platform_init(void) BANKED {ck_active=1;ready=0;ck_mode=0;host_versus=hint_seen=0;ck_link_stop();}
void platform_update(void) BANKED {
 UBYTE i;UINT16 pile_mean;
 if(!ready){
  ready=1;load_best();rng=0xACE1;reset_game();ck_mode=0;hud_dirty=1;win_pos_y=win_dest_pos_y=0;
  // Split at the signed BG tile boundary; upper IDs live at $8800.
  ck_load_art();
  PLAYER.flags|=ACTOR_FLAG_HIDDEN;PLAYER.flags&=~ACTOR_FLAG_COLLISION;
  NR52_REG=0x80;NR50_REG=0x77;NR51_REG=0xFF;invalidate();
 }
 ENABLE_RAM;SWITCH_RAM(1);
 if(!coop_active&&ck_mode<CK_COOP_LOBBY&&ck_mode!=3)ticks++;
 win_pos_x=win_dest_pos_x=(ck_mode==1||ck_mode==3)?CK_FIELD_WIDTH:0;text_drawn=1;show_actors_on_overlay=1;
 if(ck_mode==0){
  rng+=ticks;
  if(INPUT_SELECT_PRESSED){reset_game();coop_screen(CK_COOP_LOBBY);return;}
  if(INPUT_START_PRESSED||INPUT_A_PRESSED)start_solo();hud();return;
 }
 if(coop_active||ck_mode>=CK_COOP_LOBBY){if(!coop_update())return;}
 else {
 if(ck_mode==3){if(death_delay)--death_delay;if(!death_delay){ck_mode=2;hud_dirty=1;win_pos_x=win_dest_pos_x=0;music_global_mute_mask=0;music_effective_mute=driver_set_mute_mask(0);sound_timer=0;if(new_best)sfx(6);}hud();return;}
 if(ck_mode==2){if(sound_timer)ck_finish_sfx(&sound_timer);if(INPUT_A_PRESSED)reset_game();else hud();return;}
 if(INPUT_START_PRESSED){pause_game=!pause_game;if(pause_game)ck_pause_art();hud_dirty=1;}
 if(pause_game){if(INPUT_SELECT_PRESSED){return_to_title();return;}hud();return;}
 clock_frames++;if(solo_kitten.hurt)--solo_kitten.hurt;
 feedback_tick();if(ck_rescue_tick(&solo_kitten.px,&solo_kitten.ph,heights,INPUT_SELECT_PRESSED)){solo_kitten.vx=solo_kitten.vy=0;solo_kitten.grounded=0;solo_kitten.hurt=90;hud_dirty=1;if((solo_kitten.ph>>4)>40)cam=(solo_kitten.ph>>4)-40;}else movement();if(ck_mode!=1){hud();return;}update_drops();if(ck_mode!=1)return;powers();
 pile_mean=0;for(i=0;i<CK_FIELD_TILES;i++)pile_mean+=heights[i];pile_mean/=CK_FIELD_TILES;
 if(pile_mean>40 && pile_mean-40>floor_cam)floor_cam=pile_mean-40;
 }
 height_progress();
 // Prune the retired ring rows and periodically rebase by a multiple of 512px.
 // ph uses signed 16-bit subpixels, so rebase at 1536px, preserving screen and ring indices.
 if(cam>=1536){
  cam-=1024;floor_cam=floor_cam>1024?floor_cam-1024:0;peak-=1024;solo_kitten.ph-=16384;base_meters+=256;
  if(coop_active)ck_coop_rebase();
  for(i=0;i<64;i++)row_tags[i]=row_tags[i]>=128?row_tags[i]-128:-1;
  for(i=0;i<20;i++)heights[i]=heights[i]>1024?heights[i]-1024:0;
  for(i=0;i<2;i++)if(fall[i].state==2)fall[i].h-=1024;
  if(balloon_on)balloon_h-=1024;for(i=0;i<2;i++)if(landing_fx[i].timer)landing_fx[i].surface-=1024;if(lost_heart_time)lost_heart_h-=1024;invalidate();
 }
 // Keep exactly the visible 512px ring; discard rows just below the camera.
 /* Row tags reject retired terrain without clearing live platforms. */
 if(sound_timer)ck_finish_sfx(&sound_timer);

 hud();
}
