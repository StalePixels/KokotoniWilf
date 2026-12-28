/* The rules on this computer, for lockstep.py: ours TAPE ROOM PHASES. The state
 * before each phase, with the bytes in the order that the Next has them. */
#include <stdio.h>
#include <stdlib.h>
#include "rules/rules.h"

static uint8_t mem[65536];
static uint32_t seed;
static int key_now, key_left;

uint8_t orig8(uint16_t a) { return mem[a]; }
void tongue_seen(uint8_t x, uint8_t y, uint8_t on) { (void)x; (void)y; (void)on; }
void phase_seen(void) { }
uint8_t keys_read(void)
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

int main(int c, char **v)
{
    FILE *f = fopen(v[1], "rb");
    int room = atoi(v[2]), most = atoi(v[3]), n = 0, i;
    uint8_t did;

    if (c < 4 || !f || fseek(f, 7052, SEEK_SET) || fread(mem + 0x5E25, 1, 41435, f) != 41435) return 2;
    seed = room;
    rules_title();
    rules_new(0);
    g.room = room;
    things[0].x = things[0].y = 120;
    for (;;) {
        rules_enter();
        do {
            if (g.phase) {
                printf("%d ", ++n);
                for (i = 0; i != 20; ++i) printf("%02x", ((uint8_t *)&g)[i]);
                putchar(' ');
                for (i = 0; i != MONSTERS + 1; ++i) {
                    thing_t *t = &things[i];
                    printf("%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x", t->x, t->y, t->old_x, t->old_y, t->gfx & 255, t->gfx >> 8,
                           t->old_gfx & 255, t->old_gfx >> 8, t->w, t->h, t->ink, t->state);
                }
                putchar('\n');
                if (n == most) return 0;
            }
            g.lives = 6;
            did = rules_phase();
            g.lives = 6;
        } while (did == DID_PHASE || did == DID_ITEM);
        if (did == DID_END) return 0;
    }
}
