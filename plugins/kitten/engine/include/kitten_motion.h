#ifndef CLIMB_KITTEN_MOTION_H
#define CLIMB_KITTEN_MOTION_H
#include <gbdk/platform.h>

#define CK_FIELD_TILES 14
#define CK_FIELD_WIDTH 112
#define terrain_row(r) ((UBYTE *)(0xA000u + (UINT16)(r)*20u))

typedef struct {
 INT16 px, ph, vy, vx, drop_old_ph;
 UINT16 hurt, curse_time, effect_time;
 UBYTE grounded, coy, jump_buffer, land_time, facing, boost_time, curse_kind, effect, bubble;
} KittenMotion;

static inline UBYTE ck_tile_at(const INT16 *row_tags, INT16 row, UBYTE col){if(col>=CK_FIELD_TILES)return 0;if(row<0)return 1;if(row_tags[row&63]!=row)return 0;return terrain_row(row&63)[col];}

void ck_move_kitten(KittenMotion *kitten, const INT16 *row_tags, UBYTE left_held,
                    UBYTE right_held, UBYTE jump_held, UBYTE jump_pressed, UBYTE *sound_timer) BANKED;
#endif
