/* The paintings of the rooms. A packed room is a mask: XOR with 0xFF where the
 * original has a set pixel gives the painting's palette indexes. */
#include <stdint.h>
#include <arch/zxn.h>
#include <compress/zx7.h>

#include "palette/palette.h"
#include "game.h"
#include "rules/packed.h"

/* The original's memory, through MMU3. */
uint8_t orig8(uint16_t a)
{
    ZXN_WRITE_MMU3(PAGE_ORIG - 3 + (uint8_t)(a >> 13));
    return WIN_ORIG[a & 0x1FFF];
}

/* 32 bytes of pixels over 256 bytes of a mask. */
static void row_paint(const uint8_t *pixels, uint8_t *to) __naked __z88dk_callee __preserves_regs(iyl,iyh)
{
    (void)pixels;
    (void)to;
__asm
    pop bc
    pop de
    pop hl
    push bc
    ld b,32
row_byte:
    ld a,(de)
    inc de
    or a
    jr z,row_skip
    ld c,a
    rl c
    jr nc,row_clear0
    ld a,(hl)
    cpl
    ld (hl),a
row_clear0:
    inc l
    rl c
    jr nc,row_clear1
    ld a,(hl)
    cpl
    ld (hl),a
row_clear1:
    inc l
    rl c
    jr nc,row_clear2
    ld a,(hl)
    cpl
    ld (hl),a
row_clear2:
    inc l
    rl c
    jr nc,row_clear3
    ld a,(hl)
    cpl
    ld (hl),a
row_clear3:
    inc l
    rl c
    jr nc,row_clear4
    ld a,(hl)
    cpl
    ld (hl),a
row_clear4:
    inc l
    rl c
    jr nc,row_clear5
    ld a,(hl)
    cpl
    ld (hl),a
row_clear5:
    inc l
    rl c
    jr nc,row_clear6
    ld a,(hl)
    cpl
    ld (hl),a
row_clear6:
    inc l
    rl c
    jr nc,row_clear7
    ld a,(hl)
    cpl
    ld (hl),a
row_clear7:
    inc l
    djnz row_byte
    ret
row_skip:
    ld a,l
    add a,8
    ld l,a
    djnz row_byte
    ret
__endasm;
}
/* The same in C:
static void row_paint(const uint8_t *pixels, uint8_t *to)
{
    uint8_t n = 32, b, k;

    do {
        b = *pixels++;
        for (k = 8; k; --k, b <<= 1, ++to)
            if (b & 0x80)
                *to = ~*to;
    } while (--n);
}
 */

/* Maps the start of a packed block to MMU2 and MMU3. */
static uint8_t *block_map(uint8_t n)
{
    uint32_t at = PACKED_TABLE + 3 * (uint16_t)n;
    uint8_t *p;

    ZXN_WRITE_MMU2(PAGE_PACKED + (uint8_t)(at >> 13));
    ZXN_WRITE_MMU3(PAGE_PACKED + 1 + (uint8_t)(at >> 13));
    p = WIN_FROM + ((uint16_t)at & 0x1FFF);
    at = p[0] | (uint16_t)p[1] << 8 | (uint32_t)p[2] << 16;
    ZXN_WRITE_MMU2(PAGE_PACKED + (uint8_t)(at >> 13));
    ZXN_WRITE_MMU3(PAGE_PACKED + 1 + (uint8_t)(at >> 13));
    return WIN_FROM + ((uint16_t)at & 0x1FFF);
}

void *room_paint(uint8_t buffer)
{
    uint8_t *p = block_map(g.room), part, row, n = *p++;
    uint8_t *to;

    sp_pal_9bit_load(buffer ? RPC_SELECT_LAYER_2_PALETTE_1 : RPC_SELECT_LAYER_2_PALETTE_0, 0, p, n);
    p += (uint16_t)n << 1;
    for (part = 0; part != 4; ++part) {
        ZXN_WRITE_MMU1(L2_PAGE(buffer) + part);
        dzx7_standard(p + 2, WIN_TO);
        p += (*p | (uint16_t)p[1] << 8) + 2;
        to = WIN_TO;
        for (row = 0; row != 32; ++row, to += 256)
            row_paint(screen_bits[row & 7] + ((uint16_t)part << 7) + ((uint16_t)(row & 0x18) << 2), to);
    }
    return 0;
}

void *plate_paint(uint8_t buffer)
{
    uint8_t *p = block_map(0) + 1, part;

    for (part = 4; part != 6; ++part) {
        ZXN_WRITE_MMU1(L2_PAGE(buffer) + part);
        dzx7_standard(p + 2, WIN_TO);
        p += (*p | (uint16_t)p[1] << 8) + 2;
    }
    return 0;
}
