/* The state of the game. It is in main memory, for the view and the tests. */
#include "rules/rules.h"

game_t  g;
thing_t things[MONSTERS + 1];
mover_t movers[MONSTERS];
spit_t  spit;
noise_t noise;
uint8_t phase_frames;
