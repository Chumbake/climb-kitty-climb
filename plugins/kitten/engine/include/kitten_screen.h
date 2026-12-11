#ifndef CLIMB_KITTEN_SCREEN_H
#define CLIMB_KITTEN_SCREEN_H

#include <gbdk/platform.h>

enum { CK_COOP_LOBBY = 4, CK_COOP_WAIT, CK_COOP_LOST, CK_COOP_OVER, CK_COOP_NO_HEARTS, CK_VERSUS_OVER };

void ck_window_clear(void) BANKED;
void ck_solo_results(UBYTE item, UBYTE word, UINT16 score, UINT16 best, UBYTE new_best) BANKED;
void ck_coop_menu(UBYTE mode, UBYTE versus, UINT16 height, UBYTE waiting) BANKED;

#endif
