# Tests

They need the tape at `original/KOKOTONI.TAP`. The output goes to `build/test/`. A test stops and names the variable that is missing. No test plays a sound.

| Variable | What it is |
|---|---|
| `WILF_ROM` | the 16K ROM of a 48K Spectrum, for `rules/run.sh` |
| `PINESY_HARNESS` | the folder of pinesy-harness, for `next/` |
| `PINESY_HARNESS_IMAGES` | a folder for copies of the SD card, for `next/` |
| `BUILD_TYPE` | `debug` or `release`. It is `debug` when it is not set |

| Test | What it checks |
|---|---|
| `rules/run.sh` | `src/rules/`, compiled for this computer, beside the original in a simulated Spectrum: walks through every room, every item and every gate. Places, flags, pixels and colours must be the same in each picture |
| `rules/time.sh` | how many frames each phase takes, beside the original |
| `next/lockstep.py` | the rules as the Next runs them beside those on this computer |
| `next/pictures.py` | Layer 2 beside the paintings in `art/room/`, for the rooms that you name |
| `next/whole.py` | the program as a player gets it: the last piece, a gate, six deaths, the last page, a missing tape, the download |
| `next/sound.py` | how long the speaker is on in the tones of a new room, from the levels in memory |
| `next/smooth.py` | video frames without a new picture, and the time that a phase takes on the Next, in the rooms with the most to do |
| `leaks.py` | looks for texts and pictures of the original in the NEX and in the files that git takes |

`tools/map/check.py` checks the map of the tape, and `tools/masks.py check` the masks.

## A run by hand

`next/next.sh NAME SECONDS LUA [LINE ...]` starts the program on a copy of the SD card and runs the Lua code at each frame. `next/next.lua` says what the code can use. The extra lines go in the scenario, such as `key 15 0` and `snap 20`.
