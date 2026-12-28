/* The panel, and the last page. The panel is the same in both buffers. The
 * letters are the original's own, with a mask, and the ROM's for numbers. */
#include <stdint.h>
#include <arch/zxn.h>

#include "tilemap/tilemap.h"
#include "view/view.h"
#include "view/inks.h"

#define LETTER_FIRST 0x1F
#define LETTER_LIFE  0x55
#define LINE_LIVES   6              /* rows of pixels in the plate */
#define LINE_ITEMS   19
#define LINE_TIME    32
#define LINE_NAME    16
#define LEFT         24
#define NAME_AT      0xAF14
#define YEAR_FIRST   0xA45E         /* the years are numbers in the original's code */
#define YEAR_NEXT    0xACAD         /* each 10 bytes after the last */

uint16_t letters_at;
uint8_t letters_page;
static uint8_t rom_font[768];        /* codes 32 to 127 */

/* A byte of the original's memory. */
static uint8_t tape(uint16_t a)
{
    ZXN_WRITE_MMU2(PAGE_ORIG - 3 + (uint8_t)(a >> 13));
    return WIN_FROM[a & 0x1FFF];
}

void panel_start(void)
{
    sp_font_rom_copy(rom_font - 256);
}

/* 8 x 8 pixels of the plate, in a buffer. No letter crosses a page. */
static uint8_t *place(uint8_t buffer, uint8_t x, uint8_t y)
{
    ZXN_WRITE_MMU1(L2_PAGE(buffer) + 4 + (y >> 5));
    return WIN_TO + ((uint16_t)(y & 31) << 8) + x;
}

static uint8_t plate_ink(uint8_t y)
{
    return y < 24 ? TINT_PLATE_HIGH : TINT_PLATE_LOW;
}

static void letter(uint8_t code, uint8_t x, uint8_t y)
{
    uint8_t b, i, k, v, *to;
    const uint8_t *from;

    ZXN_WRITE_MMU2(letters_page);
    for (b = 0; b != 2; ++b) {
        to = place(b, x, y);
        from = WIN_FROM + letters_at + ((uint16_t)(code - LETTER_FIRST) << 6);
        for (i = 8; i; --i, to += 248)
            for (k = 8; k; --k, ++to) {
                v = *from++;
                if (v != PIC_TRANSPARENT)
                    *to = v;
            }
    }
}

static void clear(uint8_t x, uint8_t y)
{
    uint8_t b, i, k, *to;

    for (b = 0; b != 2; ++b) {
        to = place(b, x, y);
        for (i = 0; i != 8; ++i, to += 248)
            for (k = 8; k; --k)
                *to++ = plate_ink(y + i);
    }
}

static const uint8_t *shape_of(uint8_t code)
{
    return rom_font + ((uint16_t)(code - 32) << 3);
}

static void digit(uint8_t code, uint8_t x, uint8_t y)
{
    uint8_t b, i, k, v, *to;
    const uint8_t *from;

    for (b = 0; b != 2; ++b) {
        to = place(b, x, y);
        from = shape_of(code);
        for (i = 0; i != 8; ++i, to += 248)
            for (v = *from++, k = 8; k; --k, v <<= 1)
                *to++ = v & 0x80 ? i < 4 ? TINT_FLAME : TINT_GOLD : plate_ink(y + i);
    }
}

static uint8_t number(uint16_t n, uint8_t x, uint8_t y)
{
    static const uint16_t tens[4] = { 1000, 100, 10, 1 };
    uint8_t i, d, some = 0;

    for (i = 0; i != 4; ++i) {
        d = '0';
        while (n >= tens[i]) {
            n -= tens[i];
            ++d;
        }
        if (d != '0' || some || i == 3) {
            digit(d, x, y);
            x += 8;
            some = 1;
        }
    }
    return x;
}

static void word(uint8_t code, uint8_t n, uint8_t x, uint8_t y)
{
    for (; n; --n, ++code, x += 8)
        letter(code, x, y);
}

/* The name is 10 letters wide and 3 high. The tape has their codes. */
static void name(void)
{
    uint8_t r, c;

    for (r = 0; r != 3; ++r)
        for (c = 0; c != 10; ++c)
            letter(tape(NAME_AT + 13 * r + c) & 0x7F, 160 + (c << 3), LINE_NAME + (r << 3));
}

void *panel_title(void)
{
    name();
    return 0;
}

void *panel_items(void)
{
    uint8_t x = number(g.items, LEFT + 56, LINE_ITEMS);

    clear(x, LINE_ITEMS);
    return 0;
}

void *panel_time(void)
{
    uint8_t i, x = LEFT + 48;
    uint16_t at = g.era ? YEAR_NEXT + 10 * (uint16_t)(g.era - 1) : YEAR_FIRST;

    for (i = 0; i != 10; ++i)
        clear(x + (i << 3), LINE_TIME);
    word(g.era ? 0x36 : 0x39, 3, x, LINE_TIME);
    x = number(tape(at) | (uint16_t)tape(at + 1) << 8, x + 24, LINE_TIME);
    if (!g.era)
        for (i = 0; i != 3; ++i, x += 8)
            digit('0', x, LINE_TIME);
    return 0;
}

void *panel_lives(void)
{
    uint8_t i, x = LEFT + 64;

    for (i = 0; i != 6; ++i, x += 16) {
        clear(x, LINE_LIVES);
        if (i < g.lives)
            letter(LETTER_LIFE, x, LINE_LIVES);
    }
    return 0;
}

void *panel_game(void)
{
    word(0x30, 6, LEFT, LINE_LIVES);
    word(0x24, 6, LEFT, LINE_ITEMS);
    letter(0x2C, LEFT, LINE_TIME);
    letter(0x2D, LEFT + 8, LINE_TIME);
    letter(0x27, LEFT + 16, LINE_TIME);
    letter(0x2E, LEFT + 24, LINE_TIME);
    letter(0x2F, LEFT + 32, LINE_TIME);
    panel_items();
    panel_time();
    panel_lives();
    return 0;
}

/* --- The last page ------------------------------------------------------- */

#define TEXT_FIRST   0x762A
#define TEXT_END     0x778E
#define KEY_TEXT     0xAEFF         /* its last letter has bit 7 */

static uint16_t text_at;
static uint8_t text_x, text_y;

static void page_letter(uint8_t code)
{
    static const uint8_t inks[8] = { TINT_WHITE, TINT_WHITE, TINT_FLAME, TINT_FLAME, TINT_GOLD, TINT_GOLD, TINT_EMBER, TINT_EMBER };
    const uint8_t *from = shape_of(code);
    uint8_t *to, i, k, v;

    ZXN_WRITE_MMU1(L2_PAGE(shown) + (text_y >> 5));
    to = WIN_TO + ((uint16_t)(text_y & 31) << 8) + text_x;
    for (i = 0; i != 8; ++i, to += 248)
        for (v = *from++, k = 8; k; --k, v <<= 1)
            *to++ = v & 0x80 ? inks[i] : TINT_BLACK;
    text_x += 8;
    if (!text_x)
        text_y += 8;
}

void *front_page(void)
{
    uint8_t part, *to;
    uint16_t n;

    for (part = 0; part != 4; ++part) {
        ZXN_WRITE_MMU1(L2_PAGE(!shown) + part);
        for (to = WIN_TO, n = 8192; n; --n)
            *to++ = TINT_BLACK;
    }
    text_at = TEXT_FIRST;
    text_x = 0;
    text_y = 8;
    return 0;
}

void *front_letter(void)
{
    uint8_t v;

    if (!text_at)
        return 0;
    v = tape(text_at++);
    page_letter(v & 0x7F);
    if (text_at == TEXT_END) {
        text_at = KEY_TEXT;
        text_x = 80;
        text_y = 112;
    } else if (text_at > KEY_TEXT && v & 0x80)
        text_at = 0;
    return (void *)1;
}
