#include <string.h>
#include "rules/rules.h"

#define ITEMS_AT     0x6208         /* 4 bytes for each room: row, column, 0, gate */
#define RECORDS_AT   0x8BD8         /* the monsters of the rooms, with FF FF between */
#define WILF_FLY     0x8900
#define WILF_WALK    0x8A00

#define NONE         0xFF
#define LEAVE        1              /* walk, push: Wilf left the room */

#define wilf things[0]

static void sweep(uint8_t count)
{
    if (noise.sweep_n != 4)
        noise.sweeps[noise.sweep_n++] = count;
}

/* --- The screen of the original ------------------------------------------ */

#define CELL_OF(x, y)  ((uint16_t)((175 - (y)) & 0xF8) << 2 | (x) >> 3)
#define LINE_OF(y)     ((uint8_t)(175 - (y)) & 7)

/* The two bytes that a byte covers when it moves to the right by n pixels. */
static uint8_t shift_left, shift_right;

static void shifted(uint8_t b, uint8_t n)
{
    shift_left = b >> n;
    shift_right = n ? (uint8_t)(b << (8 - n)) : 0;
}

static void thing_xor(const thing_t *t, uint8_t x, uint8_t y, uint16_t gfx)
{
    uint16_t cell = CELL_OF(x, y);
    uint8_t line = LINE_OF(y), n = x & 7, row, col, *p;

    for (row = t->h; row; --row) {
        p = screen_bits[line] + cell;
        for (col = t->w; col; --col) {
            shifted(orig8(gfx++), n);
            *p++ ^= shift_left;
            *p ^= shift_right;
        }
        if (++line == 8) {
            line = 0;
            cell += 32;
            if (cell >= AREA_CELLS)
                return;
        }
    }
}

static void ink_put(const thing_t *t, uint8_t x, uint8_t y, uint8_t ink)
{
    uint8_t rows = t->h >> 3, cols = t->w, n;
    uint16_t cell = CELL_OF(x, y);
    uint8_t *p;

    if ((y & 7) != 7)
        ++rows;
    if (x & 7)
        ++cols;
    for (; rows && cell < AREA_CELLS; --rows, cell += 32)
        for (p = attrs + cell, n = cols; n; --n, ++p)
            *p = (*p & 0xF8) | ink;
}

static void monster_draw(thing_t *t)
{
    switch (t->state) {
    case THING_ON:
        /* Fault: the cells that a monster leaves become white, and then
         * nothing stops at them. */
        ink_put(t, t->old_x, t->old_y, 7);
        ink_put(t, t->x, t->y, t->ink);
        thing_xor(t, t->old_x, t->old_y, t->old_gfx);
        break;
    case THING_NEW:
        t->state = THING_ON;
        break;
    default:
        return;
    }
    thing_xor(t, t->x, t->y, t->gfx);
    t->old_x = t->x;
    t->old_y = t->y;
    t->old_gfx = t->gfx;
}

/* What Wilf's pixels are on, in one cell. The last cell counts. */
static void touched(uint8_t on, uint16_t cell, uint8_t y)
{
    uint8_t a = attrs[cell], ink = a & 7, x;

    ++noise.marks;
    if (a & 0x40) {
        g.touch = 2;
        return;
    }
    if (ink == 7)
        return;
    if (ink == 3 || ink == 5 || ink == 6) {
        g.touch = 1;
        return;
    }
    x = ((uint8_t)cell << 3) + 7;
    while (!(on & 1)) {
        on >>= 1;
        --x;
    }
    g.hit_x = x;
    g.hit_y = y;
}

static void wilf_draw(void)
{
    uint16_t cell, gfx;
    uint8_t line, n, row, col, y, *p;

    switch (wilf.state) {
    case THING_OFF:
        return;
    case THING_ERASE:
        wilf.state = THING_OFF;
        thing_xor(&wilf, wilf.old_x, wilf.old_y, wilf.old_gfx);
        return;
    case THING_NEW:
        wilf.state = THING_ON;
        thing_xor(&wilf, wilf.x, wilf.y, wilf.gfx);
        break;
    default:
        thing_xor(&wilf, wilf.old_x, wilf.old_y, wilf.old_gfx);
        cell = CELL_OF(wilf.x, wilf.y);
        line = LINE_OF(wilf.y);
        n = wilf.x & 7;
        gfx = wilf.gfx;
        y = wilf.y;
        for (row = 16; row; --row, --y) {
            p = screen_bits[line] + cell;
            for (col = 0; col != 2; ++col) {
                shifted(orig8(gfx++), n);
                if (*p & shift_left)
                    touched(*p & shift_left, cell + col, y);
                *p++ ^= shift_left;
                if (*p & shift_right)
                    touched(*p & shift_right, cell + col + 1, y);
                *p ^= shift_right;
            }
            if (++line == 8) {
                line = 0;
                cell += 32;
            }
        }
    }
    wilf.old_x = wilf.x;
    wilf.old_y = wilf.y;
    wilf.old_gfx = wilf.gfx;
}

static void draw_all(void)
{
    uint8_t i;

    wilf_draw();
    for (i = 1; i <= g.monsters; ++i)
        monster_draw(&things[i]);
}

/* --- The monsters -------------------------------------------------------- */

static void looks_step(void)
{
    uint8_t i;
    uint16_t gfx;
    mover_t *m = movers;

    for (i = 1; i <= g.monsters; ++i, ++m) {
        if (m->look_time--)
            continue;
        for (;;) {
            ++noise.looks;
            m->look += 3;
            gfx = orig16(m->look);
            if (gfx)
                break;
            m->look = m->look_first;
        }
        things[i].gfx = gfx;
        m->look_time = orig8(m->look + 2);
    }
}

static void paths_step(void)
{
    uint8_t i;
    uint16_t look;
    mover_t *m = movers;

    for (i = g.monsters; i; --i, ++m) {
        if (m->path_time--)
            continue;
        for (;;) {
            ++noise.paths;
            m->path += 5;
            m->path_time = orig8(m->path);
            if (m->path_time)
                break;
            m->path = m->path_first;
        }
        m->dx = orig8(m->path + 1);
        m->dy = orig8(m->path + 2);
        look = orig16(m->path + 3);
        if (look) {
            m->look = m->look_first = look;
            m->look_time = 0;
        }
    }
}

/* A step: 3 is none, 2 is one pixel to the left or down, 0xFD is one to the
 * right or up. */
static uint8_t step_of(uint8_t v)
{
    if (v == 0x80)
        return 0;
    return v & 0x80 ? v + 4 : v - 3;
}

static void movers_go(void)
{
    uint8_t i;

    for (i = 0; i != g.monsters; ++i) {
        things[i + 1].x += step_of(movers[i].dx);
        things[i + 1].y -= step_of(movers[i].dy);
    }
}

static void monsters_step(void)
{
    looks_step();
    paths_step();
    movers_go();
}

static void monsters_load(void)
{
    uint16_t at = RECORDS_AT;
    uint8_t n = g.room;
    thing_t *t = things + 1;
    mover_t *m = movers;

    while (n)
        if (orig8(at++) == 0xFF && orig8(at) == 0xFF) {
            ++at;
            --n;
        }
    for (n = 0; n != MONSTERS && (orig8(at) != 0xFF || orig8(at + 1) != 0xFF); ++n, ++t, ++m) {
        t->x = orig8(at);
        t->y = orig8(at + 1);
        t->w = orig8(at + 2);
        t->h = orig8(at + 3);
        t->state = THING_NEW;
        m->look = m->look_first = orig16(at + 4);
        m->path = m->path_first = orig16(at + 6);
        m->look_time = m->path_time = 0;
        at += 8;
    }
    g.monsters = n;
    things[1].ink = g.room == 6 || g.room == 13 || g.room == 22 || g.room == 27 ? 3 : 5;
    things[2].ink = g.room == 27 ? 3 : 6;
    things[3].ink = 6;
    things[4].ink = 3;
    things[5].ink = 6;
}

/* --- The tongues of the dinosaurs ---------------------------------------- */

static void dot(uint8_t x, uint8_t y)
{
    uint16_t cell = CELL_OF(x, y);

    uint8_t *p = screen_bits[LINE_OF(y)] + cell, b = 0x80 >> (x & 7);

    *p ^= b;
    attrs[cell] = 0x0E;
    tongue_seen(x, 175 - y, *p & b);
}

static void spit_dots(void)
{
    uint8_t along = spit.kind == 1;

    dot(spit.ax, spit.ay);
    dot(spit.bx, spit.by);
    if (along) {
        dot(spit.ax, spit.ay + 1);
        dot(spit.bx, spit.by + 1);
    } else {
        dot(spit.ax + 1, spit.ay);
        dot(spit.bx + 1, spit.by);
    }
}

static void spit_step(void)
{
    uint8_t d;

    if (!spit.started) {
        spit.started = 1;
        spit.count = 1;
        spit.ax = spit.ax0;
        spit.ay = spit.ay0;
    }
    spit_dots();
    d = spit.back ? 0xFF : 1;
    if (spit.kind == 1) {
        spit.ax += d;
        spit.bx -= d;
    } else {
        spit.ay += d;
        spit.by += d;
    }
    if (++spit.count == spit.length) {
        spit.back ^= 1;
        spit.count = 1;
        spit_dots();
    }
}

/* The places and the length are numbers in the original's code: the first and
 * the second line start with the low bytes of `at` and `at` + 8. */
static void spit_start(uint8_t kind, uint16_t at, uint16_t length_at)
{
    spit.kind = kind;
    spit.ax0 = orig8(at);           /* ax and ay keep the last room's place
                                     * until the first step, as the original's */
    spit.ay0 = orig8(at + 2);
    spit.bx = orig8(at + 8);
    spit.by = orig8(at + 10);
    spit.length = orig8(length_at);
    spit.started = spit.back = 0;
}

/* --- Wilf ---------------------------------------------------------------- */

static uint8_t room_left(void)
{
    if (g.room < ROOMS)
        ++g.room;
    return LEAVE;
}

static uint8_t room_right(void)
{
    if (g.room > 1)
        --g.room;
    return LEAVE;
}

static uint8_t room_down(void)
{
    if (g.room <= ROOMS - 4)
        g.room += 4;
    wilf.y = 0xAC;
    return LEAVE;
}

static uint8_t room_up(void)
{
    if (g.room > 4)
        g.room -= 4;
    wilf.y = 0x47;
    return LEAVE;
}

/* The pictures of Wilf are 32 bytes each: 3 for each side in the air, 4 for
 * each side on the ground. */
static uint8_t wilf_walk(void)
{
    uint8_t keys = keys_read(), low = (uint8_t)wilf.gfx, walks = (wilf.gfx >> 8) == (WILF_WALK >> 8);

    if (keys & KEY_LEFT) {
        if (walks) {
            if (low < 0x47)
                low = 0x68;
            low = low == 0xA8 ? 0x68 : low + 0x20;
        } else if (low < 0xA7)
            low = 0xA8;
        wilf.gfx = (wilf.gfx & 0xFF00) | low;
        g.no_right = 0;
        if (!g.no_left) {
            if (wilf.x < 2) {
                wilf.x = 0xEC;
                return room_left();
            }
            --wilf.x;
        }
    } else if (keys & KEY_RIGHT) {
        if (walks) {
            if (low >= 0x49)
                low = 0x08;
            low = low == 0x48 ? 0x08 : low + 0x20;
        } else if (low >= 0xA7)
            low = 0x48;
        wilf.gfx = (wilf.gfx & 0xFF00) | low;
        g.no_left = 0;
        if (!g.no_right) {
            if (wilf.x >= 0xEF) {
                wilf.x = 8;
                return room_right();
            }
            ++wilf.x;
        }
    }
    if (keys & KEY_FLY) {
        g.stands = 0;
        if (!g.no_up) {
            if (wilf.y >= 0xAD)
                return room_up();
            ++wilf.y;
        }
    } else {
        g.no_up = 0;
        if (!g.stands) {
            if (wilf.y < 0x41)
                return room_down();
            --wilf.y;
        }
    }
    return 0;
}

/* Something solid is in Wilf's way: he goes one pixel away from it. */
static uint8_t wilf_push(void)
{
    if ((g.hit_x & g.hit_y) == NONE)
        return 0;
    sweep(40);
    if ((uint8_t)(wilf.x + 8) >= g.hit_x) {
        g.no_left = 1;
        if (++wilf.x >= 0xF0) {
            wilf.x = 8;
            return room_right();
        }
    } else {
        g.no_right = 1;
        if (wilf.x < 2) {
            wilf.x = 0xEB;
            return room_left();
        }
        --wilf.x;
    }
    if ((uint8_t)(wilf.y - 8) >= g.hit_y) {
        g.stands = 1;
        if (++wilf.y == 0xAE)
            return room_up();
    } else {
        g.no_up = 1;
        if (--wilf.y < 0x40)
            return room_down();
    }
    return 0;
}

static uint8_t byte_at(uint8_t x, uint8_t y)
{
    if (y < 48)                     /* the panel */
        return 0;
    return screen_bits[LINE_OF(y)][CELL_OF(x, y)];
}

static uint8_t pixel_at(uint8_t x, uint8_t y)
{
    return byte_at(x, y) & (0x80 >> (x & 7));
}

/* What stopped Wilf can be gone. */
static void wilf_feel(void)
{
    if (!pixel_at(wilf.x + 13, wilf.y - 8))
        g.no_right = 0;
    if (!pixel_at(wilf.x + 2, wilf.y - 8))
        g.no_left = 0;
    if (!byte_at(wilf.x + 8, wilf.y + 1))
        g.no_up = 0;
    if (!byte_at(wilf.x + 8, wilf.y - 17))
        g.stands = 0;
}

static void wilf_wings(void)
{
    uint8_t low = (uint8_t)wilf.gfx;

    if (--g.wing)
        return;
    g.wing = 1;
    if ((wilf.gfx >> 8) != (WILF_FLY >> 8))
        low = low < 0x49 ? 0x48 : 0xA8;
    if (low == 0x88 || low == 0xE8) {
        low -= 0x40;
        ++noise.clicks;
    } else
        low += 0x20;
    wilf.gfx = WILF_FLY | low;
}

static void wilf_lands(void)
{
    if ((wilf.gfx >> 8) == (WILF_WALK >> 8))
        return;
    wilf.gfx = WILF_WALK | ((uint8_t)wilf.gfx < 0xA9 ? 0x08 : 0x68);
}

/* --- Items and gates ----------------------------------------------------- */

#define STAR_AT      0xA6BB         /* its rows are in the original's code, 3 apart */
/* The numbers of the times are in the original's code: the items that are gone
 * when a time is empty, the room of its gate, the room that the gate goes to. */
#define TIMES        6
#define FULL(n)      orig8(0xAC4C + 5 * (uint16_t)(n))
#define GATE(n)      orig8(0xACB0 + 10 * (uint16_t)(n))
#define GOES_TO(n)   orig8(0xACAB + 10 * (uint16_t)(n))

static void item_find(void)
{
    uint16_t at = ITEMS_AT - 4 + ((uint16_t)g.room << 2);

    g.item_seen = 0;
    g.item_row = orig8(at);
    g.item_col = orig8(at + 1);
    if (g.item_row > 15)
        return;
    if (g.taken[g.room] && !(g.gate && orig8(at + 3) == 1))
        return;
    g.item_seen = g.gate ? 2 : 1;
}

/* The painting of the room needs the cell without it. */
static void item_put(void)
{
    uint16_t cell;
    uint8_t i;

    if (!g.item_seen)
        return;
    cell = (uint16_t)g.item_row << 5 | g.item_col;
    attrs[cell] |= g.gate ? 0xC0 : 0x40;
    for (i = 0; i != 8; ++i)
        screen_bits[i][cell] = orig8(STAR_AT + i * 3);
}

static uint8_t item_take(void)
{
    uint16_t cell = (uint16_t)g.item_row << 5 | g.item_col;
    uint8_t i;

    g.touch = 0;
    if (g.gate) {
        for (i = 0; i != TIMES - 1; ++i)
            if (g.room == GATE(i)) {
                g.era = i + 1;
                g.room = GOES_TO(i);
                wilf.x = 0xC8;
                wilf.y = 0xA0;
                g.gate = 0;
                return DID_GATE;
            }
        g.ended = 1;
        return DID_PHASE;
    }
    sweep(50);
    g.taken[g.room] = 1;
    attrs[cell] &= 0x3F;
    wilf.state = THING_ERASE;
    phase_seen();
    draw_all();
    for (i = 0; i != 8; ++i)
        screen_bits[i][cell] = 0;
    wilf.state = THING_NEW;
    phase_seen();
    draw_all();
    g.item_seen = 0;
    ++g.items;
    for (i = 0; i != TIMES; ++i)
        if (g.items == FULL(i))
            g.gate = 1;
    return DID_ITEM;
}

/* --- A game -------------------------------------------------------------- */

void rules_new(uint8_t start)
{
    memset(&g, 0, sizeof g);
    g.era = start;
    g.room = start ? GOES_TO(start - 1) : 1;
    g.items = start ? FULL(start - 1) : 0;
    g.whole = !start;
    g.lives = 6;
    g.wing = 8;
    wilf.gfx = WILF_FLY | 0xA8;
    wilf.x = 0xC8;
    wilf.y = 0xA0;
    wilf.w = 2;
    wilf.h = 16;
    g.entry_x = wilf.x;
    g.entry_y = wilf.y;
}

void rules_enter(void)
{
    memset(&noise, 0, sizeof noise);
    g.entry_x = wilf.x;
    g.entry_y = wilf.y;
    wilf.state = THING_NEW;
    monsters_load();
    g.touch = 0;
    g.spits = 0;
    if (g.room == 2) {
        g.spits = 1;
        spit_start(1, 0xA5E5, 0xA5FA);
    } else if (g.room == 5) {
        g.spits = 1;
        spit_start(3, 0xA613, 0xA628);
    }
    room_unpack(g.room);
    sweep(100);
    sweep(30);
    sweep(75);
    item_find();
    g.hit_x = g.hit_y = NONE;
    g.phase = 0;
}

/* The monsters move, then Wilf. */
static uint8_t all_go(void)
{
    monsters_step();
    return wilf_walk();
}

/* --- Time ---------------------------------------------------------------- */

/* What the phase that comes takes a 48K Spectrum, in 16 T-states: the drawing,
 * by the sizes of the things and how far they are shifted in their cells.
 * docs/map.md has the numbers. */
static uint16_t cost_before(void)
{
    static uint8_t size, cells;
    uint16_t c;
    uint8_t i, now = wilf.x & 7, was = wilf.old_x & 7;
    const thing_t *t = things + 1;

    if (g.phase == 2)
        return 4575 + 295 * (uint16_t)g.monsters + 120 * (uint16_t)now + 111 * (uint16_t)was;
    if (g.phase == 3)
        return 4500 + 292 * (uint16_t)g.monsters + 112 * (uint16_t)now + 106 * (uint16_t)was;
    c = 4288 + 285 * (uint16_t)g.monsters + 134 * (uint16_t)now + 121 * (uint16_t)was;
    for (i = g.monsters; i; --i, ++t) {
        now = t->x & 7;
        was = t->old_x & 7;
        size = t->w * t->h;
        cells = ((t->h >> 3) + ((t->y & 7) != 7)) * (t->w + (now != 0))
              + ((t->h >> 3) + ((t->old_y & 7) != 7)) * (t->w + (was != 0));
        c += 46 * (uint16_t)size + 47 * (uint16_t)t->h + ((uint16_t)cells * 25 >> 1)
           + ((uint16_t)size * (18 * (uint16_t)was + 19 * (uint16_t)now) >> 2);
    }
    return c;
}

/* And what it did after that. */
static uint16_t cost_after(void)
{
    uint8_t i, n;
    uint16_t c = 120 * (uint16_t)noise.marks + 1687 * (uint16_t)noise.clicks + 57 * (uint16_t)noise.looks
               + 32 * (uint16_t)noise.paths + 368 * (uint16_t)noise.tongues;

    for (i = 0; i != noise.sweep_n; ++i) {
        n = noise.sweeps[i];
        c += (3 * (uint16_t)n * (uint8_t)(n + 1) >> 1) + ((uint16_t)n * 99 >> 3);
    }
    return c;
}

static uint8_t phase_go(void);

uint8_t rules_phase(void)
{
    uint8_t did;
    uint16_t c;

    memset(&noise, 0, sizeof noise);
    if (!g.phase) {                             /* no picture */
        phase_frames = 0;
        return phase_go();
    }
    c = wilf.state == THING_ON ? cost_before() : 4368;
    did = phase_go();
    c += cost_after();
    for (phase_frames = 1; c > 4368; c -= 4368)
        ++phase_frames;
    return did;
}

static uint8_t phase_go(void)
{
    uint8_t did = DID_PHASE;

    switch (g.phase) {
    case 0:                                     /* after rules_enter */
        item_put();
        if (all_go())
            return DID_ROOM;
        g.phase = 1;
        return DID_PHASE;
    case 1:
        phase_seen();
        draw_all();
        if (wilf_push() || wilf_walk())
            return DID_ROOM;
        g.hit_x = g.hit_y = NONE;
        g.phase = 2;
        return DID_PHASE;
    case 2:
        phase_seen();
        wilf_draw();
        if (wilf_push())
            return DID_ROOM;
        if (g.spits) {
            uint16_t a = CELL_OF(spit.ax, spit.ay), b = CELL_OF(spit.bx, spit.by);
            if (spit.kind == 1) {
                attrs[a + 1] = 0x0F;
                attrs[b - 1] = 0x0F;
            } else {
                if (a >= 32) attrs[a - 32] = 0x0F;
                if (b >= 32) attrs[b - 32] = 0x0F;
            }
            spit_step();
            ++noise.tongues;
        }
        wilf_feel();
        if (g.ended)
            return g.whole ? DID_END : DID_LEAVE;
        if (g.stands)
            wilf_lands();
        else
            wilf_wings();
        if (all_go())
            return DID_ROOM;
        g.hit_x = g.hit_y = NONE;
        g.phase = 3;
        return DID_PHASE;
    default:
        phase_seen();
        wilf_draw();
        if (wilf_push())
            return DID_ROOM;
        if (g.touch == 1) {
            wilf.x = g.entry_x;
            wilf.y = g.entry_y;
            return --g.lives ? DID_DEATH : DID_OVER;
        }
        if (g.touch == 2) {
            did = item_take();
            if (did == DID_GATE)
                return did;
        }
        g.hit_x = g.hit_y = NONE;
        if (all_go())
            return DID_ROOM;
        g.phase = 1;
        return did;
    }
}

/* --- The title ----------------------------------------------------------- */

#define WORD_FIRST   0x7274         /* 8 x 8 bytes, and 4 x 8 */
#define WORD_SECOND  0x72B5

void rules_title(void)
{
    uint8_t i;

    memset(&g, 0, sizeof g);
    g.room = 2;
    g.monsters = 2;
    wilf.state = THING_OFF;
    room_unpack(2);
    for (i = 1; i != 3; ++i) {
        things[i].state = THING_NEW;
        things[i].h = 8;
        things[i].ink = 4;
        movers[i - 1].look = movers[i - 1].look_first = 0;
        movers[i - 1].path_time = 0;
        movers[i - 1].dx = 0x80;
    }
    things[1].w = 8;
    things[1].x = orig8(0xA38E);
    things[1].y = orig8(0xA390);
    things[1].gfx = WORD_FIRST;
    movers[0].path = movers[0].path_first = 0x77B5;
    things[2].w = 4;
    things[2].x = orig8(0xA396);
    things[2].y = orig8(0xA398);
    things[2].gfx = WORD_SECOND;
    movers[1].path = movers[1].path_first = 0x77A1;
    spit_start(1, 0xA35E, 0xA354);
    i = spit.ax0;                   /* here y comes before x */
    spit.ax0 = spit.ay0;
    spit.ay0 = i;
}

uint8_t rules_title_step(void)
{
    uint8_t i, moved = movers[0].dx != 0x80;

    memset(&noise, 0, sizeof noise);
    if (moved)
        sweep(100);
    for (i = 1; i != 3; ++i)
        things[i].ink = (things[i].ink + 1) & 7;
    paths_step();
    movers_go();
    draw_all();
    if (movers[0].dx != 0x80)
        spit_step();
    return moved;
}
