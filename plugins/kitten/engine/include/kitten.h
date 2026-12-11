#ifndef CLIMB_KITTEN_H
#define CLIMB_KITTEN_H
#include <gbdk/platform.h>
extern UBYTE ck_active;
void ck_palettes(UBYTE biome,UWORD sky) BANKED;
UBYTE ck_milestone_art(UINT16 height,char *label) BANKED;
void ck_hud_center(const char *label,UBYTE y,UBYTE mode,UBYTE color) BANKED;
void ck_hud_band(UBYTE first, UBYTE count) BANKED;
void ck_hud_box(void) BANKED;
void ck_hud_hearts(UBYTE lives) BANKED;
void ck_bonus_icon(UBYTE held) BANKED;
void ck_active_icon(UBYTE item, UBYTE left, UBYTE y) BANKED;
void ck_flush_hud(UBYTE *pixels,UBYTE *dirty) BANKED;
void ck_score_init(void) BANKED;
void ck_score_map(UINT16 value) BANKED;
extern UBYTE ck_bubbles,ck_bubble;
UBYTE ck_rescue_tick(INT16 *x,INT16 *h,UINT16 *pile,UBYTE pressed) BANKED;
void ck_bubble_hud(UBYTE *pixels,UBYTE count,UBYTE highlight) BANKED;
void ck_object_load_part(UBYTE kind,UBYTE slot,UBYTE part) BANKED;
void ck_object_load(UBYTE kind,UBYTE slot) BANKED;
void ck_finish_sfx(UBYTE *timer) BANKED;
void ck_sfx(UBYTE kind,UBYTE *timer) BANKED;
extern UBYTE ck_scenery_stage;
UBYTE ck_scenery_tick(UBYTE stage,UINT16 worldcam) BANKED;
void ck_death_name(UBYTE row, UBYTE item) BANKED;
void ck_death_menu(UBYTE item,UBYTE word) BANKED;
void ck_load_scenery(UBYTE stage) BANKED;
void ck_refill_art(void) BANKED;
void ck_link_bubble_icon(UBYTE y,UBYTE available,UBYTE highlight) BANKED;
void ck_pause_art(void) BANKED;
void ck_load_title(void) BANKED;
void ck_scroll(void) BANKED;
void ck_render(void) BANKED;
#endif
