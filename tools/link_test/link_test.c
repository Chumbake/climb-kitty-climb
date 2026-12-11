#include <gb/gb.h>
#include <gb/cgb.h>
#include <gbdk/console.h>
#include <stdint.h>
#include <stdio.h>

#define TIMEOUT_FRAMES 30u
#define HOST_TAG 0xA0u
#define JOIN_TAG 0x40u
#define HIGH_HALF 0x10u
#define STRESS_SPRITES 8u

enum { MENU, HOST, JOIN };
#define STATUS_SPRITE STRESS_SPRITES
#define PEER_SPRITE (STRESS_SPRITES + 1u)

static const palette_color_t diagnostic_palette[] = {
    RGB(31, 31, 31), RGB(0, 0, 0), RGB(0, 0, 0), RGB(0, 0, 0)
};

static volatile uint8_t role;
static volatile uint8_t local_buttons;
static volatile uint8_t tx_high;
static uint8_t tx_sample;
static uint8_t rx_low;
static uint8_t rx_partial;
static volatile uint8_t remote_buttons;
static volatile uint16_t received;

static const uint8_t marker_tiles[] = {
    0x00, 0x00, 0x18, 0x18, 0x3C, 0x24, 0x7E, 0x42,
    0x7E, 0x42, 0x3C, 0x24, 0x18, 0x18, 0x00, 0x00,
    // Link confirmed (check mark).
    0, 0, 0x02, 0, 0x06, 0, 0x4C, 0, 0x78, 0, 0x30, 0, 0, 0, 0, 0,
    // Waiting or link lost (X).
    0, 0, 0x42, 0, 0x24, 0, 0x18, 0, 0x18, 0, 0x24, 0, 0x42, 0, 0, 0,
    // Peer input cursor (solid square).
    0, 0, 0x7E, 0, 0x7E, 0, 0x7E, 0, 0x7E, 0, 0x7E, 0, 0x7E, 0, 0, 0
};

static void arm_transfer(void) {
    uint8_t tag = role == HOST ? HOST_TAG : JOIN_TAG;

    // Both halves describe the same controller sample.
    if (!tx_high) {
        tx_sample = local_buttons;
        SB_REG = tag | (tx_sample & 0x0Fu);
    } else {
        SB_REG = tag | HIGH_HALF | (tx_sample >> 4);
    }
    tx_high ^= 1u;
    SC_REG = SIOF_XFER_START |
        (role == HOST ? SIOF_CLOCK_INT : SIOF_CLOCK_EXT);
}

static void serial_complete(void) {
    uint8_t byte = SB_REG;
    uint8_t tag = byte & 0xF0u;
    uint8_t expected = role == HOST ? JOIN_TAG : HOST_TAG;

    if (role == MENU) return;

    if (tag == expected) {
        rx_low = byte & 0x0Fu;
        rx_partial = 1u;
    } else {
        if (tag == (expected | HIGH_HALF) && rx_partial) {
            remote_buttons = rx_low | ((byte & 0x0Fu) << 4);
            ++received;
        }
        rx_partial = 0u;
    }

    // The externally clocked side must be ready before the next host byte.
    if (role == JOIN) arm_transfer();
}

static void change_role(uint8_t next) {
    __critical {
        SC_REG = 0;
        IF_REG &= (uint8_t)~SIO_IFLAG;
        role = next;
        tx_high = 0;
        rx_partial = 0;
        received = 0;
        remote_buttons = 0;
        if (role == JOIN) arm_transfer();
    }
}

static void clear_text_screen(void) {
    VBK_REG = 0;
    cls();
    // Set the CGB tile attributes explicitly, including the font tile bank.
    VBK_REG = 1;
    fill_bkg_rect(0, 0, 20, 18, 0);
    VBK_REG = 0;
    set_bkg_palette(0, 1, diagnostic_palette);
}

static void show_menu(void) {
    clear_text_screen();
    HIDE_SPRITES;
    gotoxy(0, 0);
    printf("CLIMB KITTY CLIMB\nLINK TEST v2\n\n"
           "A  HOST\nB  JOIN\n\n"
           "CHOOSE ONE OF EACH");
}

static void show_session(void) {
    clear_text_screen();
    gotoxy(0, 0);
    printf("CKC LINK TEST v2\nROLE  %s\n\n\n"
           "     RLUDABST\n\n\n\n\n\n\n\n\n\n\n"
           "S=SEL T=START\nSEL+START: MENU", role == HOST ? "HOST" : "JOIN");
    SHOW_SPRITES;
}

static void show_buttons(uint8_t row, uint8_t buttons) {
    uint8_t bit;
    gotoxy(5, row);
    for (bit = 1u; bit; bit <<= 1) {
        putchar(buttons & bit ? 'X' : '.');
    }
}

static void show_link_sprites(uint8_t linked, uint8_t remote) {
    uint8_t x = 84u, y = 82u;

    set_sprite_tile(STATUS_SPRITE, linked ? 1u : 2u);
    move_sprite(STATUS_SPRITE, 150u, 36u);

    if (!linked) {
        hide_sprite(PEER_SPRITE);
        return;
    }

    if (remote & J_LEFT) x -= 32u;
    if (remote & J_RIGHT) x += 32u;
    if (remote & (J_UP | J_A)) y -= 8u;
    if (remote & (J_DOWN | J_B)) y += 8u;
    move_sprite(PEER_SPRITE, x, y);
}

static void animate(uint8_t frame) {
    uint8_t i;
    // OAM updates and live text give the serial exchange concurrent video work.
    for (i = 0; i != STRESS_SPRITES; ++i) {
        uint8_t path = (frame + i * 14u) & 127u;
        uint8_t x = path < 64u ? path : 127u - path;
        move_sprite(i, 18u + (x << 1), 90u + (i & 3u) * 7u);
    }
}

void main(void) {
    uint8_t i, buttons, pressed, previous = 0;
    uint8_t remote, age = TIMEOUT_FRAMES, seen = 0, frame = 0;
    uint16_t count, last_count = 0;

    SPRITES_8x8;
    set_sprite_palette(0, 1, diagnostic_palette);
    set_sprite_data(0, 4, marker_tiles);
    set_sprite_tile(PEER_SPRITE, 3u);
    for (i = 0; i != STRESS_SPRITES; ++i) set_sprite_tile(i, 0);
    __critical {
        add_SIO(serial_complete);
        IE_REG |= SIO_IFLAG;
    }
    show_menu();

    while (1) {
        vsync();
        buttons = joypad();
        pressed = buttons & (uint8_t)~previous;
        previous = buttons;
        local_buttons = buttons;

        if (role == MENU) {
            if (!(pressed & (J_A | J_B))) continue;
            change_role(pressed & J_A ? HOST : JOIN);
            show_session();
            last_count = 0;
            age = TIMEOUT_FRAMES;
            seen = 0;
        } else if ((buttons & (J_SELECT | J_START)) == (J_SELECT | J_START)) {
            change_role(MENU);
            show_menu();
            continue;
        }

        __critical {
            count = received;
            remote = remote_buttons;
            // One byte per video frame at the normal serial clock.
            if (role == HOST) arm_transfer();
        }

        if (count != last_count) {
            age = 0;
            seen = 1;
            last_count = count;
        } else if (age < TIMEOUT_FRAMES) {
            if (++age == TIMEOUT_FRAMES) {
                __critical {
                    if (received == count) rx_partial = 0;
                }
            }
        }

        animate(++frame);
        show_link_sprites(age < TIMEOUT_FRAMES, remote);
        if (frame & 3u) continue;
        gotoxy(0, 2);
        printf("LINK  %s", age < TIMEOUT_FRAMES ? "OK     " :
               (seen ? "LOST   " : "WAITING"));
        gotoxy(0, 5);
        printf("YOU");
        show_buttons(5, buttons);
        gotoxy(0, 6);
        printf("PEER");
        show_buttons(6, age < TIMEOUT_FRAMES ? remote : 0u);
        gotoxy(0, 7);
        printf("RX SAMPLES %05u", count);
    }
}
