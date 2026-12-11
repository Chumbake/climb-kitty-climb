#ifndef CLIMB_KITTEN_DROP_H
#define CLIMB_KITTEN_DROP_H
#include <gbdk/platform.h>
typedef struct { UBYTE state,x,w,kind,warning; INT16 h; UBYTE speed,art_step; } Drop;
void ck_start_drop(Drop *o,UINT16 *seed,const UINT16 *heights,UBYTE *opening,UBYTE biome) BANKED;
#endif
