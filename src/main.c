/* The start, the clock, the keys, and what happens from the title to the end. */
#include <stdint.h>
#include <arch/zxn.h>
#include <intrinsic.h>
#include <z80.h>

#include "mem/mem.h"
#include "irq/irq.h"
#include "input/input.h"
#include "file/file.h"
#include "game.h"
#include "rules/packed.h"
#include "view/inks.h"

uint8_t shown;

static volatile uint8_t frames;
static uint8_t frames_seen;
static uint8_t frame_units;     /* the length of a video frame, in 1/250 of 1/50 s */
static int16_t left;            /* of the time that must go by, in the same */
static uint8_t vectors[32 + 31];

#define FRAME_50     250
#define LOADING_SHOW 125        /* frames of 1/50 s */
#define RULES        SP_BANK16(BANK_RULES)
#define VIEW         SP_BANK16(BANK_VIEW)
#define BORDER(c)    ZXN_NEXTREGA(0x4A, c)      /* the colour where no layer is */

#ifdef WILF_TEST
/* test/next: the keys come from a number, as in test/rules/compare.c, and
 * nothing waits. */
volatile uint16_t test_phase;
volatile uint8_t test_go;
uint8_t test_room, test_x, test_y;
uint32_t test_seed;
static uint8_t test_key, test_left;
#endif

static void frame_interrupt(void)
{
    ++frames;
    sound_frame();
}

/* Waits for the next video frame. */
static void frame_next(void)
{
    uint8_t n;

    while (frames == frames_seen)
        intrinsic_halt();
    n = frames - frames_seen;
    frames_seen += n;
    while (n--)
        left -= frame_units;
}

/* The picture goes on for n frames of the original. */
static void pictures(uint8_t n)
{
#ifdef WILF_TEST
    n;
#else
    left += (int16_t)n * FRAME_50;
    while (left > 0) {
        frame_next();
        sp_far16(view_frame, VIEW);
    }
#endif
}

/* --- What the rules ask for ---------------------------------------------- */

static uint8_t row_read(uint8_t row)
{
    return ~z80_inp((uint16_t)row << 8 | 0xFE);
}

static uint8_t stick_read(void)
{
    uint8_t mode = SP_JOY_MODE_1(ZXN_READ_REG(REG_PERIPHERAL_1));

    return mode == SP_JOY_KEMPSTON1 || mode == SP_JOY_MD1 ? sp_joy1_read() : 0;
}

#ifdef WILF_TEST
uint8_t keys_read(void)
{
    static const uint8_t keys[9] = { 0, 1, 2, 4, 5, 6, 4, 5, 6 };

    if (!test_left) {
        test_seed = test_seed * 1103515245UL + 12345;
        test_key = keys[(uint16_t)(test_seed >> 16) % 9];
        test_left = 5 + (uint8_t)((uint16_t)(test_seed >> 20) % 50);
    }
    --test_left;
    return test_key;
}
#else
/* The original's own keys. It looks for left first, then for right. */
uint8_t keys_read(void)
{
    uint8_t k = 0, zxcv, bnm, high, low, qw, stick;

    zxcv = row_read(0xFE);
    bnm = row_read(0x7F);
    low = row_read(0xF7);
    high = row_read(0xEF);
    qw = row_read(0xFB);
    stick = stick_read();
    if (zxcv & 0x02 || bnm & 0x04 || low & 0x10 || qw & 0x01 || high & 0x10 || stick & 0x02)
        k |= KEY_LEFT;
    if (zxcv & 0x04 || bnm & 0x02 || qw & 0x02 || high & 0x0C || stick & 0x01)
        k |= KEY_RIGHT;
    if (low & 0x01 || high & 0x01 || stick & 0x10)
        k |= KEY_FLY;
    return k;
}
#endif

/* A pixel of a dinosaur's tongue, or of a jet of water. The other buffer has
 * the room without them. */
void tongue_seen(uint8_t x, uint8_t y, uint8_t on)
{
    uint16_t at = (uint16_t)(y & 31) << 8 | x;
    uint8_t part = y >> 5;

    ZXN_WRITE_MMU1(L2_PAGE(shown) + part);
    if (on) {
        WIN_TO[at] = spit.kind == 1 ? (y & 1 ? TINT_FLAME : TINT_EMBER) : (x & 1 ? TINT_PALE : TINT_WHITE);
        return;
    }
    ZXN_WRITE_MMU2(L2_PAGE(!shown) + part);
    WIN_TO[at] = WIN_FROM[at];
}

/* --- A game -------------------------------------------------------------- */

static uint8_t keys_any(void)
{
    return (row_read(0x00) & 0x1F) || stick_read() & 0x10;
}

static void sounds_start(void)
{
    uint8_t i;

    for (i = 0; i != noise.sweep_n; ++i)
        sound_tone(noise.sweeps[i]);
    if (noise.clicks)
        sound_click();
}

/* The room comes at once. Then it stands still for its three tones. */
static void room_enter(void)
{
    sp_far16((sp_far16_fn_t)rules_enter, RULES);
    sp_far16_u8(room_paint, !shown, RULES);
    frame_next();
    sp_far16(view_enter, VIEW);
    sounds_start();
#ifndef WILF_TEST
    while (sound_busy()) {
        frame_next();
        sp_far16(view_frame, VIEW);
    }
#endif
    left = 0;
}

static void die(void)
{
    uint8_t n;

    for (n = 0; n != 19; ++n) {
        sound_tone(100);
        while (sound_busy()) {
            frame_next();
            sp_far16_u8(view_hurt, frames_seen, VIEW);
        }
    }
    sp_far16(panel_lives, VIEW);
}

static void travel(void)
{
    static const uint8_t borders[5] = { 0x00, 0x14, 0xA2, 0xA0, 0x02 };
    uint8_t n;

    for (n = 0; n != 28; ++n) {
        BORDER(borders[(n + 6) / 7]);
        sound_tone(130);
        while (sound_busy()) {
            frame_next();
            sp_far16_u8(view_travel, frames_seen, VIEW);
        }
    }
    BORDER(0);
    sp_far16(panel_time, VIEW);
}

static void last_page(void)
{
    uint8_t n = 0;

    sp_far16(front_page, VIEW);
    things[0].state = THING_OFF;
    g.monsters = g.item_seen = g.spits = 0;
    frame_next();
    sp_far16(view_enter, VIEW);
    while (sp_far16(front_letter, VIEW))
        if (!(++n & 7))
            frame_next();
    while (keys_any())
        frame_next();
    while (!keys_any())
        frame_next();
}

/* Returns the time that the game starts in. */
static uint8_t title(void)
{
    uint8_t row, moved;

    sp_far16((sp_far16_fn_t)rules_title, RULES);
    g.spits = 1;
    sp_far16_u8(room_paint, !shown, RULES);
    sp_far16_u8(plate_paint, 0, RULES);
    sp_far16_u8(plate_paint, 1, RULES);
    sp_far16(panel_title, VIEW);
    frame_next();
    sp_far16(view_enter, VIEW);
    left = 0;
    for (;;) {
        moved = (uint8_t)(uint16_t)sp_far16((sp_far16_fn_t)rules_title_step, RULES);
        sounds_start();
        sp_far16(view_word_colour, VIEW);
        left += moved ? 6 * FRAME_50 : 3 * FRAME_50;
        while (left > 0) {
            frame_next();
            sp_far16(view_frame, VIEW);
            if (keys_any())
                goto start;
        }
    }
start:
    sound_off();
    row = row_read(0xF7);
    return row & 0x02 ? 1 : row & 0x04 ? 2 : 0;
}

static void game(uint8_t start)
{
    uint8_t did;

    sp_far16_u8((sp_far16_u8_fn_t)rules_new, start, RULES);
#ifdef WILF_TEST
    test_left = 0;
    if (test_room) {
        g.room = test_room;
        things[0].x = test_x;
        things[0].y = test_y;
    }
#endif
    sp_far16(panel_game, VIEW);
    for (;;) {
        room_enter();
        do {
#ifdef WILF_TEST
            if (g.phase) {
                ++test_phase;
                while (!test_go)
                    ;
                test_go = 0;
            }
            g.lives = 6;
#endif
            did = (uint8_t)(uint16_t)sp_far16((sp_far16_fn_t)rules_phase, RULES);
#ifdef WILF_TEST
            g.lives = 6;
#endif
            if (did == DID_ITEM)
                sp_far16(panel_items, VIEW);
            sp_far16(view_phase, VIEW);
            sounds_start();
            pictures(phase_frames);
        } while (did == DID_PHASE || did == DID_ITEM);
        switch (did) {
        case DID_DEATH:
            die();
            break;
        case DID_GATE:
            travel();
            break;
        case DID_OVER:
            die();
            return;
        case DID_END:
            last_page();
            return;
        case DID_LEAVE:
            return;
        }
    }
}

/* The packed rooms are at the end of the program's own data, in the NEX. */
static void rooms_load(void)
{
    uint8_t page = PAGE_PACKED, old = sp_mmu_slot_get(3);
    uint32_t at = 0;

    sp_nex_data_seek(0 - PACKED_SIZE);
    for (; at < PACKED_SIZE; at += 8192, ++page) {
        ZXN_WRITE_MMU3(page);
        sp_nex_data_read(WIN_ORIG, PACKED_SIZE - at > 8192 ? 8192 : (uint16_t)(PACKED_SIZE - at));
    }
    ZXN_WRITE_MMU3(old);
}

int main(void)
{
    intrinsic_di();
    ZXN_NEXTREG(REG_TURBO_MODE, 0x03);      /* 28 MHz */
    sp_far8(boot_run, SPO_PAGE_BOOT);

    rooms_load();
    load_group(GROUP_MAIN);
    load_palette(SET_CAST, RPC_SELECT_SPRITES_PALETTE_0);
    load_palette(SET_PANEL, RPC_SELECT_LAYER_2_PALETTE_0);
    load_palette(SET_PANEL, RPC_SELECT_LAYER_2_PALETTE_1);
    BORDER(0);
    sp_far16(view_start, VIEW);

    frame_units = sp_video_is_60hz() ? 208 : FRAME_50;
    sound_start();
    sp_irq_im2_on((void *)(((uint16_t)vectors + 31) & ~31), frame_interrupt);
    /* The loading screen stays for a moment. A key ends it. */
    for (left = LOADING_SHOW * FRAME_50; left > 0 && !keys_any();)
        frame_next();
    while (keys_any())
        frame_next();
    for (;;)
        game(title());
}
