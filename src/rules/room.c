/* The rooms. Each one is a row of 3 bytes for cells that are the same, stored
 * from high addresses to low: colours, count, picture. */
#include <string.h>
#include "rules/rules.h"

#define ROOMS_TOP   0xE7FD          /* the length of room 1, high byte first */
#define CELLS_AT    0xE7FE          /* 8 bytes for each picture */

uint8_t screen_bits[8][AREA_CELLS];
uint8_t attrs[AREA_CELLS];

void room_unpack(uint8_t room)
{
    uint16_t at = ROOMS_TOP, cell = 0, from;
    uint8_t colours, count, line, last, low;
    uint8_t shape[8];

    while (--room)
        at -= (orig8(at) | (uint16_t)orig8(at - 1) << 8) + 2;
    at -= 2;
    while (cell < AREA_CELLS) {
        colours = orig8(at);
        count = orig8(at - 1);
        low = orig8(at - 2);
        at -= 3;
        from = low;
        if (count & 0x80)
            from |= 0x100;
        if (colours & 0x80)
            from |= 0x200;
        from = CELLS_AT + (from << 3);
        for (line = 0; line != 8; ++line)
            shape[line] = orig8(from + line);
        colours &= 0x7F;
        last = count & 0x7F;
        do {
            for (line = 0; line != 8; ++line)
                screen_bits[line][cell] = shape[line];
            attrs[cell] = colours;
            ++cell;
        } while (--last);
    }
}
