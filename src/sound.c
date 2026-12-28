/* The beeper of the original, on the DAC.
 *
 * The original stops for each sound. Here the sound goes in a queue, and its
 * length is part of the length of the phase. The interrupt works out the
 * speaker's on and off times and makes a level of them for each video line. The
 * copper writes one level to the DAC on each line.
 */
#include <stdint.h>
#include <arch/zxn.h>

#include "copper/copper.h"
#include "irq/irq.h"
#include "game.h"

#define DAC_REG    0x2D         /* DACs A and D */
#define LINE_T     224          /* T-states of a 48K Spectrum in a line */
#define LINES_MAX  320
#define AHEAD      8            /* lines from the beam to the first new level */

#define CLICK      0            /* in the queue: a wing beat. Else a tone's count */
#define CLICK_BITS 128
#define CLICK_T    200

static uint8_t queue[16];
static volatile uint8_t queue_in, queue_out;

static volatile uint8_t playing;    /* 0, or what plays: 1 a tone, 2 a click */
static uint8_t count;
static uint8_t level;
static uint16_t edge;               /* T-states to its next change */
static uint8_t silent;
static uint16_t seed = 0x2F6B;

static uint8_t levels[LINES_MAX];
static uint16_t lines;

/* The beam's line. Its two bytes change between two reads. */
static uint16_t line_now(void)
{
    uint8_t high, low;

    do {
        high = ZXN_READ_REG(REG_ACTIVE_VIDEO_LINE_H);
        low = ZXN_READ_REG(REG_ACTIVE_VIDEO_LINE_L);
    } while (high != ZXN_READ_REG(REG_ACTIVE_VIDEO_LINE_H));
    return (uint16_t)(high & 1) << 8 | low;
}

/* The next change of the speaker, or the next sound. */
static void next_edge(void)
{
    uint8_t bit;

    if (playing == 1) {             /* each cycle is shorter than the last */
        level ^= 1;
        edge = 24 * (uint16_t)count + 99;
        if (level)
            return;
        if (--count)
            return;
        playing = 3;                /* its last half */
        return;
    }
    if (playing == 2 && count--) {
        bit = (uint8_t)seed & 1;
        seed >>= 1;
        if (bit)
            seed ^= 0xB400;
        level = bit;
        edge = CLICK_T;
        return;
    }
    level = 0;
    playing = 0;
    edge = LINE_T;
    if (queue_out == queue_in)
        return;
    count = queue[queue_out & 15];
    ++queue_out;
    playing = 1;
    if (count == CLICK) {
        playing = 2;
        count = CLICK_BITS;
    }
    edge = 1;
}

static void levels_make(void)
{
    uint8_t *p = levels, room, on;
    uint16_t n;

    for (n = lines; n; --n) {
        room = LINE_T;
        on = 0;
        while (edge <= room) {
            if (level)
                on += (uint8_t)edge;
            room -= (uint8_t)edge;
            next_edge();
        }
        edge -= room;
        if (level)
            on += room;
        *p++ = 0x80 + (on >> 2);    /* 0x80 is silence */
    }
}

/* Puts n levels in the copper's list, from a line on. */
static const uint8_t *levels_send(const uint8_t *p, uint16_t line, uint16_t n)
{
    uint8_t low = (uint8_t)(line << 2) + 3, high = 0xC0 | (uint8_t)(line >> 6);

    ZXN_NEXTREGA(REG_COPPER_CONTROL_H, high);
    while (n--) {
        ZXN_NEXTREGA(REG_COPPER_CONTROL_L, low);
        ZXN_NEXTREGA(REG_COPPER_DATA, *p++);
        low += 4;
        if (low == 3) {
            ++high;
            ZXN_NEXTREGA(REG_COPPER_CONTROL_H, high);
        }
    }
    return p;
}

void sound_frame(void)
{
    uint16_t line;
    const uint8_t *p;

    if (!sound_busy() && !level) {
        if (silent == 2)
            return;
        ++silent;
    } else
        silent = 0;
    levels_make();
    line = line_now() + AHEAD;
    if (line >= lines)
        line = 0;
    p = levels_send(levels, line, lines - line);
    if (line)
        levels_send(p, 0, line);
}

void sound_start(void)
{
    static uint16_t pair[2];
    uint16_t n, last = 0;

    /* the lines of a frame */
    sp_scanline_wait(1);
    for (;;) {
        n = line_now();
        if (n < last)
            break;
        last = n;
    }
    lines = last + 1;
    if (lines > LINES_MAX)
        lines = LINES_MAX;
    ZXN_WRITE_REG(REG_PERIPHERAL_3, ZXN_READ_REG(REG_PERIPHERAL_3) | 0x08);
    sp_copper_mode(SP_COPPER_STOP);
    for (n = 0; n != lines; ++n) {
        pair[0] = SP_COPPER_WAIT(n, 0);
        pair[1] = SP_COPPER_MOVE(DAC_REG, 0x80);
        sp_copper_load(n << 1, pair, 2);
    }
    pair[0] = SP_COPPER_HALT;
    sp_copper_load(lines << 1, pair, 1);
    edge = LINE_T;
    silent = 2;
    sp_copper_mode(SP_COPPER_FRAME);
}

uint8_t sound_busy(void)
{
    return playing || queue_in != queue_out;
}

void sound_off(void)
{
    queue_out = queue_in;
}

void sound_tone(uint8_t n)
{
    queue[queue_in & 15] = n;
    ++queue_in;
}

void sound_click(void)
{
    sound_tone(CLICK);
}
