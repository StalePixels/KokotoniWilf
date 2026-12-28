/* The rules of the game. They change the state and never draw. docs/map.md
 * describes the original that they come from.
 *
 * A picture of the original has one or more phases. In each phase it draws
 * Wilf, waits for the frame interrupt first, and then works out what is next:
 *
 *     PHASE_ALL     Wilf and the monsters are drawn
 *     PHASE_WILF    Wilf only. Then: spit, standing, wings, monsters move
 *     PHASE_LAST    Wilf only. Then: death or item, monsters move
 *
 * rules_phase runs the next one. */
#ifndef RULES_H
#define RULES_H

#include <stdint.h>

#define MONSTERS     5
#define ROOMS        66
#define AREA_CELLS   512            /* 32 x 16 */

#define KEY_RIGHT    0x01
#define KEY_LEFT     0x02
#define KEY_FLY      0x04

/* What rules_phase and rules_new return. */
#define DID_PHASE    0              /* one phase: things moved */
#define DID_ROOM     1              /* a room is new: rules_enter comes next */
#define DID_DEATH    2              /* Wilf died. rules_enter comes next */
#define DID_OVER     3              /* and it was the last one */
#define DID_ITEM     4              /* an item is taken */
#define DID_GATE     5              /* through a gate to the next time */
#define DID_END      6              /* the amulet is complete */
#define DID_LEAVE    7              /* the same, in a game that did not start at the first time */

/* A thing that is drawn: Wilf is 0, the monsters come after. A place is the
 * top left pixel, with y from the bottom as the original has it: row 0 of the
 * play area is y 175. */
typedef struct {
    uint8_t  x, y;                  /* where it goes */
    uint8_t  old_x, old_y;          /* where it is drawn */
    uint16_t gfx, old_gfx;          /* addresses of the original */
    uint8_t  w, h;                  /* bytes, rows */
    uint8_t  ink;                   /* what it puts in the cells under it */
    uint8_t  state;                 /* THING_* */
} thing_t;

#define THING_OFF    0
#define THING_ON     1
#define THING_NEW    2
#define THING_ERASE  3

/* How a monster moves. The pointers are addresses of the original. */
typedef struct {
    uint8_t  dx, dy;                /* 0x80: none; else see mover_go */
    uint8_t  look_time, path_time;
    uint16_t path, look, path_first, look_first;
} mover_t;

/* Two lines of two pixels that grow and shrink: the dinosaurs' tongues. */
typedef struct {
    uint8_t  kind;                  /* 1: along x. 3: along y */
    uint8_t  started, back;
    uint8_t  count, length;
    uint8_t  ax, ay, ax0, ay0;
    uint8_t  bx, by;
} spit_t;

typedef struct {
    uint8_t  room;                  /* 1 to 66. +1 is to the left, +4 is down */
    uint8_t  phase;
    uint8_t  monsters;
    uint8_t  hit_x, hit_y;          /* both 0xFF: nothing */
    uint8_t  touch;                 /* 1: deadly. 2: an item or a gate */
    uint8_t  no_right, no_left, stands, no_up;
    uint8_t  wing;                  /* passes to the first beat */
    uint8_t  entry_x, entry_y;
    uint8_t  items, lives;
    uint8_t  gate;                  /* every item of this time is taken */
    uint8_t  ended;
    uint8_t  whole;                 /* started at the first time */
    uint8_t  spits;                 /* the room has tongues */
    uint8_t  era;                   /* 0 to 5 */
    uint8_t  taken[ROOMS + 1];
    uint8_t  item_seen;             /* 0, 1 item, 2 gate */
    uint8_t  item_row, item_col;
} game_t;

/* What the original did since the caller emptied this: its sounds, and what
 * takes its time. */
typedef struct {
    uint8_t  sweeps[4];             /* the counts of the falling tones */
    uint8_t  sweep_n;
    uint8_t  clicks;                /* wing beats */
    uint8_t  looks, paths;          /* steps in the tables of the monsters */
    uint8_t  marks;                 /* cells that touched() looked at */
    uint8_t  tongues;
} noise_t;

extern game_t  g;
extern thing_t things[MONSTERS + 1];
extern mover_t movers[MONSTERS];
extern spit_t  spit;
extern noise_t noise;               /* of the last rules_phase or rules_enter */
extern uint8_t phase_frames;        /* how long the last phase took the original, in 50ths */

/* The play area as the original has it on its screen, for what touches what. */
extern uint8_t screen_bits[8][AREA_CELLS];
extern uint8_t attrs[AREA_CELLS];

/* start: 0, 1 or 2, the first three times. */
void rules_new(uint8_t start);
/* Sets up g.room. */
void rules_enter(void);
/* What rules_phase returns is a DID_*. */
uint8_t rules_phase(void);
/* The title: things 1 and 2 are the two words. rules_title_step moves them and
 * returns 1 when they moved. */
void rules_title(void);
uint8_t rules_title_step(void);

/* Unpacks a room to screen_bits and attrs. */
void room_unpack(uint8_t room);

/* From the caller: a pixel of a tongue changed, y from the top. */
void tongue_seen(uint8_t x, uint8_t y, uint8_t on);
/* The keys, KEY_*, and a byte of the original's memory, 0x6000 to 0xFFFF. */
uint8_t keys_read(void);
uint8_t orig8(uint16_t a);
#define orig16(a) ((uint16_t)orig8(a) | (uint16_t)orig8((a) + 1) << 8)

#ifdef RULES_HOST
void phase_seen(void);              /* the test looks at the state here */
#else
#define phase_seen()
#endif

#endif
