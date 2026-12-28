/* What the program is made of: the memory plan, the clock, the sound and the
 * picture. rules/rules.h has the rules. */
#ifndef GAME_H
#define GAME_H

#include <stdint.h>
#include "spooge.h"
#include "rules/rules.h"

/* --- Memory: 8K pages. SPO/OGE's own are in spooge.h ----------------------
 *
 * 18 to 23    Layer 2, buffer 0
 * 32 to 37    Layer 2, buffer 1
 * 44, 45      the bank `rules`
 * 46, 47      the bank `view`
 * 48 to 52    the original's memory from 0x6000 (gfx/pictures.json)
 * 53 to 57    the finished pictures (gfx/pictures.json)
 * 60 to 91    data/rooms.bin: the packed paintings of the rooms
 */
#define PAGE_L2_0     SPO_PAGE_L2
#define PAGE_L2_1     32
#define PAGE_ORIG     48
#define PAGE_PACKED   60
#define BANK_RULES    22
#define BANK_VIEW     23

/* The first page of a buffer of Layer 2. Buffer 1 has the second palette. */
#define L2_PAGE(n)    ((n) ? PAGE_L2_1 : PAGE_L2_0)

/* Where the banks map pages for a moment. The code of both banks is at 0xC000,
 * main memory at 0x8000. No interrupt handler uses these. */
#define WIN_TO        ((uint8_t *)0x2000)   /* MMU1 */
#define WIN_FROM      ((uint8_t *)0x4000)   /* MMU2 */
#define WIN_ORIG      ((uint8_t *)0x6000)   /* MMU3 */

/* --- Main memory: main.c ------------------------------------------------- */

extern uint8_t shown;           /* the buffer of Layer 2 that shows */

/* --- Sound: sound.c ------------------------------------------------------ */

void sound_start(void);
void sound_frame(void);         /* in the interrupt */
void sound_tone(uint8_t count); /* the original's falling tone */
void sound_click(void);         /* a wing beat */
uint8_t sound_busy(void);
void sound_off(void);

/* --- The room's painting: bank rules, rules/paint.c ---------------------- */

/* Paints g.room in a buffer, and writes its colours to that buffer's palette. */
void *room_paint(uint8_t buffer);
void *plate_paint(uint8_t buffer);

/* --- The picture: bank view ---------------------------------------------- */

void *view_start(void);         /* once, after the load */
void *view_enter(void);         /* shows the hidden buffer, with new things */
void *view_phase(void);         /* the things have new places */
void *view_frame(void);         /* one video frame: moves the sprites */
void *view_hurt(uint8_t n);     /* Wilf dies: frame n of it */
void *view_travel(uint8_t n);   /* Wilf goes through a gate */
void *view_word_colour(void);
void *panel_title(void);        /* the plate and the name on it */
void *panel_game(void);         /* all of the panel */
void *panel_items(void);
void *panel_time(void);
void *panel_lives(void);
void *front_page(void);         /* the last page: black */
void *front_letter(void);       /* the next letter of it. 0: there is no more */

#endif
