#pragma bank 255
#include "kitten_link.h"
#include <gb/gb.h>

#define HOST_TAG 0xC0u
#define JOIN_TAG 0x80u
#define HOST_READY 0x70u
#define VERSUS_READY 0x71u
#define JOIN_READY 0x3Du
#define STEPS_MASK 0x20u
#define CONTROLS_MASK 0x1Fu
#define LINK_TIMEOUT 60u

UBYTE ck_link_versus;
static UBYTE link_role, saved_irq, step_tag, outbound, pending, missed, started;

static void arm_byte(void) {
    SB_REG = outbound;
    SC_REG = SIOF_XFER_START | (link_role == CK_LINK_HOST ? SIOF_CLOCK_INT : 0u);
    pending = 1u;
}

void ck_link_start(UBYTE role, UBYTE versus) BANKED {
    // GB Studio owns the serial ISR. Poll completion while the cable is in use.
    __critical {
        saved_irq = IE_REG & SIO_IFLAG;
        IE_REG &= (UBYTE)~SIO_IFLAG;
        IF_REG &= (UBYTE)~SIO_IFLAG;
        SC_REG = 0;
    }
    link_role = role;
    ck_link_versus = versus;
    step_tag = pending = missed = started = 0;
    if (role == CK_LINK_JOIN) {
        outbound = JOIN_READY;
        arm_byte();
    }
}

void ck_link_stop(void) BANKED {
    if (!link_role) return;
    __critical {
        SC_REG = 0;
        IF_REG &= (UBYTE)~SIO_IFLAG;
        IE_REG |= saved_irq;
    }
    pending = link_role = 0;
}

UBYTE ck_link_tick(UBYTE controls, UBYTE *players) BANKED {
    UBYTE outgoing_tag = link_role == CK_LINK_HOST ? HOST_TAG : JOIN_TAG;
    UBYTE incoming_tag = link_role == CK_LINK_HOST ? JOIN_TAG : HOST_TAG;
    UBYTE outgoing_ready = link_role == CK_LINK_HOST ? (ck_link_versus ? VERSUS_READY : HOST_READY) : JOIN_READY;
    UBYTE incoming_ready = link_role == CK_LINK_HOST ? JOIN_READY : HOST_READY;
    UBYTE incoming, result = CK_LINK_WAIT;
    if (pending && !(SC_REG & SIOF_XFER_START)) {
        incoming = SB_REG;
        pending = 0;
        if (!started) {
            if (incoming == incoming_ready || (link_role == CK_LINK_JOIN && incoming == VERSUS_READY)) {
                if (link_role == CK_LINK_JOIN) ck_link_versus = incoming == VERSUS_READY;
                started = 1;
                missed = 0;
            }
        } else if ((incoming & (0xC0u | STEPS_MASK)) == (incoming_tag | step_tag)) {
            players[0] = (link_role == CK_LINK_HOST ? outbound : incoming) & CONTROLS_MASK;
            players[1] = (link_role == CK_LINK_HOST ? incoming : outbound) & CONTROLS_MASK;
            step_tag = step_tag ^ STEPS_MASK;
            missed = 0;
            result = CK_LINK_STEP;
        }
    }
    if (result == CK_LINK_WAIT && started && ++missed >= LINK_TIMEOUT) {
        ck_link_stop();
        return CK_LINK_LOST;
    }
    if (!pending) {
        outbound = started ? outgoing_tag | step_tag | (controls & CONTROLS_MASK) : outgoing_ready;
        arm_byte();
    }
    return result;
}
