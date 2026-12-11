#pragma bank 255
#include "kitten.h"
#include "kitten_screen.h"
#include "kitten_coop.h"
#include <string.h>

static void text(UBYTE x, UBYTE y, const char *message) {
    // Matches the font tiles loaded by ck_load_art().
    static const char glyphs[] = " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!-+/";
    UBYTE tiles[20], n = 0, i;
    while (*message && x + n < 20) {
        for (i = 0; glyphs[i] && glyphs[i] != *message; ++i) {}
        tiles[n++] = glyphs[i] ? i : 0;
        ++message;
    }
    set_win_tiles(x, y, n, 1, tiles);
}

static void number(UBYTE x, UBYTE y, UINT16 value) {
    UBYTE digits[5], i = 5;
    do {
        digits[--i] = 27 + value % 10;
        value /= 10;
    } while (i);
    set_win_tiles(x, y, 5, 1, digits);
}

void ck_window_clear(void) BANKED {
    UBYTE row, tiles[20], attributes[20];
    memset(tiles, 0, sizeof(tiles));
    memset(attributes, 7, sizeof(attributes));
    for (row = 0; row < 18; ++row) {
        VBK_REG = 1;
        set_win_tiles(0, row, 20, 1, attributes);
        VBK_REG = 0;
        set_win_tiles(0, row, 20, 1, tiles);
    }
}

void ck_solo_results(UBYTE item, UBYTE word, UINT16 score, UINT16 best, UBYTE new_best) BANKED {
    ck_window_clear();
    ck_death_menu(item, word);
    text(2, 11, "HEIGHT");
    number(10, 11, score);
    text(2, 13, new_best ? "NEW BEST" : "BEST");
    number(10, 13, best);
    text(2, 16, "PRESS A TO RETRY");
}

void ck_coop_menu(UBYTE mode, UBYTE versus, UINT16 height, UBYTE waiting) BANKED {
    ck_window_clear();
    if (mode <= CK_COOP_LOST) text(2, 3, versus ? "LINK VERSUS" : "LINK CO-OP");
    if (mode == CK_COOP_LOBBY) {
        text(2, 7, "A HOST / B JOIN");
        text(2, 10, "LEFT/RIGHT MODE");
        text(2, 13, "START FOR SOLO");
    } else if (mode == CK_COOP_WAIT) {
        text(2, 7, "WAITING FOR PEER");
        text(2, 11, "SELECT TO CANCEL");
    } else if (mode == CK_COOP_LOST) {
        text(2, 7, "LINK LOST");
        text(2, 12, "SELECT FOR LOBBY");
    } else {
        if (mode == CK_VERSUS_OVER) {
            if (link_defeat[0] != CK_LINK_ALIVE && link_defeat[1] != CK_LINK_ALIVE) {
                text(2, 3, "DRAW");
                text(2, 5, "GRAY LOST TO");
                ck_death_name(6, link_defeat[0]);
                text(2, 8, "ORANGE LOST TO");
                ck_death_name(9, link_defeat[1]);
            } else {
                UBYTE loser = link_defeat[0] == CK_LINK_ALIVE ? 1 : 0;
                text(2, 3, loser ? "GRAY WINS" : "ORANGE WINS");
                text(2, 6, loser ? "ORANGE ELIMINATED" : "GRAY ELIMINATED");
                ck_death_name(8, link_defeat[loser]);
            }
        } else if (mode == CK_COOP_NO_HEARTS) {
            ck_death_menu(link_defeat[link_fatal_player], height % 6);
            text(2, 10, link_fatal_player ? "LAST HIT ORANGE" : "LAST HIT GRAY");
        } else {
            text(2, 3, "GAME OVER");
            text(2, 7, "BOTH IN BUBBLES");
        }
        text(2, 11, "HEIGHT");
        number(10, 11, height);
        text(16, 11, "M");
        if (!versus) {
            UBYTE gray = 27 + link_hearts_used[0];
            UBYTE orange = 27 + link_hearts_used[1];
            text(2, 12, "HEARTS USED");
            text(2, 13, "GRAY");
            set_win_tiles(13, 13, 1, 1, &gray);
            text(2, 14, "ORANGE");
            set_win_tiles(13, 14, 1, 1, &orange);
        }
        if (waiting) {
            text(2, 15, "READY");
            text(1, 16, "WAITING FOR PLAYER");
            text(2, 17, "SELECT TO CANCEL");
        } else {
            text(2, 16, "PRESS A TO REPLAY");
            text(2, 17, "SELECT FOR LOBBY");
        }
    }
}
