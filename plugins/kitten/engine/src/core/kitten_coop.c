#pragma bank 255
#include "kitten_coop.h"
#include "kitten_link.h"
#include <string.h>

KittenMotion coop_kitten;
UBYTE link_versus, link_hearts[2], link_charges[2], link_defeat[2], link_fatal_player;
UBYTE link_hearts_used[2];
static UBYTE previous[2], menu_previous[2];
static UBYTE camera_speed, camera_fraction;

UBYTE ck_coop_pause(const UBYTE *controls, UBYTE *paused) BANKED {
    UBYTE pressed = (controls[0] & ~menu_previous[0]) | (controls[1] & ~menu_previous[1]);
    menu_previous[0] = controls[0];
    menu_previous[1] = controls[1];
    if (*paused || (pressed & CK_LINK_START)) {
        previous[0] = controls[0];
        previous[1] = controls[1];
        if (pressed & CK_LINK_START) {
            *paused ^= 1u;
            return CK_COOP_PAUSE_CHANGED;
        }
        if (pressed & CK_LINK_BUBBLE) return CK_COOP_EXIT;
        return CK_COOP_PAUSED;
    }
    return CK_COOP_PLAY;
}

void ck_coop_reset(KittenMotion *host, UBYTE versus) BANKED {
    link_versus = versus;
    link_hearts[0] = link_hearts[1] = 3;
    link_charges[0] = link_charges[1] = 1;
    link_defeat[0] = link_defeat[1] = CK_LINK_ALIVE;
    link_fatal_player = 0;
    link_hearts_used[0] = link_hearts_used[1] = 0;
    memset(host, 0, sizeof(*host));
    host->px = 24 * 16;
    host->grounded = 1;
    coop_kitten = *host;
    coop_kitten.px = 72 * 16;
    previous[0] = previous[1] = 0;
    menu_previous[0] = menu_previous[1] = 0;
    camera_speed = camera_fraction = 0;
}

static void start_bubble(KittenMotion *kitten) {
    kitten->bubble = 1;
    kitten->vx = kitten->vy = 0;
    kitten->boost_time = 0;
    kitten->grounded = kitten->coy = kitten->jump_buffer = 0;
}

static void move_player(KittenMotion *kitten, const INT16 *terrain, UBYTE input,
                        UBYTE index, UBYTE *sound_timer) {
    UBYTE pressed = input & ~previous[index];
    previous[index] = input;
    if (kitten->hurt) --kitten->hurt;
    if ((pressed & CK_LINK_BUBBLE) && !kitten->bubble &&
        (!link_versus || link_charges[index])) {
        if (link_versus) link_charges[index] = 0;
        start_bubble(kitten);
    }
    if (kitten->bubble) return;
    ck_move_kitten(kitten, terrain, input & CK_LINK_LEFT, input & CK_LINK_RIGHT,
                   input & CK_LINK_JUMP, pressed & CK_LINK_JUMP, sound_timer);
}

void ck_coop_move(KittenMotion *host, const INT16 *terrain, const UBYTE *controls,
                  UBYTE *sound_timer) BANKED {
    move_player(host, terrain, controls[0], 0, sound_timer);
    move_player(&coop_kitten, terrain, controls[1], 1, sound_timer);
}

UBYTE ck_coop_hit(KittenMotion *kitten, UBYTE *hearts) BANKED {
    if (kitten->bubble || kitten->hurt || !*hearts) return 0;
    --*hearts;
    kitten->hurt = 120;
    kitten->vy = 64;
    kitten->boost_time = 14;
    kitten->grounded = 0;
    return 1;
}

UBYTE ck_link_hit(KittenMotion *kitten, UBYTE *team, UBYTE player, UBYTE item) BANKED {
    UBYTE *hearts = link_versus ? &link_hearts[player] : team;
    if (!ck_coop_hit(kitten, hearts)) return 0;
    if (!link_versus) ++link_hearts_used[player];
    if (!*hearts) {
        link_defeat[player] = item;
        link_fatal_player = player;
    }
    return 1;
}

static UBYTE collect_refill(const KittenMotion *kitten, UBYTE player, UBYTE x, UINT16 h) {
    INT16 px = kitten->px >> 4, ph = kitten->ph >> 4;
    if (link_charges[player] || kitten->bubble || px + 14 <= x || px >= x + 14 ||
        ph <= (INT16)h - 12 || ph - 16 >= (INT16)h + 12) return 0;
    link_charges[player] = 1;
    return 1;
}

UBYTE ck_link_refill(const KittenMotion *host, UBYTE x, UINT16 h) BANKED {
    if (collect_refill(host, 0, x, h)) return 1;
    return collect_refill(&coop_kitten, 1, x, h) ? 2 : 0;
}

static UBYTE visible_support(UINT16 support, UINT16 camera) {
    return (INT16)support >= (INT16)camera - 4 && support <= camera + 96u;
}

static void rescue_tick(KittenMotion *kitten, const KittenMotion *partner,
                        UINT16 camera, const UINT16 *heights) {
    INT16 x = partner->px;
    INT16 h;
    UBYTE left = ((x >> 4) + 3) >> 3;
    UBYTE right = ((x >> 4) + 12) >> 3;
    UINT16 support = heights[left] > heights[right] ? heights[left] : heights[right];
    UBYTE can_land = visible_support(support, camera);

    // Check other visible platforms only if the space over the partner is blocked.
    if (!can_land) {
        UBYTE col;
        UINT16 best_distance = 0xFFFFu;
        for (col = 0; col + 1 < CK_FIELD_TILES; ++col) {
            INT16 candidate = (UINT16)col * 128u;
            UINT16 distance = candidate < partner->px ? partner->px - candidate : candidate - partner->px;
            UINT16 top = heights[col] > heights[col + 1] ? heights[col] : heights[col + 1];
            if (distance < best_distance && visible_support(top, camera)) {
                can_land = 1;
                best_distance = distance;
                support = top;
                x = candidate;
            }
        }
    }
    h = (can_land ? support + 16u : camera + 48u) * 16u;
    if (kitten->px < x) {
        kitten->px += 32;
        if (kitten->px > x) kitten->px = x;
    } else if (kitten->px > x) {
        kitten->px -= 32;
        if (kitten->px < x) kitten->px = x;
    }
    if (kitten->ph < h) {
        kitten->ph += 48;
        if (kitten->ph > h) kitten->ph = h;
    } else if (kitten->ph > h) {
        kitten->ph -= 32;
        if (kitten->ph < h) kitten->ph = h;
    }
    kitten->drop_old_ph = kitten->ph;
    if (can_land && kitten->px == x && kitten->ph == h) {
        kitten->bubble = 0;
        kitten->hurt = 90;
    }
}

static void advance_camera(UINT16 *cam, UINT16 target) {
    UINT16 remaining;
    UBYTE desired_speed, step;
    if (target <= *cam) {
        camera_speed = camera_fraction = 0;
        return;
    }
    remaining = target - *cam;
    // Speeds are quarter pixels per update. Ramp in, then ease to a stop.
    desired_speed = remaining > 12 ? 8 : remaining > 4 ? 4 : 2;
    if (camera_speed < desired_speed) ++camera_speed;
    else if (camera_speed > desired_speed) --camera_speed;
    camera_fraction += camera_speed;
    step = camera_fraction >> 2;
    camera_fraction &= 3u;
    *cam += remaining < step ? remaining : step;
}

static void commit_landing(const KittenMotion *kitten, UINT16 *floor_cam) {
    INT16 target = (kitten->ph >> 4) - 64;
    if (!kitten->bubble && kitten->grounded && target > (INT16)*floor_cam) {
        *floor_cam = target;
    }
}

static void check_fall(KittenMotion *kitten, UINT16 cam, UBYTE player) {
    if (kitten->bubble || (kitten->ph >> 4) >= (INT16)cam - 24) return;
    if (link_versus) {
        if (!link_charges[player]) {
            link_defeat[player] = CK_LINK_FALL;
            return;
        }
        link_charges[player] = 0;

    }
    start_bubble(kitten);
}

static UBYTE round_alive(const KittenMotion *host) {
    if (link_versus) return link_defeat[0] == CK_LINK_ALIVE && link_defeat[1] == CK_LINK_ALIVE;
    return !(host->bubble && coop_kitten.bubble);
}

UBYTE ck_coop_camera(KittenMotion *host, UINT16 *cam, UINT16 *floor_cam,
                     const UINT16 *heights) BANKED {
    INT16 target;
    KittenMotion *leader;
    check_fall(host, *cam, 0);
    check_fall(&coop_kitten, *cam, 1);
    if (!round_alive(host)) return 0;

    leader = host;
    if (host->bubble || (!coop_kitten.bubble && coop_kitten.ph > host->ph)) leader = &coop_kitten;
    commit_landing(host, floor_cam);
    commit_landing(&coop_kitten, floor_cam);
    // An ordinary jump stays inside the view. Catch up near the top edge.
    target = (leader->ph >> 4) - 100;
    advance_camera(cam, target > (INT16)*floor_cam ? (UINT16)target : *floor_cam);

    // Resolve both fall checks before advancing an existing rescue.
    check_fall(host, *cam, 0);
    check_fall(&coop_kitten, *cam, 1);
    if (!round_alive(host)) return 0;
    if (host->bubble) rescue_tick(host, &coop_kitten, *cam, heights);
    if (coop_kitten.bubble) rescue_tick(&coop_kitten, host, *cam, heights);
    return 1;
}

void ck_coop_rebase(void) BANKED {
    coop_kitten.ph -= 16384;
}
