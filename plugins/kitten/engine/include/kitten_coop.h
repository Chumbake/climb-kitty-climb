#ifndef CLIMB_KITTEN_COOP_H
#define CLIMB_KITTEN_COOP_H

#include "kitten_motion.h"

extern KittenMotion coop_kitten;
#define CK_LINK_ALIVE 254u
#define CK_LINK_FALL 255u
extern UBYTE link_versus, link_hearts[2], link_charges[2], link_defeat[2], link_fatal_player;
extern UBYTE link_hearts_used[2];
enum { CK_COOP_PLAY, CK_COOP_PAUSE_CHANGED, CK_COOP_PAUSED, CK_COOP_EXIT };
UBYTE ck_coop_pause(const UBYTE *controls, UBYTE *paused) BANKED;
void ck_coop_reset(KittenMotion *host, UBYTE versus) BANKED;
void ck_coop_move(KittenMotion *host, const INT16 *terrain, const UBYTE *controls,
                  UBYTE *sound_timer) BANKED;
UBYTE ck_coop_camera(KittenMotion *host, UINT16 *cam, UINT16 *floor_cam,
                     const UINT16 *heights) BANKED;
UBYTE ck_link_hit(KittenMotion *kitten, UBYTE *team, UBYTE player, UBYTE item) BANKED;
UBYTE ck_link_refill(const KittenMotion *host, UBYTE x, UINT16 h) BANKED;
UBYTE ck_coop_hit(KittenMotion *kitten, UBYTE *hearts) BANKED;
void ck_coop_rebase(void) BANKED;

#endif
