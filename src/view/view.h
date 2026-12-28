/* Inside the bank `view`. */
#ifndef VIEW_H
#define VIEW_H

#include "game.h"

extern uint16_t letters_at;     /* the panel's letters, in WIN_FROM */
extern uint8_t letters_page;

void panel_start(void);

#endif
