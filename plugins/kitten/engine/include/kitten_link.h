#ifndef CLIMB_KITTEN_LINK_H
#define CLIMB_KITTEN_LINK_H

#include <gbdk/platform.h>

#define CK_LINK_LEFT 1u
#define CK_LINK_RIGHT 2u
#define CK_LINK_JUMP 4u
#define CK_LINK_BUBBLE 8u
#define CK_LINK_START 16u

enum { CK_LINK_HOST = 1, CK_LINK_JOIN };
enum { CK_LINK_WAIT, CK_LINK_STEP, CK_LINK_LOST };

extern UBYTE ck_link_versus;
void ck_link_start(UBYTE role, UBYTE versus) BANKED;
void ck_link_stop(void) BANKED;
UBYTE ck_link_tick(UBYTE controls, UBYTE *players) BANKED;

#endif
