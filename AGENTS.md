# Kokotoni Wilf Enhancer

The Spectrum game Kokotoni Wilf (1984) as a NEX for the ZX Spectrum Next, written in
C for z88dk with zsdcc. `docs/map.md` describes the original and its rules. It uses the
framework at `lib/gitinit2gameshit` (the `sp_` functions).

## Where to read

- The framework's `README.md`, then `docs/tools.md` and `docs/getting-started.md`.
- One doc per library folder in the framework's `docs/`. Read a folder's doc
  before you call its functions: it gives each function's arguments, the MMU
  slots and registers it changes, the library functions it calls, and where it
  may be linked.

## How this project is built

- `Makefile` is the hand-written build. It includes `banks.mk`.
- `banks.mk` belongs to `sp.py`. Do not edit it; run `sp.py` to change it.
- `src/main.lst` lists the files compiled into main memory. Each bank has
  `src/<bank>/<bank>.lst`. Paths in a `.lst` are relative to the `.lst`.
  A line `@path.lst` takes in another list; `sp.py lib add` writes one for a
  library function with a list of its own (the framework's docs/tools.md).
- `make` builds `build/debug/KokotoniWilf.nex`. `make release` builds `build/release/KokotoniWilf.nex`,
  with zsdcc's slower, deeper register allocator search. Each type builds only
  what changed in its own folder: change type without `make clean`.

## Use sp.py, not hand edits

`sp.py` is `lib/gitinit2gameshit/tools/sp.py`. Run it from this directory.

- `sp.py bank add NAME NUMBER` makes a 16K bank and adds it to `banks.mk`.
  `sp.py bank add NAME PAGE --page` makes an 8K page instead.
- `sp.py bank list` shows main memory and the banks, with their files.
- `sp.py lib add FUNCTION BANK` adds a library function, and every library
  function it calls, to a list. `BANK` is a bank name, a bank number, a page
  name, or `main`. Read its warnings: they quote the doc rules about where the
  function may be linked.
- `sp.py core set VERSION` states the core version the project requires, for
  example 3.03.03. A framework folder that needs a newer core stops the build.
- `sp.py check` compiles every framework file.
- `sp.py size` lists the bytes that each bank and page uses and has free, after
  a build. With a bank or page name, or `main`, it lists what is in it.
- `sp.py trk compile SONG.spm --out FILE` compiles a song for the music player,
  the framework's `tracker` folder (`docs/tracker.md`).

Your own `.c` files go in the `.lst` of the bank, or of main memory, where they
belong. Code in a bank runs at 0xC000; call it from main memory with `sp_far16`
or `sp_far16_ptr`. Code in a page runs at 0xC000 too; call it with `sp_far8` or
`sp_far8_ptr` (see the framework's `docs/mem.md`).

## The original game

The program reads its graphics and data from the original files on the SD card.

**Nothing of the original goes into git, the NEX or a release zip**: no code, no
data, no picture made from it. `.gitignore` covers the original files and the
finished PNGs. Masks and palettes are tracked.

- `game.cfg` has the original files, their size and CRC32, the server, the
  start-up screen's text and colours, and the place of the loading screen.
  `tools/config.py` checks it and writes `src/config.h`.
- A `.z80` file is unpacked to RAM at start-up, from its `page` in `game.cfg` on.
  A place in it is a place in the unpacked memory, in every table, tool and call.
  `tools/originals.py` gives the tools those bytes.
- `src/spooge.h` has the memory plan, the results and the start-up.
- `src/disk/disk.h` is the interface for the game: load a group of pictures and
  its data, load a palette, find a picture, read any bytes of an original file.
- `gfx/pictures.json` has the tables of the pictures and the data.
  `tools/pack.py` writes `src/disk/pics.h` and `src/disk/regions.h` from it.
  `gfx/README.md` describes the tables, the masks and `tools/masks.py`.
- `spooge.mk` has the build rules for all of these. The `Makefile` includes it.

Do not edit `src/config.h`, `src/disk/pics.h` or `src/disk/regions.h`: `make`
writes them. A change to the tables can change the numbers in them.

The pages `boot` (40) and `disk` (41) run at 0xC000. Main memory calls them with
`sp_far8` and `sp_far8_ptr`, and a request or a file name for them is in main
memory. The start-up runs with interrupts off. `src/boot/net.lst` has the
network functions, and `make` leaves it out when no file has an `nbn_path`.

RAM from page 48 up is the game's. `gfx/pictures.json` gives out the pages that
the original's data and pictures use, and `game.cfg` those of a `.z80`.
`src/spooge.h` has the ones below.

## How the game works

| Path | What it is | Where |
|---|---|---|
| `src/main.c` | start, clock, keys, title, a game, the end | main memory |
| `src/sound.c` | the beeper of the original, on the DAC | main memory |
| `src/rules/state.c` | the state that the view and the tests read | main memory |
| `src/rules/rules.c`, `room.c` | the rules, and the rooms from the tape | bank 22 |
| `src/rules/paint.c` | the paintings of the rooms, to Layer 2 | bank 22 |
| `src/view/view.c` | sprites, the change of a room | bank 23 |
| `src/view/panel.c` | the panel and the last page | bank 23 |

`src/game.h` has the page plan and the interfaces between these.

### Rules

- `src/rules/rules.c` changes the state and never draws. It has no hardware in it, and
  compiles for the computer too, where `test/rules/run.sh` compares it with the original.
- What touches what depends on the pixels and the colours of the original's screen. So the
  rules keep that screen for themselves, in `bits` and `attrs`, with the monsters in it.
- A comment that starts with `Fault` marks a mistake of the original that is here on
  purpose. Do not correct it.
- `thing_t` and the first 20 bytes of `game_t` have their order in `test/next` too.

### Time

A pass of the original has three phases, and each lasts whole frames of a 48K Spectrum.
`rules_phase` runs one and works out in `phase_frames` how long it took the original.
`docs/map.md` has the T-states. `main.c` shows the picture for that time, whatever the
video rate is. A new room comes at once, and the original draws it for 16 frames.

After a phase, `view_frame` takes each sprite a part of the way to its place in the rules,
in sixteenths of a pixel, on every video frame.

### Picture

Layer 2 has two buffers, at pages 18 and 32, each with a palette of its own. A room is
painted in the hidden one, then they change places. The panel is in both. In a room with
tongues, the hidden buffer has the room without them, and `tongue_seen` takes the pixels
back from there.

Palette indexes 0 to 223 are the room's, and each room has its own colours. 224 to 255 are
the panel's. The sprites have the palette `cast`, with 200 to 207 for the title's words.

The pattern RAM has Wilf at 0 to 11, the pieces and the gate at 12 to 19, and from 20 on
the pictures that the monsters of the room have shown.

### Sound

A sound is a number in a queue. The interrupt makes a level for each video line from the
speaker's on and off times, and writes them into the copper's list. The copper moves one to
NextReg 0x2D on each line. The copper is for this only.

### Paging

The banks map pages at MMU1 for what they write, and at MMU2 and MMU3 for what they read.
MMU2 hides the NextZXOS system variables, so all loads from the card are before the first
call of a bank. The interrupt handler uses none of these.

### Pictures

- `tools/map/items.py` writes `tools/map/map.json`, and `tools/map/tables.py` writes
  `gfx/pictures.json`. `tools/map/check.py` checks the map with the tape.
- `tools/art/all.sh` paints everything from the original's pixels and packs it. Correct a
  colour in the programs, not in a PNG. `tools/art/places.py` says what is in each room,
  `paint.py` has the materials.
- A room's painting is stored as a mask in `data/rooms.bin`: the palette index XOR 0xFF
  where the original has a set pixel. `make` puts the file into the NEX, before the data of
  SPO/OGE.
- `src/view/items.h`, `src/view/inks.h` and `src/rules/packed.h` are written by these tools.
