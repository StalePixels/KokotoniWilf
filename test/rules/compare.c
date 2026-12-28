/* The rules beside the original, picture by picture. The original runs in a
 * simulated 48K Spectrum. Both get the same keys.
 *
 *   compare ROM TAPE [-t] SEED ROOM X Y PICTURES FLAGS ...
 *
 * FLAGS: 1 endless lives, 2 the time's items are taken, 4 and 8 the start keys
 * 2 and 3. ROOM 0 starts as a player does. -t writes a line for each picture,
 * with the T-states since the last one and what the picture did. */
#include <stdio.h>
#include <string.h>
#include "z80.h"
#include "rules/rules.h"

static uint8_t boot_mem[65536], boot_r8[8];
static uint16_t boot_pc, boot_sp, boot_iy;
static uint64_t boot_now;

static int times;
static uint32_t seed;
static int key_now, key_left;
static uint8_t queue[4096];             /* keys the original had, for ours */
static unsigned q_in, q_out;
static int playing, start_key, flags;

static uint8_t next_key(void)
{
    static const uint8_t keys[9] = { 0, 1, 2, 4, 5, 6, 4, 5, 6 };

    if (!key_left) {
        seed = seed * 1103515245 + 12345;
        key_now = keys[(seed >> 16) % 9];
        key_left = 5 + (seed >> 20) % 50;
    }
    --key_left;
    return key_now;
}

static uint8_t port_in(uint16_t port)
{
    static uint8_t k;
    uint8_t high = port >> 8, r = 0xFF;

    if (port & 1)
        return 0xFF;
    if (!playing) {
        if (high == 0 && now > boot_now + 10000000)
            return 0xFE;
        if (high == 0xF7)
            return start_key;
        return 0xFF;
    }
    if (pc < 0xA8CB || pc > 0xA94D)
        return 0xFF;                    /* the ROM's interrupt */
    if (high == 0xFE) {
        k = next_key();
        queue[q_in++ & 4095] = k;
        if (k & KEY_RIGHT) r &= ~4;
        if (k & KEY_LEFT) r &= ~2;
    } else if (high == 0xEF && k & KEY_FLY)
        r &= ~1;
    return r;
}
static void port_out(uint16_t port, uint8_t v) { (void)port; (void)v; }

static uint16_t at;                     /* the instruction that ran */

static uint64_t freed, worked;          /* the end of the last halt, and the work before this one */

static void tick(void)
{
    int was = halted;
    static uint64_t frame;
    uint64_t f = now / FRAME_T;

    if (halted) {
        now = (f + 1) * FRAME_T;
        f = now / FRAME_T;
    }
    if (f != frame) {
        frame = f;
        if (iff1) {
            halted = 0;
            iff1 = 0;
            now += 7;
            push(pc);
            pc = 0x38;
        }
    }
    at = 0;
    if (!halted) {
        at = pc;
        step();
        if (halted && !was) worked = now - freed;
    }
    if (was && !halted) freed = now;
}

/* --- ours ---------------------------------------------------------------- */

static uint8_t tape_mem[65536];
static int ours_did;

uint8_t orig8(uint16_t a) { return tape_mem[a]; }
void tongue_seen(uint8_t x, uint8_t y, uint8_t on) { (void)x; (void)y; (void)on; }
uint8_t keys_read(void)
{
    if (q_out == q_in) { printf("our rules read a key more\n"); return 0; }
    return queue[q_out++ & 4095];
}

typedef struct { uint8_t bits[4096], attrs[512]; char text[600]; } picture_t;
static picture_t ring[8];
static unsigned ring_in, ring_out;

static void text_of(char *t, int room, const int *w, int n, const int *m)
{
    int i;

    t += sprintf(t, "r%d p%d,%d %04x f%d%d%d%d w%d l%d n%d g%d", room, w[0], w[1], w[2], w[3], w[4], w[5], w[6], w[7], w[8], w[9], w[10]);
    for (i = 0; i < n; ++i, m += 4)
        t += sprintf(t, " %d,%d,%04x,%d", m[0], m[1], m[2], m[3]);
}

/* The rules draw twice when an item goes, so pictures wait in a ring. */
void phase_seen(void)
{
    picture_t *p = &ring[ring_in++ & 7];
    int m[40], i, w[11] = { things[0].x, things[0].y, things[0].gfx, g.no_right, g.no_left, g.stands, g.no_up,
                            g.wing, g.lives, g.items, g.gate };

    for (i = 0; i < g.monsters; ++i) {
        m[i * 4] = things[i + 1].x; m[i * 4 + 1] = things[i + 1].y;
        m[i * 4 + 2] = things[i + 1].gfx; m[i * 4 + 3] = things[i + 1].state;
    }
    text_of(p->text, g.room, w, g.monsters, m);
    memcpy(p->bits, screen_bits, 4096);
    memcpy(p->attrs, attrs, 512);
}

static int ours_over;

static void ours_go(void)
{
    if (ours_over)
        return;
    if (ours_did < 0 || (ours_did != DID_PHASE && ours_did != DID_ITEM)) {
        if (ours_did == DID_OVER || ours_did == DID_END || ours_did == DID_LEAVE) { ours_over = 1; return; }
        rules_enter();
    }
    if (flags & 1)
        g.lives = 6;
    memset(&noise, 0, sizeof noise);
    {
        int ph = g.phase, i, wh = 0, wo = 0, wn = 0, cells = 0, rows = 0;
        thing_t *t = things + 1, w = things[0];
        for (i = 0; i < g.monsters; ++i, ++t) {
            wh += t->w * t->h; wo += t->w * t->h * (t->old_x & 7); wn += t->w * t->h * (t->x & 7); rows += t->h;
            cells += (t->h / 8 + ((t->y & 7) != 7)) * (t->w + ((t->x & 7) != 0)) + (t->h / 8 + ((t->old_y & 7) != 7)) * (t->w + ((t->old_x & 7) != 0));
        }
        i = things[1].state;
        ours_did = rules_phase();
        if (times && ph) {
            long s = 0; int k;
            for (k = 0; k < noise.sweep_n; ++k) s += 24L * noise.sweeps[k] * (noise.sweeps[k] + 1) + 198 * noise.sweeps[k];
            printf("F %u %d %d %d | %d %d %d %d %d %d %d %d %ld %d %d %d %d %d %d\n", ring_in - 1, ph, w.state, i, g.monsters, wh, wo, wn, cells, rows, w.x & 7, w.old_x & 7,
                   s, noise.clicks, noise.looks, noise.paths, noise.marks, noise.tongues, phase_frames);
        }
    }
    if (flags & 1)
        g.lives = 6;
}

/* --- the original at a picture ------------------------------------------- */

static int m16(int a) { return mem[a] | mem[a + 1] << 8; }

static void theirs(picture_t *p)
{
    int n = mem[0xAEE1], m[40], i, l, c;
    int w[11] = { mem[0x7929], mem[0x792A], m16(0x7925), mem[0xAEEE], mem[0xAEEF], mem[0xAEF0], mem[0xAEF1],
                  mem[0xAEDE], mem[0xAEEA], mem[0xAEE7], mem[0xAEE5] };

    for (i = 0; i < n && i < 9; ++i) {
        int s = 0x7931 + i * 25;
        m[i * 4] = mem[s + 17]; m[i * 4 + 1] = mem[s + 18]; m[i * 4 + 2] = m16(s + 13); m[i * 4 + 3] = mem[s + 19];
    }
    text_of(p->text, mem[0x6183], w, n, m);
    for (l = 0; l < 8; ++l)
        for (c = 0; c < 512; ++c)
            p->bits[l * 512 + c] = mem[0x4000 + (c & 0x300) * 8 + l * 256 + (c & 255)];
    memcpy(p->attrs, mem + 0x5800, 512);
}

/* Ours runs a whole phase at once and reads the keys of the phase after its
 * picture, so it stays some pictures behind. */
#define LAG 4
static picture_t late[8];

static int check(int n)
{
    picture_t *t = &late[n & 7], *o;
    int i;

    for (i = 0; i < 9 && ring_in == ring_out && !ours_over; ++i) ours_go();
    if (ring_in == ring_out) { printf("ours is over, the original is not: %s\n", t->text); return 1; }
    o = &ring[ring_out++ & 7];
    if (strcmp(o->text, t->text)) {
        printf("picture %d\n  original %s\n  ours     %s\n", n, t->text, o->text);
        return 1;
    }
    for (i = 0; i < 4096; ++i)
        if (o->bits[i] != t->bits[i]) {
            printf("picture %d: pixels differ, cell %d,%d line %d: %02x %02x: %s\n", n, i % 512 % 32, i % 512 / 32, i / 512, t->bits[i], o->bits[i], t->text);
            return 1;
        }
    for (i = 0; i < 512; ++i)
        if ((o->attrs[i] ^ t->attrs[i]) & 0x7F) {
            printf("picture %d: colours differ, cell %d,%d: %02x %02x: %s\n", n, i % 32, i / 32, t->attrs[i], o->attrs[i], t->text);
            return 1;
        }
    return 0;
}

static int run(uint32_t s, int room, int x, int y, int pictures)
{
    int done = 0, gate_next = 0, forced = 0, i;
    uint64_t last = 0, since = 0;
    picture_t t;
    static uint8_t rooms_seen[70];

    memcpy(mem, boot_mem, 65536); memcpy(r8, boot_r8, 8);
    pc = 0xA0F0; sp = 0x5DF0; iy = boot_iy; iff1 = 0; halted = 0;
    now = boot_now;
    memcpy(mem + 0x5E25, tape_mem + 0x5E25, 41435);
    seed = s; key_left = 0; q_in = q_out = 0; playing = 0;
    ring_in = ring_out = 0; ours_did = -1; ours_over = 0;
    start_key = flags & 4 ? 0xFD : flags & 8 ? 0xFB : 0xFF;
    rules_title();
    spit.ax = mem[0xFCC0]; spit.ay = mem[0xFCC1];
    fast = !times;
    at = 0;
    while (done < pictures) {
        if (at == 0xA551 && !forced) {
            forced = 1; playing = 1;
            spit.ax = mem[0xFCC0]; spit.ay = mem[0xFCC1];   /* where the title left it */
            rules_new(flags & 4 ? 1 : flags & 8 ? 2 : 0);
            if (room) {
                mem[0x6183] = g.room = room; mem[0x7929] = things[0].x = x; mem[0x792A] = things[0].y = y;
            }
            if (flags & 2)
                gate_next = g.gate = 1;
        }
        if (at == 0xA55F && gate_next) { mem[0xAEE5] = 1; gate_next = 0; }
        if (playing && flags & 1 && at == 0xAAE2) mem[0xAEEA] = 6;
        if (playing && (at == 0xA343 || at == 0xAE4E)) {        /* the title, or the last page */
            for (i = done > LAG ? done - LAG : 0; i < done; ++i)
                if (check(i))
                    return 1;
            for (i = 0; i < 9 && !ours_over; ++i) ours_go();
            if (!ours_over || ring_in != ring_out) { printf("the original is over, ours is not: %s\n", t.text); return 1; }
            break;
        }
        if (playing && at == 0x6D60 && mem[0x7944] != 3) {
            theirs(&t);
            if (times) {
                printf("T %llu %llu %d %d %d", (unsigned long long)worked, (unsigned long long)(now - last), done, mem[0x752F], mem[0x792B]);
                { int j; printf(" m"); for (j = 0; j < mem[0xAEE1]; ++j) { int q = 0x7931 + 25 * j; printf(" %d,%d,%d,%d,%d,%d,%d", mem[q+9], mem[q+10], mem[q+15], mem[q+16], mem[q+17], mem[q+18], mem[q+19]); } printf(" h%d,%d k%d ;", mem[0x754C], mem[0x754D], key_now); }
                printf(" %s\n", t.text);
                last = now;
            }
            late[done & 7] = t;
            if (done >= LAG && check(done - LAG))
                return 1;
            rooms_seen[mem[0x6183]] = 1;
            ++done;
            since = now;
        }
        tick();
        if (playing && now - since > 60000000 && since) { printf("no picture: pc %04x\n", pc); return 1; }
    }
    if (!times) {
        printf("same, %d pictures, rooms", done);
        for (i = 0; i < 70; ++i) if (rooms_seen[i]) printf(" %d", i);
        puts("");
    }
    memset(rooms_seen, 0, sizeof rooms_seen);
    return 0;
}

int main(int c, char **v)
{
    FILE *f = fopen(v[1], "rb");
    int bad = 0, i, k = 3;

    if (!f || fread(mem, 1, 16384, f) != 16384) return 2;
    fclose(f);
    f = fopen(v[2], "rb");
    if (!f) return 2;
    fseek(f, 7052, SEEK_SET);
    if (fread(tape_mem + 0x5E25, 1, 41435, f) != 41435) return 2;
    fclose(f);
    if (k < c && !strcmp(v[k], "-t")) { times = 1; ++k; }
    fast = 1;
    while (now < 12000000) tick();
    memcpy(boot_mem, mem, 65536); memcpy(boot_r8, r8, 8);
    boot_iy = iy; boot_now = now;
    for (; k + 5 < c; k += 6) {
        flags = atoi(v[k + 5]);
        if (!times) { printf("seed %s room %s: ", v[k], v[k + 1]); fflush(stdout); }
        i = run(strtoul(v[k], 0, 10), atoi(v[k + 1]), atoi(v[k + 2]), atoi(v[k + 3]), atoi(v[k + 4]));
        bad += i;
        fflush(stdout);
    }
    return bad != 0;
}
