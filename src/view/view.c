/* The play area: Layer 2 has the room, and hardware sprites have what moves.
 *
 * The original moves its things in jumps of some pixels, some six times a
 * second. Here each thing follows its place in the rules a part of the way in
 * each video frame, so it moves on every one. */
#include <stdint.h>
#include <arch/zxn.h>
#include <z80.h>

#include "sprite/sprite.h"
#include "dma/dma.h"
#include "layer2/layer2.h"
#include "view/view.h"
#include "view/items.h"

#define PICTURES     (PIC_PANEL_LETTERS)    /* those before the letters */
#define FIRST_OTHER  PIC_MONSTER_7D00_16X16
#define PAT_WILF     0
#define PAT_ITEM     12
#define PAT_GATE     16
#define PAT_ROOM     20                     /* the monsters' pictures of the room */
#define TILES        4                      /* sprites of one thing, at most */
#define SPRITES      ((MONSTERS + 1) * TILES + 1)

typedef struct {
    uint16_t src;                           /* its address less 0x6000 */
    uint8_t w, h, page;
    uint16_t off;
} picture_t;

typedef struct {
    int16_t x, y;                           /* in sixteenths of a pixel */
    uint8_t cols, rows, first, seen;
    uint16_t gfx;
} actor_t;

static picture_t pictures[PICTURES];
static uint8_t pattern_of[PICTURES];        /* 0xFF: not in the pattern RAM */
static uint8_t pattern_next;
static actor_t actors[MONSTERS + 1];
static uint8_t sprites[SPRITES * 5];
static uint8_t beat;

/* --- Patterns ------------------------------------------------------------ */

static void picture_send(const picture_t *p, uint8_t first)
{
    uint8_t tx, ty, x, y;
    const uint8_t *from;

    ZXN_WRITE_MMU2(p->page);
    IO_SPRITE_SLOT = first;
    for (ty = 0; ty < p->h; ty += 16)
        for (tx = 0; tx < p->w; tx += 16)
            for (y = ty; y != ty + 16; ++y) {
                from = WIN_FROM + p->off + (uint16_t)y * p->w + tx;
                for (x = tx; x != tx + 16; ++x, ++from)
                    IO_SPRITE_PATTERN = x < p->w && y < p->h ? *from : PIC_TRANSPARENT;
            }
}

static void actor_look(actor_t *a, const thing_t *t)
{
    uint8_t n, w = t->w << 3;
    const picture_t *p;
    uint16_t src = t->gfx - 0x6000;

    if (a->gfx == t->gfx)
        return;
    a->gfx = t->gfx;
    for (n = FIRST_OTHER, p = pictures + FIRST_OTHER; n != PICTURES; ++n, ++p)
        if (p->src == src && p->w == w && p->h == t->h)
            break;
    if (n == PICTURES) {
        a->seen = 0;
        return;
    }
    a->seen = 1;
    a->cols = (w + 15) >> 4;
    a->rows = (t->h + 15) >> 4;
    if (pattern_of[n] == 0xFF) {
        pattern_of[n] = pattern_next;
        picture_send(p, pattern_next);
        pattern_next += a->cols * a->rows;
    }
    a->first = pattern_of[n];
}

static void wilf_look(void)
{
    uint8_t low = (uint8_t)things[0].gfx;

    actors[0].first = (things[0].gfx >> 8) == 0x89 ? (uint8_t)(low - 0x48) >> 5 : 6 + (low >> 5);
}

/* --- Sprites ------------------------------------------------------------- */

static void sprite_set(uint8_t *s, int16_t x, int16_t y, uint8_t pattern)
{
    if (x <= -16 || x > 255 || y <= -16 || y > 127) {
        s[3] = 0x40;
        return;
    }
    x += 32;
    y += 32;
    s[0] = (uint8_t)x;
    s[1] = (uint8_t)y;
    s[2] = (uint8_t)(x >> 8);
    s[3] = 0xC0 | pattern;
    s[4] = 0;
}

static void sprites_send(void)
{
    uint8_t n, i, c, r, *s = sprites, first;
    int16_t x, y;
    const actor_t *a = actors;

    for (n = 0; n != MONSTERS + 1; ++n, ++a) {
        for (i = 0; i != TILES; ++i)
            s[i * 5 + 3] = 0x40;
        if (a->seen) {
            x = (a->x + 8) >> 4;
            y = (a->y + 8) >> 4;
            first = a->first;
            i = 0;
            for (r = 0; r != a->rows; ++r)
                for (c = 0; c != a->cols; ++c, i += 5)
                    sprite_set(s + i, x + ((uint16_t)c << 4), y + ((uint16_t)r << 4), first++);
        }
        s += TILES * 5;
    }
    s[3] = 0x40;
    if (g.item_seen)
        sprite_set(s, ((uint16_t)g.item_col << 3) - 4, ((uint16_t)g.item_row << 3) - 4,
                   (g.item_seen == 2 ? PAT_GATE : PAT_ITEM) + (beat >> 3 & 3));
    IO_SPRITE_SLOT = 0;
    z80_otir(sprites, 0x57, SPRITES * 5);
}

/* Part of the way to where the rules have it. */
static void follow(int16_t *at, int16_t to, uint8_t fast)
{
    int16_t d = to - *at;

    if (d <= 4 && d >= -4)
        *at = to;
    else
        *at += fast ? d >> 2 : (d * 3) >> 4;
}

static void actors_go(uint8_t jump)
{
    uint8_t n;
    int16_t x, y;
    actor_t *a = actors;
    const thing_t *t = things;

    for (n = 0; n != MONSTERS + 1; ++n, ++a, ++t) {
        x = (uint16_t)t->x << 4;
        y = (int16_t)(175 - t->y) << 4;
        if (jump) {
            a->x = x;
            a->y = y;
        } else {
            follow(&a->x, x, !n);
            follow(&a->y, y, !n);
        }
    }
}

void *view_frame(void)
{
    ++beat;
    actors_go(0);
    sprites_send();
    return 0;
}

void *view_phase(void)
{
    uint8_t n;

    wilf_look();
    for (n = 1; n <= g.monsters; ++n)
        actor_look(&actors[n], &things[n]);
    return 0;
}

void *view_enter(void)
{
    uint8_t n;

    for (n = 0; n != PICTURES; ++n)
        pattern_of[n] = 0xFF;
    pattern_next = PAT_ROOM;
    for (n = 0; n != MONSTERS + 1; ++n) {
        actors[n].gfx = 0;
        actors[n].seen = 0;
    }
    /* the old things go before their patterns change */
    actors_go(1);
    n = g.item_seen;
    g.item_seen = 0;
    sprites_send();
    g.item_seen = n;
    shown ^= 1;
    ZXN_WRITE_REG(REG_LAYER_2_RAM_PAGE, L2_PAGE(shown) >> 1);
    ZXN_WRITE_REG(REG_PALETTE_CONTROL, shown ? 0x04 : 0x00);
    if (things[0].state != THING_OFF) {
        actors[0].seen = 1;
        actors[0].cols = actors[0].rows = 1;
    }
    view_phase();
    sprites_send();
    if (g.spits)                    /* tongue_seen takes the room back from there */
        for (n = 0; n != 4; ++n) {
            ZXN_WRITE_MMU2(L2_PAGE(shown) + n);
            ZXN_WRITE_MMU1(L2_PAGE(!shown) + n);
            sp_dma_copy(WIN_FROM, WIN_TO, 8192);
        }
    return 0;
}

void *view_hurt(uint8_t n)
{
    actors[0].seen = n & 4 ? 0 : 1;
    sprites_send();
    actors[0].seen = 1;
    return 0;
}

void *view_travel(uint8_t n)
{
    actors[0].first = (n >> 1) % 6;
    ++beat;
    sprites_send();
    return 0;
}

/* The words of the title have entries 200 to 207 for themselves, one for each
 * row. The colour goes on with each step, as in the original. */
void *view_word_colour(void)
{
    uint8_t c = things[1].ink & 7, i, v;

    if (!c)
        c = 7;
    ZXN_WRITE_REG(REG_PALETTE_CONTROL, 0x20 | (shown ? 0x04 : 0x00));
    ZXN_WRITE_REG(REG_PALETTE_INDEX, 200);
    for (i = 0; i != 8; ++i) {
        v = 7 - (i >> 1);
        v = (c & 2 ? v << 5 : i < 2 ? 0x60 : 0x20) | (c & 4 ? v << 2 : i < 2 ? 0x0C : 0x04) | (c & 1 ? v >> 1 : i < 2 ? 1 : 0);
        ZXN_WRITE_REG(REG_PALETTE_VALUE_8, v);
    }
    ZXN_WRITE_REG(REG_PALETTE_CONTROL, shown ? 0x04 : 0x00);
    return 0;
}

void *view_start(void)
{
    static pic_t p;
    uint8_t n;
    picture_t *to = pictures;

    for (n = 0; n != PICTURES; ++n, ++to) {
        pic_get(n, &p);
        to->src = p.src;
        to->w = (uint8_t)p.w;
        to->h = (uint8_t)p.h;
        to->page = p.page;
        to->off = p.off;
    }
    pic_get(PIC_PANEL_LETTERS, &p);
    letters_page = p.page;
    letters_at = p.off;
    panel_start();
    sp_spr_hide_all(0, 0);
    sp_spr_transparency_set(PIC_TRANSPARENT);
    sp_spr_clip_set(0, 255, 0, 127);
    for (n = 0; n != 12; ++n)
        picture_send(&pictures[n], PAT_WILF + n);
    sp_spr_8bpp_pattern_upload(PAT_ITEM, 8, item_patterns);
    sp_spr_layers_set(RSLS_SPRITES_VISIBLE | RSLS_LAYER_PRIORITY_SLU | 0x40);
    return 0;
}
