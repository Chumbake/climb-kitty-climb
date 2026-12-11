"""Run the actual engine extension against small host-side hardware stubs."""
from pathlib import Path
import re, subprocess, tempfile, sys, json
root=Path(__file__).resolve().parents[1]
s=(root/'plugins/kitten/engine/src/states/platform.c').read_text()
engine=root/'plugins/kitten/engine'
def engine_header(name):
 return '\n'.join(line for line in (engine/'include'/name).read_text().splitlines()
                  if not line.startswith(('#include', '#ifndef', '#define CLIMB_KITTEN_', '#endif')))
sources=[(engine/'src/core'/name).read_text() for name in ('kitten_motion.c','kitten_coop.c','kitten_screen.c')]
s='\n'.join([*(engine_header(name) for name in ('kitten_drop.h','kitten_motion.h','kitten_link.h','kitten_screen.h','kitten_coop.h')), *sources, s])
s=re.sub(r'^#include.*$','',s,flags=re.M).replace('#pragma bank 255','')
s=s.replace('(UBYTE *)(0xA000u + (UINT16)(r)*20u)','(UBYTE *)(test_ram + (UINT16)(r)*20u)').replace('(UBYTE *)(0xA500u + (UINT16)(r)*20u)','(UBYTE *)(test_ram + 1280 + (UINT16)(r)*20u)')
s=s.replace('((UBYTE *)0xA800)','((UBYTE *)(test_ram+2048))').replace('((UBYTE *)0xAF00)','((UBYTE *)(test_ram+3840))')
s=s.replace('((UBYTE *)0xAF80)','((UBYTE *)(test_ram+3968))')
s=s.replace('(UBYTE *)(0xB680u + (UINT16)(r)*14u)','(UBYTE *)(test_ram+5760+(UINT16)(r)*14u)').replace('(void*)0xB680','(void*)(test_ram+5760)')
s=s.replace('(void*)0xA000','(void*)test_ram').replace('(void*)0xA500','(void*)(test_ram+1280)')
s=s.replace('static void hud_ink(UBYTE x,UBYTE y,UBYTE color){','static void hud_ink(UBYTE x,UBYTE y,UBYTE color){hud_pixel_calls++;')
s=s.replace('static inline UBYTE ck_tile_at(const INT16 *row_tags, INT16 row, UBYTE col){','static inline UBYTE ck_tile_at(const INT16 *row_tags, INT16 row, UBYTE col){world_cell_reads++;')
s=s.replace('(OAM_item_t *)((UINT16)__render_shadow_OAM<<8)','test_oam')
s=s.replace('((const UBYTE *)0xB840)','((const UBYTE *)(test_ram+6208))').replace('((const UBYTE *)0xBA00)','((const UBYTE *)(test_ram+6656))')
drop_type=engine_header('kitten_drop.h')
s=s.replace(drop_type,'')
macros='\n'.join(l for l in (root/'plugins/kitten/engine/include/kitten_art.h').read_text().splitlines() if l.startswith('#define'))
header=r'''
#include <stdint.h>
#include <string.h>
#include <assert.h>
#include <stdio.h>
typedef uint8_t UBYTE;typedef int8_t BYTE;typedef int16_t WORD;typedef uint16_t UWORD;typedef uint16_t UINT16;typedef int16_t INT16;
#define MUSIC_CH_1 1
#define MUSIC_CH_4 8
static UBYTE music_global_mute_mask,music_effective_mute;
static UBYTE driver_set_mute_mask(UBYTE m){return m;}
#define DISPLAY_OFF
#define DISPLAY_ON
#define LCDCF_BG8000 16
static UBYTE LCDC_REG;
#define CRITICAL
#define BANKED
#define ENABLE_RAM
#define DISABLE_RAM
#define SWITCH_RAM(x)
#define RGB(r,g,b) ((r)|((g)<<5)|((b)<<10))
#define S_FLIPX 32
#define ACTOR_FLAG_HIDDEN 1
#define ACTOR_FLAG_COLLISION 2
static UBYTE VBK_REG;static int hud_pixel_calls,world_cell_reads;
static UBYTE test_ram[8192];typedef struct {UWORD colors[4];} palette_entry_t;static palette_entry_t BkgPalette[8],SprPalette[8];
static UBYTE win_pos_x,win_dest_pos_x,win_pos_y,win_dest_pos_y,text_drawn,show_actors_on_overlay,allocated_hardware_sprites,__render_shadow_OAM;
static INT16 draw_scroll_x,draw_scroll_y,scroll_x,scroll_y;
static struct {UBYTE flags;} PLAYER;
typedef struct {UBYTE y,x,tile,prop;} OAM_item_t;static OAM_item_t test_oam[40];
static int left,right,a,bp,ap,startp;
#define INPUT_LEFT left
#define INPUT_LEFT_PRESSED left
#define INPUT_RIGHT_PRESSED right
#define INPUT_RIGHT right
#define INPUT_A a
#define INPUT_A_PRESSED ap
#define INPUT_B_PRESSED bp
#define INPUT_START_PRESSED startp
#define INPUT_START startp
#define INPUT_SELECT_PRESSED selectp
#define INPUT_SELECT selectp
static int selectp;
static UBYTE window_vram[4096];static int tile_uploads;
static UBYTE window_map[18][32];static int window_writes;
static void set_win_tiles(int x,int y,int w,int h,const void*p){int xx,yy;const UBYTE*t=p;if(VBK_REG)return;window_writes++;for(yy=0;yy<h;yy++)for(xx=0;xx<w;xx++)window_map[y+yy][x+xx]=*t++;}
static UBYTE world_map[32][32],world_attrs[32][32];
static void set_bkg_tiles(int x,int y,int w,int h,const void*p){int xx,yy;const UBYTE*t=p;for(yy=0;yy<h;yy++)for(xx=0;xx<w;xx++){if(VBK_REG)world_attrs[y+yy][x+xx]=*t++;else world_map[y+yy][x+xx]=*t++;}}
static void set_bkg_palette(int x,int n,const void*p){}
static void set_sprite_palette(int x,int n,const void*p){}
static void set_bkg_data(int x,int n,const void*p){if(VBK_REG){memcpy(window_vram+x*16,p,n*16);tile_uploads+=n;}}
static UBYTE sprite_vram[2048];static void set_sprite_data(int x,int n,const void*p){if(!VBK_REG){assert(x*16+n*16<=2048);memcpy(sprite_vram+x*16,p,n*16);}}
static int art_loads;void ck_load_art(void){art_loads++;}


'''
registers=sorted(set(re.findall(r'\b(?:NR\d+)_REG\b',s+(root/'plugins/kitten/engine/src/core/kitten_sound.c').read_text())))
score_source=(root/'plugins/kitten/engine/src/core/kitten_score.c').read_text()
score_source=re.sub(r'^#include.*$','',score_source,flags=re.M).replace('#pragma bank 255','')
palette_source=(root/'plugins/kitten/engine/src/core/kitten_palettes.c').read_text()
header+=re.sub(r'^#include.*$','',palette_source,flags=re.M).replace('#pragma bank 255','')
hud_source=(root/'plugins/kitten/engine/src/core/kitten_hud.c').read_text()
hud_source=hud_source.replace('((UBYTE *)0xA800)','((UBYTE *)(test_ram+2048))').replace('((UBYTE *)0xAF00)','((UBYTE *)(test_ram+3840))')
hud_source=re.sub(r'^#include.*$','',hud_source,flags=re.M).replace('#pragma bank 255','')+ '\n#undef HUD_PIXELS\n#undef HUD_DIRTY\n' 
scoremap=(root/'plugins/kitten/engine/src/core/kitten_scoremap.c').read_text()
header+=re.sub(r'^#include.*$','',scoremap,flags=re.M).replace('#pragma bank 255','')
rescue=(root/'plugins/kitten/engine/src/core/kitten_rescue.c').read_text()
header+=re.sub(r'^#include.*$','',rescue,flags=re.M).replace('#pragma bank 255','')
art=(root/'plugins/kitten/engine/src/core/kitten_art.c').read_text()
header+=re.search(r'const unsigned char ck_object_tables\[\] = \{.*?\};',art,re.S)[0]
header+=re.search(r'const unsigned char ck_object_sprites\[\] = \{.*?\};',art,re.S)[0]
header+='\n'+drop_type+'\n'
header+=art[art.index('void ck_object_load('):]
s+='\n'+re.sub(r'^#include.*$','',(engine/'src/core/kitten_dropspawn.c').read_text(),flags=re.M).replace('#pragma bank 255','')
sound=(root/'plugins/kitten/engine/src/core/kitten_sound.c').read_text()
# Registers are declared later; append the sound helper after declarations.
header+=score_source
title_source=(root/'plugins/kitten/engine/src/core/kitten_title.c').read_text()
header+=re.sub(r'^#include.*$','',title_source,flags=re.M).replace('#pragma bank 255','')
header+='\nstatic UBYTE '+','.join(registers)+';\n#define CK_ENABLE_BONUS_DATA\n'+re.sub(r'0x(B[0-9A-F]{3})',lambda m:'(test_ram+'+str(int(m[1],16)-0xA000)+')',(root/'plugins/kitten/engine/include/kitten_art.h').read_text())+'\n'
header+=hud_source
header+=re.sub(r'^#include.*$','',(engine/'src/core/kitten_pause.c').read_text(),flags=re.M).replace('#pragma bank 255','')
header+=re.sub(r'^#include.*$','',sound,flags=re.M).replace('#pragma bank 255','')
scenery=(root/'plugins/kitten/engine/src/core/kitten_scenery.c').read_text()
scenery=scenery.replace('(void*)0xB840','(void*)(test_ram+6208)').replace('(void*)0xBA00','(void*)(test_ram+6656)')
header+=re.sub(r'^#include.*$','',scenery,flags=re.M).replace('#pragma bank 255','')
header+=re.sub(r'^#include.*$','',(root/'plugins/kitten/engine/src/core/kitten_death.c').read_text(),flags=re.M).replace('#pragma bank 255','')
link_stubs = r"""
static UBYTE test_players[2], test_link_result, test_role;
UBYTE ck_link_versus;
void ck_link_start(UBYTE role, UBYTE versus){test_role=role;ck_link_versus=versus;}
void ck_link_stop(void){test_role=0;}
UBYTE ck_link_tick(UBYTE controls, UBYTE *players){
 memcpy(players,test_players,2);
 return test_link_result;
}
"""
tests=r'''
static UBYTE hud_at(int x,int y){int o=((y/8)*6+x/8)*16+(y%8)*2;o=window_map[y/8][x/8]*16+(y%8)*2;return ((window_vram[o]>>(7-x%8))&1)|(((window_vram[o+1]>>(7-x%8))&1)<<1);}
static void fresh(void){memcpy(test_ram+4096,ck_object_tables,1664);left=right=a=bp=ap=startp=selectp=0;rng=0xACE1;reset_game();}
int main(void){
 UBYTE i;UWORD gray[4];INT16 oldx;
 fresh();ck_mode=0;title_loaded=0;hud_dirty=1;hud();assert(title_loaded&&window_map[0][0]==ck_title_map[0]&&!memcmp(BkgPalette,ck_title_palettes,64));
 {int loads=art_loads;reset_game();assert(!title_loaded&&art_loads==loads+1&&ck_mode==1);}
 // Solo PAWS freezes gameplay, resumes in place, and Select returns to title without spending a bubble.
 fresh();ready=1;startp=1;platform_update();assert(pause_game);startp=0;{UINT16 frozen=clock_frames;INT16 x=solo_kitten.px;right=1;platform_update();assert(clock_frames==frozen&&solo_kitten.px==x);right=0;startp=1;platform_update();assert(!pause_game);startp=0;platform_update();startp=1;platform_update();startp=0;selectp=1;platform_update();selectp=0;assert(ck_mode==0&&!pause_game&&!coop_active&&ck_bubbles==3&&title_loaded);}
 // Warning art uploads are spread over four updates, before the object falls.
 fresh();start_drop(0);{int n;UBYTE kind=fall[0].kind;for(n=0;n<4;n++)update_drops();assert(fall[0].state==1&&fall[0].art_step==4);assert(!memcmp(sprite_vram+48*16,ck_object_sprites+kind*128,128));}
 // Linked results replay with the same role/mode; each player starts a new handshake with A.
 fresh();ready=1;coop_active=0;ck_mode=CK_VERSUS_OVER;link_versus=1;replay_role=CK_LINK_JOIN;ap=1;platform_update();ap=0;assert(ck_mode==CK_COOP_WAIT&&test_role==CK_LINK_JOIN&&ck_link_versus==1&&replay_results==CK_VERSUS_OVER);assert(window_map[15][2]==18&&window_map[16][1]==23);
 // Competitive HUD displays one icon per available rescue, removed on use.
 fresh();coop_active=1;ck_coop_reset(&solo_kitten,1);hud();assert(hud_at(22,74)==1&&hud_at(22,114)==1);link_charges[0]=0;hud_dirty=1;hud();assert(!hud_at(22,74)&&hud_at(22,114)==1);
 refill_player=2;refill_time=1;hud_dirty=1;hud();assert(hud_at(22,114)==3&&hud_at(32,117)==3);
 feedback_tick();hud();assert(hud_at(22,114)==1&&!hud_at(32,117));
 // The hint appears only on the first solo start and expires before the first drop.
 fresh();hint_seen=0;ck_mode=0;startp=1;platform_update();startp=0;assert(hint_seen&&hint_active);
 clock_frames=99;platform_update();assert(!hint_active);
 return_to_title();startp=1;platform_update();startp=0;assert(!hint_active);
 host_versus=ck_link_versus=link_versus=0;test_role=0;test_link_result=CK_LINK_WAIT;test_players[0]=test_players[1]=0;
 // Music channels must be unmuted in the real update path after a sound ends.
 fresh();ready=1;sound_timer=0;sfx(4);assert(music_effective_mute==9&&sound_timer==4);
 {int n;for(n=0;n<4;n++)platform_update();}assert(!sound_timer&&!music_global_mute_mask&&!music_effective_mute);
 // Three manual rescues: phase above pile, align over a support, then release.
 fresh();heights[10]=80;solo_kitten.px=16*16;solo_kitten.ph=-16*16;
 assert(ck_rescue_tick(&solo_kitten.px,&solo_kitten.ph,heights,1)&&ck_bubbles==2&&ck_bubble);
 {int n=0;while(ck_bubble&&n++<200)ck_rescue_tick(&solo_kitten.px,&solo_kitten.ph,heights,0);assert(n<200&&solo_kitten.ph>=104*16&&solo_kitten.px==80*16);}
 {int hearts=lives;ck_bubble=1;damage();assert(lives==hearts);ck_bubble=0;}
 ck_rescue_tick(&solo_kitten.px,&solo_kitten.ph,heights,1);while(ck_bubble)ck_rescue_tick(&solo_kitten.px,&solo_kitten.ph,heights,0);
 ck_rescue_tick(&solo_kitten.px,&solo_kitten.ph,heights,1);while(ck_bubble)ck_rescue_tick(&solo_kitten.px,&solo_kitten.ph,heights,0);assert(!ck_bubbles);
 assert(!ck_rescue_tick(&solo_kitten.px,&solo_kitten.ph,heights,1));
 fresh();solo_kitten.curse_kind=7;solo_kitten.curse_time=480;ap=1;a=1;movement();assert(solo_kitten.vy==60);ap=a=0;
 fresh();solo_kitten.curse_kind=7;solo_kitten.curse_time=480;right=1;movement();assert(solo_kitten.vx>0);right=0;
 // After releasing above real furniture, the ordinary floor collision lands safely.
 fresh();{Drop obj={2,10,2,2,0,0,2};int n=0;land_drop(&obj,64);solo_kitten.ph=0;solo_kitten.px=16*16;
 ck_rescue_tick(&solo_kitten.px,&solo_kitten.ph,heights,1);while(ck_bubble&&n++<200)ck_rescue_tick(&solo_kitten.px,&solo_kitten.ph,heights,0);assert(n<200);
 solo_kitten.hurt=90;solo_kitten.vy=0;solo_kitten.grounded=0;for(n=0;n<40&&!solo_kitten.grounded;n++)movement();assert(solo_kitten.grounded&&solo_kitten.ph==96*16&&lives==3);}
 // Bubble indicators disappear one at a time and clear spent positions.
 fresh();hud();assert(hud_at(10,64)==1&&hud_at(22,64)==1&&hud_at(34,64)==1);
 ck_bubbles=2;hud_dirty=1;hud();assert(hud_at(10,64)==1&&hud_at(22,64)==1&&!hud_at(34,64));
 ck_bubbles=0;hud_dirty=1;hud();assert(!hud_at(10,64)&&!hud_at(22,64)&&!hud_at(34,64));
 // Two simultaneous object slots must retain independent textures.
 fresh();ck_object_load(8,0);ck_object_load(12,1);
 assert(!memcmp(sprite_vram+48*16,ck_object_sprites+8*128,128));
 assert(!memcmp(sprite_vram+56*16,ck_object_sprites+12*128,128));
 ck_object_load(11,1);assert(!memcmp(sprite_vram+48*16,ck_object_sprites+8*128,128));
 assert(CK_OBJECT_COUNT==52&&CK_BG_COUNT==231&&CK_SPR_COUNT==78);
 // Every panorama is decorative: empty terrain stays empty and the map
 // preserves the scenery palette/bank/flip attributes, even for high tile IDs.
 for(i=0;i<8;i++){int rr,col;UBYTE saved[64];fresh();ready=1;biome=i;cam=400;memcpy(saved,BkgPalette,64);ck_load_scenery(i);
  assert(!memcmp(saved,BkgPalette,48)&&!memcmp(saved+56,(UBYTE*)BkgPalette+56,8));assert(!memcmp((UBYTE*)BkgPalette+48,scenery_colors+i*4,8));invalidate();ck_scroll();
  for(rr=49;rr<68;rr++)for(col=0;col<14;col++){int m=(16-rr)&31,at=m*14+col;
   assert(!ck_tile_at(row_tags,rr,col));assert(world_map[m][col]==sky_at(rr,col));
  }
 }
 // Backgrounds do not wrap at 256px; preparation is bounded to one tile/update.
 fresh();assert(sky_at(32,0)==41&&sky_at(64,0)==41);
 {int n;UBYTE saved[14];memcpy(saved,terrain_row(0),14);for(n=0;n<55;n++){assert(!ck_scenery_tick(0,256+n*2));assert(upload==n+1);}assert(ck_scenery_tick(1,366));assert(ck_scenery_stage==1&&prepared==1);ck_scenery_tick(1,368);assert(prepared==1);assert(!memcmp(saved,terrain_row(0),14));}
 // A fatal collision records the object and cannot overwrite the fail tone with landing audio.
 fresh();best=65535;lives=1;fall[0].state=2;fall[0].kind=3;fall[0].x=6;fall[0].w=4;fall[0].h=0;fall[0].speed=2;update_drops();assert(ck_mode==3&&death_item==3&&sound_timer==90&&NR10_REG==0x5E);
 // Occupied inventory blocks every balloon, including curses and refills, without stopping ascent.
 {int kind;for(kind=1;kind<=8;kind++){fresh();ck_bubbles=1;slot=2;balloon_on=1;balloon_type=kind;balloon_x=48;balloon_h=0;ticks=0;powers();assert(slot==2&&balloon_on&&balloon_h==1&&ck_bubbles==1&&!solo_kitten.curse_time);}}
 // Empty slots collect ordinary items and immediate, capped bubble refills.
 fresh();balloon_on=1;balloon_type=1;balloon_x=48;balloon_h=0;powers();assert(slot==1&&!balloon_on);
 fresh();ck_bubbles=1;balloon_on=1;balloon_type=8;balloon_x=48;balloon_h=0;powers();assert(ck_bubbles==2&&!slot&&!balloon_on);
 ck_bubbles=3;balloon_on=1;balloon_type=8;powers();assert(ck_bubbles==3&&!slot&&!balloon_on);
 fresh();{int n,refills=0;for(n=0;n<300;n++){ck_bubbles=3;balloon_on=0;balloon_timer=0;powers();assert(balloon_type!=8);}
 for(n=0;n<300;n++){ck_bubbles=1;balloon_on=0;balloon_timer=0;powers();if(balloon_type==8)refills++;}assert(refills>10&&refills<150);}
 // Full-duration timers expire at the doubled duration, without overflow.
 fresh();slot=3;bp=1;powers();bp=0;{int n;for(n=0;n<359;n++){if(solo_kitten.hurt)--solo_kitten.hurt;}}assert(solo_kitten.hurt==1);
 // Freeze the death scene for the complete fail-tone delay, then A only.
 fresh();ready=1;best=65535;die();assert(death_delay==90&&ck_mode==3);ap=1;
 {INT16 frozen=solo_kitten.ph;int n;for(n=0;n<89;n++){platform_update();assert(ck_mode==3&&solo_kitten.ph==frozen);}}platform_update();assert(ck_mode==2&&!music_effective_mute);ap=0;startp=1;platform_update();assert(ck_mode==2);startp=0;ap=1;platform_update();assert(ck_mode==1);ap=0;
 // Five introductory spawns are upright, independently of landing order.
 fresh();{int n,rotated=0;for(n=0;n<5;n++){start_drop(n&1);assert(ck_object_orientation[fall[n&1].kind]==0);}for(n=0;n<100;n++){start_drop(0);if(ck_object_orientation[fall[0].kind])rotated++;}assert(rotated>20);}
 // A low, offscreen landing cannot overwrite a live row in the terrain ring.
 fresh();cam=520;row_tags[0]=64;memset(terrain_row(0),CK_OBJECT,14);{Drop o={2,0,2,1,0,0,2};land_drop(&o,0);assert(row_tags[0]==64&&terrain_row(0)[0]==CK_OBJECT);}
 // Upright/upside-down sofa pair at the reported height survives an aliased old landing.
 fresh();cam=868;{Drop lower={2,0,4,1,0,848,2},upper={2,0,4,14,0,864,2},old={2,0,4,1,0,336,2};UBYTE saved[80];int q;land_drop(&lower,848);land_drop(&upper,864);for(q=0;q<4;q++)memcpy(saved+q*20,terrain_row((106+q)&63),20);land_drop(&old,336);for(q=0;q<4;q++)assert(!memcmp(saved+q*20,terrain_row((106+q)&63),20));}
 // An object still falling down a deep shaft retires instead of wrapping terrain.
 fresh();cam=600;row_tags[0]=64;terrain_row(0)[0]=CK_OBJECT;fall[0].state=2;fall[0].kind=1;fall[0].w=4;fall[0].h=100;fall[0].speed=3;update_drops();assert(!fall[0].state&&row_tags[0]==64&&terrain_row(0)[0]==CK_OBJECT);
 // Speed shoes are never selected by new balloon spawns.
 fresh();{int n;for(n=0;n<100;n++){balloon_on=0;balloon_timer=0;powers();assert(balloon_type!=4);}}
 // Fixed digits reference two complete immutable VRAM tiles each.
 fresh();hud();assert(window_map[2][2]==108&&window_map[3][2]==109);
 fresh();lives=3;damage();assert(lives==2&&lost_heart_time==36&&solo_kitten.hurt==120&&solo_kitten.vy>0&&solo_kitten.boost_time&& !solo_kitten.grounded);
 damage();assert(lives==2); // immunity blocks repeat damage
 memset(terrain_row(0),CK_OBJECT,20);row_tags[0]=0;
 memset(terrain_row(1),CK_OBJECT,20);row_tags[1]=1;
 right=1;oldx=solo_kitten.px;for(i=0;i<10;i++)movement();assert(solo_kitten.px>oldx&&solo_kitten.ph>0); // escape solid pile
 fresh();shield=480;damage();assert(shield==0&&lives==3&&solo_kitten.hurt==120&&!lost_heart_time);
 fresh();balloon_on=1;balloon_type=6;balloon_x=48;balloon_h=0;powers();
 assert(solo_kitten.curse_time==479&&!slot&&!balloon_on); // instant curse with empty inventory
 slot=2;
 bp=1;powers();bp=0;assert(lives==4&&solo_kitten.curse_time==478); // milk doesn't cancel curse
 fresh();slot=1;bp=1;powers();bp=0;assert(shield==959); // doubled expiry
 fresh();slot=3;bp=1;powers();bp=0;assert(solo_kitten.vy==110&&solo_kitten.hurt==360&&solo_kitten.boost_time==44);
 fresh();slot=4;bp=1;powers();bp=0;assert(solo_kitten.effect==4&&solo_kitten.effect_time==959);
 fresh();slot=5;bp=1;powers();bp=0;assert(solo_kitten.effect==5&&solo_kitten.effect_time==959);
 fresh();palettes();memcpy(gray,SprPalette,8);biome=4;palettes();assert(!memcmp(gray,SprPalette,8));
 assert(((UWORD*)BkgPalette)[4]==skies[4]&&((UWORD*)BkgPalette)[20]==skies[4]); // no dark bounding box
 fresh();fall[0].state=2;fall[0].x=6;fall[0].w=3;fall[0].h=12;fall[0].speed=2;
 update_drops();assert(lives==2&&solo_kitten.hurt==120); // correct upward-positive body intersection
 fresh();assert(win_pos_x==112&&win_pos_y==0&&solo_kitten.ph==0&&solo_kitten.px==48*16);hud();
 {int previous=tile_uploads;score=1;hud_dirty=1;hud();assert(tile_uploads-previous<=12);}
 {int x,y,min=48,max=0;score=65535;hud_dirty=1;hud();for(y=20;y<32;y++)for(x=0;x<48;x++)if(hud_at(x,y)==3){if(x<min)min=x;if(x>max)max=x;}assert(min>=0&&max<40&&min+max>=36&&min+max<=40);}
 {int x,y,min=48,max=0;for(y=54;y<61;y++)for(x=0;x<48;x++)if(hud_at(x,y)==1){if(x<min)min=x;if(x>max)max=x;}assert(min+max>=46&&min+max<=48);}
 for(i=1;i<=5;i++){int x,y,off,t,expect;slot=i;hud_dirty=1;hud();
  for(y=0;y<16;y++)for(x=0;x<16;x++){t=CK_BONUS+(i-1)*4+(y>>3)*2+(x>>3);off=(t-CK_BONUS)*16+(y&7)*2;expect=((ck_bonus_data[off]>>(7-(x&7)))&1)|(((ck_bonus_data[off+1]>>(7-(x&7)))&1)<<1);assert(hud_at(16+x,84+y)==expect);}
 }
 slot=0;hud_dirty=1;hud();{int x,y;for(y=84;y<100;y++)for(x=16;x<32;x++)assert(hud_at(x,y)==0);}
 fresh();right=1;solo_kitten.hurt=120;for(i=0;i<100;i++)movement();assert(solo_kitten.px<=96*16);
 for(i=0;i<100;i++){start_drop(0);assert(fall[0].x+fall[0].w<=14);}
 assert(ck_tile_at(row_tags,-1,14)==0); // HUD is never a surface
 fresh();solo_kitten.effect=5;solo_kitten.effect_time=240;slot=1;bp=1;powers();assert(solo_kitten.effect==5&&solo_kitten.effect_time==239&&shield==959);slot=2;powers();assert(solo_kitten.effect==5&&solo_kitten.effect_time==238);
 assert(CK_SPR_COUNT<=128&&CK_BG_COUNT<=256);
 fresh();shield=480;shield_total=480;hud();assert(shown_bars[1]==12&&shown_effects[1]==1);
 shield=240;feedback_tick();hud();assert(shown_bars[1]==6&&hud_at(23,131)==1&&hud_at(24,131)==2);
 solo_kitten.curse_time=480;solo_kitten.effect=5;solo_kitten.effect_time=120;hud_dirty=1;hud();assert(shown_bars[0]==12&&shown_bars[1]==6&&shown_bars[2]==2);
 shield=solo_kitten.curse_time=solo_kitten.effect_time=0;feedback_tick();hud();assert(shown_bars[0]==0&&shown_bars[1]==0&&shown_bars[2]==0);
 fresh();{UBYTE saved[1280];Drop obj={0,3,4,4,0,0,2};int j;
  ready=1;ck_scroll();world_cell_reads=0;land_drop(&obj,0);memcpy(saved,terrain_row(0),1280);ck_scroll();assert(world_cell_reads==28&&world_map[15][4]==CK_SETTLE+17);
  world_cell_reads=0;for(j=0;j<4;j++)feedback_tick();ck_scroll();assert(world_cell_reads==28&&world_map[15][4]==CK_OBJECT+33);
  world_cell_reads=0;ck_scroll();assert(!world_cell_reads);cam=8;ck_scroll();assert(world_cell_reads==14);
  for(j=0;j<20;j++)feedback_tick();assert(!memcmp(saved,terrain_row(0),1280)&&!landing_fx[0].timer);
 }
 // All shapes land with their actual stepped heights and no rectangular fill.
 for(i=0;i<CK_OBJECT_COUNT;i++){int col,row,reads;Drop obj;fresh();ready=1;ck_scroll();world_cell_reads=0;
  memset(&obj,0,sizeof(obj));obj.kind=i;obj.w=object_widths[i];obj.x=3;obj.state=2;
  land_drop(&obj,0);ck_scroll();assert(world_cell_reads<=56);
  for(col=0;col<obj.w;col++){
   assert(heights[3+col]==ck_object_profiles[i*4+col]*8);
   for(row=0;row<ck_object_heights[i];row++)assert((ck_tile_at(row_tags,row,3+col)!=0)==(row<ck_object_profiles[i*4+col]));
  }
  world_cell_reads=0;for(row=0;row<4;row++)feedback_tick();ck_scroll();reads=world_cell_reads;assert(reads<=56);
  for(col=0;col<obj.w;col++)for(row=0;row<ck_object_profiles[i*4+col];row++){
   int art=i*8+(ck_object_heights[i]-1-row)*obj.w+col,m=(16-row)&31;
   assert(world_map[m][3+col]==ck_object_bg_tiles[art]);
   assert(world_attrs[m][3+col]==(object_pal(i)|ck_object_bg_attrs[art]));
  }
  assert(object_widths[i]*((ck_object_heights[i]+1)/2)<=4);
  // Falling render remains at most four sprites, plus the two cat sprites.
  memset(landing_fx,0,sizeof(landing_fx));fall[0]=obj;fall[0].state=2;fall[0].h=48;fall[1].state=0;
  allocated_hardware_sprites=0;ck_render();assert(allocated_hardware_sprites<=6);
 }
 // A kitten above the sofa seat is safe, while its taller arm can hit.
 fresh();fall[0].state=2;fall[0].kind=1;fall[0].x=3;fall[0].w=4;fall[0].h=2;fall[0].speed=2;solo_kitten.px=31*16;solo_kitten.ph=10*16;update_drops();assert(lives==3);
 fresh();fall[0].state=2;fall[0].kind=1;fall[0].x=3;fall[0].w=4;fall[0].h=2;fall[0].speed=2;solo_kitten.px=24*16;solo_kitten.ph=10*16;update_drops();assert(lives==2);
 // Swept landing from above is safe even with a helmet; no shield is spent.
 fresh();shield=480;fall[0].state=2;fall[0].kind=2;fall[0].x=6;fall[0].w=2;fall[0].h=48;fall[0].speed=2;
 solo_kitten.px=48*16;solo_kitten.drop_old_ph=81*16;solo_kitten.ph=77*16;solo_kitten.vy=-64;update_drops();assert(lives==3&&shield==480&&!solo_kitten.hurt&&solo_kitten.grounded&&solo_kitten.ph==78*16);
 // Riding stays exactly on the moving top, without alternating hover/fall.
 {int n;for(n=0;n<10;n++){movement();update_drops();assert(solo_kitten.ph==(fall[0].h+32)*16&&solo_kitten.grounded&&!solo_kitten.hurt);}}
 // Jumping away retains upward speed and detaches immediately.
 solo_kitten.drop_old_ph=solo_kitten.ph;solo_kitten.ph+=80;solo_kitten.vy=80;solo_kitten.grounded=0;update_drops();assert(solo_kitten.vy==80&&!solo_kitten.grounded&&!solo_kitten.hurt);
 // Crossing a top without a helmet also preserves all hearts.
 fresh();fall[0].state=2;fall[0].kind=4;fall[0].x=6;fall[0].w=4;fall[0].h=48;fall[0].speed=2;
 solo_kitten.px=48*16;solo_kitten.drop_old_ph=65*16;solo_kitten.ph=60*16;solo_kitten.vy=-72;update_drops();assert(solo_kitten.ph==62*16&&lives==3&&!solo_kitten.hurt&&solo_kitten.grounded);
 // On the low seat, stay below the adjacent high arm without a false hit.
 fresh();fall[0].state=2;fall[0].kind=1;fall[0].x=3;fall[0].w=4;fall[0].h=48;fall[0].speed=2;
 solo_kitten.px=31*16;solo_kitten.drop_old_ph=56*16;solo_kitten.ph=55*16;solo_kitten.vy=-7;update_drops();assert(solo_kitten.ph==54*16&&lives==3&&solo_kitten.grounded);
 // At ground contact, carry the rider to the final static platform height.
 fresh();fall[0].state=2;fall[0].kind=2;fall[0].x=6;fall[0].w=2;fall[0].h=1;fall[0].speed=5;
 solo_kitten.px=48*16;solo_kitten.drop_old_ph=33*16;solo_kitten.ph=32*16;solo_kitten.vy=-7;update_drops();assert(!fall[0].state&&solo_kitten.ph==32*16&&ck_tile_at(row_tags,3,6)&&lives==3);
 // A side/underside strike still damages, and a helmet still absorbs it.
 fresh();shield=480;fall[0].state=2;fall[0].x=6;fall[0].w=2;fall[0].kind=2;fall[0].h=12;fall[0].speed=2;update_drops();assert(lives==3&&!shield&&solo_kitten.hurt);
 // An off-screen fall spends exactly one bubble, even during hit immunity.
 fresh();best=65535;shield=480;floor_cam=100;cam=100;solo_kitten.ph=60*16;solo_kitten.hurt=45;movement();assert(ck_mode==1&&ck_bubble&&ck_bubbles==2&&lives==3&&shield==480&&solo_kitten.hurt==90);
 {int n;for(n=0;n<3;n++)platform_update();assert(ck_bubbles==2&&ck_mode==1);}
 // With no charges left, a fall ends the run, including during immunity.
 fresh();best=65535;ck_bubbles=0;solo_kitten.hurt=45;floor_cam=100;cam=100;solo_kitten.ph=60*16;movement();assert(ck_mode==3&&lives==3&&death_item==255);
 // Off-screen auto rescue ends over actual furniture, then lands on it.
 fresh();{Drop obj={2,10,2,2,0,0,2};int n=0;land_drop(&obj,96);floor_cam=100;cam=100;solo_kitten.ph=60*16;movement();assert(ck_bubble&&ck_bubbles==2);
 while(ck_bubble&&n++<300)platform_update();assert(n<300&&ck_bubbles==2);
 for(n=0;n<60&&!solo_kitten.grounded;n++)platform_update();assert(solo_kitten.grounded&&solo_kitten.ph==128*16&&lives==3);}

 // Tower-biased placement must no longer preferentially fill the valley.
 fresh();{int n,tower=0;for(n=0;n<14;n++)heights[n]=n<7?64:0;
  for(n=0;n<256;n++){start_drop(0);if(fall[0].x<7)tower++;assert(fall[0].x+fall[0].w<=14);}assert(tower>128);
 }
 fresh();score=100;height_progress();assert(biome==1&&milestone_time==96&&milestone_height==100&&milestone_next==200&&lives==3&&!shield&&!strcmp(milestone_label,"100 M"));
 {int j;for(j=0;j<96;j++)feedback_tick();}hud();assert(!milestone_time&&!shown_milestone);
 height_progress();assert(lives==3&&!milestone_time);score=200;height_progress();assert(biome==2&&lives==3&&!shield&&milestone_height==200);
 score=300;height_progress();assert(lives==4&&!shield);height_progress();assert(lives==4);score=600;height_progress();assert(lives==5&&!shield);
 fresh();shield=480;shield_total=480;score=100;height_progress();assert(shield==480&&shield_total==480);
 score=800;height_progress();assert(biome==7&&milestone_height==800);score=900;height_progress();assert(biome==7&&milestone_height==900);
 fresh();ck_mode=0;selectp=1;platform_update();selectp=0;assert(ck_mode==CK_COOP_LOBBY);
 ap=1;platform_update();ap=0;assert(ck_mode==CK_COOP_WAIT&&test_role==CK_LINK_HOST);
 platform_update();assert(ck_mode==CK_COOP_WAIT);
 test_link_result=CK_LINK_STEP;test_players[0]=CK_LINK_RIGHT|CK_LINK_JUMP;test_players[1]=CK_LINK_LEFT;
 platform_update();assert(ck_mode==1&&coop_active&&solo_kitten.px>24*16&&coop_kitten.px<72*16);
 assert(solo_kitten.ph>0&&coop_kitten.ph==0);
 {
  UINT16 frozen=clock_frames;INT16 x=solo_kitten.px;
  test_players[0]=CK_LINK_START;test_players[1]=CK_LINK_START;
  platform_update();assert(pause_game&&coop_active&&test_role==CK_LINK_HOST);
  test_players[1]|=CK_LINK_LEFT;platform_update();
  assert(pause_game&&clock_frames==frozen&&solo_kitten.px==x);
  test_players[0]=test_players[1]=0;platform_update();
  test_players[1]=CK_LINK_START;platform_update();assert(!pause_game&&clock_frames==frozen);
  platform_update();assert(!pause_game&&clock_frames==frozen+1);
 }
 solo_kitten.grounded=coop_kitten.grounded=0;
 solo_kitten.ph=30*16;coop_kitten.ph=85*16;
 assert(ck_coop_camera(&solo_kitten,&cam,&floor_cam,heights)&&cam==0);
 {
  int n;UINT16 before;
  coop_kitten.ph=88*16;coop_kitten.grounded=1;
  assert(ck_coop_camera(&solo_kitten,&cam,&floor_cam,heights)&&cam==0&&floor_cam==24);
  for(n=0;n<100&&cam<24;n++){
   before=cam;
   assert(ck_coop_camera(&solo_kitten,&cam,&floor_cam,heights)&&cam>=before&&cam<=before+2);
  }
  assert(cam==24);
  coop_kitten.grounded=0;coop_kitten.ph=136*16;
  for(n=0;n<10;n++)assert(ck_coop_camera(&solo_kitten,&cam,&floor_cam,heights));
  assert(cam>24);
  before=cam;coop_kitten.ph=88*16;
  assert(ck_coop_camera(&solo_kitten,&cam,&floor_cam,heights)&&cam==before);
 }
 assert(lives==5&&!link_hearts_used[0]&&!link_hearts_used[1]);
 cam=100;floor_cam=100;solo_kitten.ph=75*16;coop_kitten.ph=150*16;
 heights[9]=heights[10]=120;
 assert(ck_coop_camera(&solo_kitten,&cam,&floor_cam,heights)&&solo_kitten.bubble&&!coop_kitten.bubble);
 assert(!ck_coop_hit(&solo_kitten,&lives)&&lives==5);
 {int n;for(n=0;n<100&&solo_kitten.bubble;n++)assert(ck_coop_camera(&solo_kitten,&cam,&floor_cam,heights));}
 assert(!solo_kitten.bubble&&solo_kitten.ph==136*16&&solo_kitten.hurt==90&&lives==5);
 assert(!ck_coop_hit(&solo_kitten,&lives)&&lives==5);
 assert(ck_link_hit(&coop_kitten,&lives,1,2)&&lives==4&&!ck_link_hit(&coop_kitten,&lives,1,2));
 solo_kitten.hurt=0;assert(ck_link_hit(&solo_kitten,&lives,0,2)&&lives==3);
 solo_kitten.hurt=0;assert(ck_link_hit(&solo_kitten,&lives,0,2)&&lives==2);
 {
  int attempt,n;
  for(attempt=0;attempt<6;attempt++){
   solo_kitten.ph=75*16;
   assert(ck_coop_camera(&solo_kitten,&cam,&floor_cam,heights)&&solo_kitten.bubble);
   for(n=0;n<100&&solo_kitten.bubble;n++)
    assert(ck_coop_camera(&solo_kitten,&cam,&floor_cam,heights));
   assert(!solo_kitten.bubble&&lives==2);
  }
 }
 {
  KittenMotion was_host=solo_kitten,was_guest=coop_kitten;
  solo_kitten.ph=coop_kitten.ph=0;
  assert(!ck_coop_camera(&solo_kitten,&cam,&floor_cam,heights)&&solo_kitten.bubble&&coop_kitten.bubble);
  solo_kitten=was_host;coop_kitten=was_guest;
  solo_kitten.bubble=1;solo_kitten.ph=136*16;coop_kitten.ph=0;
  assert(!ck_coop_camera(&solo_kitten,&cam,&floor_cam,heights));
  solo_kitten=was_host;coop_kitten=was_guest;
 }
 test_players[0]=test_players[1]=CK_LINK_BUBBLE;
 platform_update();assert(ck_mode==CK_COOP_OVER&&!coop_active&&lives==2);
 assert(link_hearts_used[0]==2&&link_hearts_used[1]==1&&window_map[13][13]==29&&window_map[14][13]==28);
 fresh();coop_active=1;lives=1;ck_coop_reset(&solo_kitten,0);
 fall[0]=(Drop){2,3,2,2,0,2,1};test_players[0]=test_players[1]=0;
 platform_update();assert(ck_mode==CK_COOP_NO_HEARTS&&!coop_active&&!lives);
 assert(link_defeat[0]==2&&window_map[10][2]==12&&window_map[11][2]==8&&window_map[13][2]==7);
 assert(link_hearts_used[0]==1&&link_hearts_used[1]==0);
 fresh();coop_active=1;ck_coop_reset(&solo_kitten,0);
 test_players[0]=CK_LINK_START;platform_update();assert(pause_game);
 test_players[0]=CK_LINK_BUBBLE;platform_update();assert(ck_mode==0&&!coop_active);
 fresh();coop_active=1;ck_coop_reset(&solo_kitten,0);
 test_link_result=CK_LINK_LOST;platform_update();assert(ck_mode==CK_COOP_LOST&&!coop_active);
 fresh();coop_active=1;lives=5;ck_coop_reset(&solo_kitten,1);test_link_result=CK_LINK_STEP;
 assert(link_hearts[0]==3&&link_hearts[1]==3&&link_charges[0]==1&&link_charges[1]==1);
 for(i=0;i<3;i++){solo_kitten.hurt=0;assert(ck_link_hit(&solo_kitten,&lives,0,1));}
 assert(!link_hearts[0]&&link_hearts[1]==3&&lives==5&&link_defeat[0]==1);
 platform_update();
 assert(ck_mode==CK_VERSUS_OVER&&window_map[3][2]==15&&window_map[11][2]==8);
 fresh();coop_active=1;ck_coop_reset(&solo_kitten,1);
 test_players[0]=CK_LINK_BUBBLE;test_players[1]=0;platform_update();
 assert(solo_kitten.bubble&&!link_charges[0]&&link_charges[1]);
 solo_kitten.bubble=0;solo_kitten.ph=16*16;
 assert(ck_link_refill(&solo_kitten,24,8)&&link_charges[0]);
 assert(!ck_link_refill(&solo_kitten,24,8));
 solo_kitten.ph=0;coop_kitten.ph=150*16;cam=100;floor_cam=100;
 assert(ck_coop_camera(&solo_kitten,&cam,&floor_cam,heights)&&solo_kitten.bubble&&!link_charges[0]);
 solo_kitten.bubble=0;solo_kitten.ph=0;
 assert(!ck_coop_camera(&solo_kitten,&cam,&floor_cam,heights)&&link_defeat[0]==CK_LINK_FALL&&link_defeat[1]==CK_LINK_ALIVE);
 ck_coop_reset(&solo_kitten,1);cam=floor_cam=100;
 link_charges[0]=link_charges[1]=0;
 assert(!ck_coop_camera(&solo_kitten,&cam,&floor_cam,heights)&&link_defeat[0]==CK_LINK_FALL&&link_defeat[1]==CK_LINK_FALL);
 puts("PASS: score pixel equivalence, bounded landing/scroll work, hit immunity/escape, one-hit hat, instant curse, doubled timers, stable palette, shape backgrounds, sidebar bounds/icons, falling hit");
}
'''
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);render_tests=tests
 if '--render-hud' in sys.argv:
  target=json.dumps(str(p/'hud.bin'))
  extra='fresh();FILE *out=fopen('+target+',"wb");for(i=1;i<=5;i++){slot=i;hud_dirty=1;hud();fwrite(window_vram,1,1728,out);}fwrite(BkgPalette,1,64,out);fclose(out);'
  timers_target=json.dumps(str(p/'timers.bin'))
  extra+='fresh();FILE *timers=fopen('+timers_target+',"wb");for(i=0;i<5;i++){fresh();if(i==0){shield=480;shield_total=480;}if(i==1){solo_kitten.effect=4;solo_kitten.effect_time=240;}if(i==2){solo_kitten.curse_time=120;}if(i==3){shield=120;shield_total=480;curse_time=360;effect=5;effect_time=240;}if(i==4){score=100;height_progress();}hud_dirty=1;hud();fwrite(window_vram,1,1728,timers);}fwrite(BkgPalette,1,64,timers);fclose(timers);'
  render_tests=tests.replace(' puts("PASS:',extra+'\n puts("PASS:')
 (p/'game.c').write_text(header+s+link_stubs+render_tests)
 subprocess.run(['clang','-std=c99','-Wno-int-to-pointer-cast',str(p/'game.c'),'-o',str(p/'game')],check=True)
 subprocess.run([str(p/'game')],check=True)

 if '--render-hud' in sys.argv:
  from PIL import Image
  for source_name,output_name in [('hud.bin','inventory-panels.png'),('timers.bin','active-effects.png')]:
   blob=(p/source_name).read_bytes();pal_bytes=blob[5*1728:];pal=[]
   for j in range(4):
    c=int.from_bytes(pal_bytes[56+j*2:58+j*2],'little');pal.append(tuple(((c>>shift)&31)*255//31 for shift in (0,5,10)))
   art=(root/'plugins/kitten/engine/include/kitten_art.h').read_text()
   image=Image.new('RGB',(48*5,144))
   for state in range(5):
    for ty in range(18):
     for tx in range(6):
      tid=ty*6+tx
      tile_data=blob[state*1728:(state+1)*1728]
      for yy in range(8):
       lo,hi=tile_data[tid*16+yy*2:tid*16+yy*2+2]
       for xx in range(8):image.putpixel((state*48+tx*8+xx,ty*8+yy),pal[((lo>>(7-xx))&1)|(((hi>>(7-xx))&1)<<1)])
   image.save(root/'art/bonus_icons'/output_name)
