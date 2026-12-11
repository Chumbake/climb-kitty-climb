"""Exercise the shipped C movement function against supporting tiles and walls."""
from pathlib import Path
import subprocess, tempfile
engine = Path(__file__).resolve().parents[1] / 'plugins/kitten/engine'
source = (engine / 'src/states/platform.c').read_text()
motion_header = (engine / 'include/kitten_motion.h').read_text()
motion = motion_header[motion_header.index('typedef struct'):motion_header.index('static inline')]
motion += 'static KittenMotion solo_kitten;\n'
physics = (engine / 'src/core/kitten_motion.c').read_text()
physics = physics[physics.index('void ck_move_kitten('):]
movement = physics + source[source.index('static void record_height'):source.index('static void celebrate_height(void)')]
harness = "\n".join(l for l in motion_header.splitlines() if l.startswith("#define CK_FIELD")) + r'''
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <assert.h>
typedef int16_t INT16; typedef uint16_t UINT16; typedef uint8_t UBYTE;
static UBYTE ck_bubble,death_item;
static UINT16 heights[20];
static UBYTE ck_rescue_tick(INT16*x,INT16*h,UINT16*p,UBYTE press){return 0;}
static UBYTE hud_dirty, sound_timer;
static INT16 row_tags[64];
#define BANKED
static UINT16 cam,peak,score,base_meters,floor_cam;
static UBYTE grid[32][20]; static int left,right,jump,pressed;
#define INPUT_LEFT left
#define INPUT_RIGHT right
#define INPUT_A jump
#define INPUT_A_PRESSED pressed

static void ck_sfx(UBYTE kind, UBYTE *timer) {(void)kind;(void)timer;}
static void die(void) {assert(!"unexpected death");}
static UBYTE ck_tile_at(const INT16 *tags,INT16 row,UBYTE col) {return row<0?1:(row<32&&col<20?grid[row][col]:0);}
'''
tests = r'''
static void reset(int height) {
 memset(grid,0,sizeof(grid));solo_kitten.px=48*16;solo_kitten.ph=height*16;solo_kitten.vy=solo_kitten.vx=0;solo_kitten.grounded=1;
 solo_kitten.coy=solo_kitten.jump_buffer=solo_kitten.land_time=solo_kitten.effect=solo_kitten.effect_time=solo_kitten.boost_time=0;
 solo_kitten.hurt=0;cam=peak=score=base_meters=floor_cam=0;left=right=jump=pressed=0;
}
int main(void) {
 int i;INT16 before;
 reset(0);right=1;for(i=0;i<10;i++)movement();assert(solo_kitten.px>48*16&&solo_kitten.ph==0);
 reset(16);memset(grid[0],1,20);memset(grid[1],1,20);
 right=1;for(i=0;i<10;i++)movement();assert(solo_kitten.px>48*16&&solo_kitten.ph==16*16&&solo_kitten.grounded);
 before=solo_kitten.px;right=0;left=1;for(i=0;i<20;i++)movement();assert(solo_kitten.px<before&&solo_kitten.ph==16*16&&solo_kitten.grounded);
 reset(16);memset(grid[0],1,20);memset(grid[1],1,20);
 solo_kitten.px=(80-13)*16;for(i=2;i<8;i++)grid[i][10]=1;
 before=solo_kitten.px;right=1;for(i=0;i<10;i++)movement();assert(solo_kitten.px>=before&&solo_kitten.px<68*16&&solo_kitten.ph==16*16);
 reset(0);right=1;jump=pressed=1;movement();pressed=0;
 for(i=0;i<3;i++)movement();before=solo_kitten.vy;jump=0;movement();
 assert(solo_kitten.vy>40&&before-solo_kitten.vy<=10&&solo_kitten.px>48*16);
 reset(16);memset(grid[0],1,20);memset(grid[1],1,20);
 memset(grid[2],1,20);memset(grid[3],1,20);solo_kitten.hurt=120;right=1;solo_kitten.vy=64;solo_kitten.boost_time=14;
 for(i=0;i<10;i++)movement();assert(solo_kitten.px>48*16&&solo_kitten.ph>16*16);
 {
  KittenMotion first = {0}, second = {0};
  first.px = second.px = 48*16;
  first.grounded = second.grounded = 1;
  memset(grid,0,sizeof(grid));
  ck_move_kitten(&first,row_tags,1,0,1,1,&sound_timer);
  ck_move_kitten(&second,row_tags,0,1,0,0,&sound_timer);
  assert(first.px<48*16&&first.ph>0&&second.px>48*16&&second.ph==0);
 }
 puts("PASS: roof walking, platform walking both directions, solid wall blocking, and independent kitten inputs");
}
'''
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'movement.c').write_text(harness+motion+movement+tests)
 subprocess.run(['clang','-std=c99','-Werror',str(p/'movement.c'),'-o',str(p/'movement')],check=True)
 subprocess.run([str(p/'movement')],check=True)
