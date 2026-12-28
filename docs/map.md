# The original on its tape

Kokotoni Wilf (Elite, 1984) is a 48K game. `KOKOTONI.TAP` has 48488 bytes. `tools/map/map.json` has every item with its place in the file, and `tools/map/check.py` decodes them all.

An offset in the file is 7052 + (address - 0x5E25).

## The tape

| Offset | What it is | In memory |
|---|---|---|
| 21 | a BASIC program: colours, `CLEAR 24100`, two loads, `USR 41200` | |
| 115 | the loading screen, 6912 bytes | 0x4000 |
| 7052 | the game, 41435 bytes. Nothing in it is packed or moved | 0x5E25 |

The game starts at 0xA0F0.

## Rooms

The world has 66 rooms in 6 times. A room is 32 x 16 cells, the upper two thirds of the screen. Its data is stored from high addresses to low. Room 1 starts at 0xE7FD with its length, 2 bytes with the low one first, going down. Rows of cells follow, 3 bytes each, also going down:

1. the colours of the cells, as an attribute. Bit 7 is bit 9 of the picture's number.
2. how many cells. Bit 7 is bit 8 of the picture's number.
3. the low byte of the picture's number.

Picture n is 8 bytes at 0xE7FE + 8n.

The room to the left of room r is r + 1, the one to the right is r - 1, below is r + 4, above is r - 4. A chain around each time stops the player.

| Time | Rooms | Pieces | Items when it is empty | Its gate | Where the gate goes |
|---|---|---|---|---|---|
| 1000000 BC | 1 to 12 | 12 | 12 | 3 | 13 |
| AD 1066 | 13 to 20 | 8 | 20 | 20 | 21 |
| AD 1467 | 21 to 28 | 8 | 28 | 24 | 31 |
| AD 1784 | 31, 32, 35 to 44 | 12 | 40 | 36 | 45 |
| AD 1984 | 45 to 52 | 8 | 48 | 47 | 53 |
| AD 2001 | 53 to 66 | 14 | 62 | 57 | the end |

Rooms 29, 30, 33 and 34 have data and nothing leads to them.

## Items

0x6208 has 4 bytes for each room: row and column of its piece of the amulet, a mark that the game sets when it is taken, and 1 when the room has the gate. An item is a star of 8 rows. The code at 0xA6BA has the rows as constants. The cell of an item is bright, and the cell of a gate also flashes. A gate shows in the place of the room's item when every piece of the time is taken.

## Wilf

Pictures are 16 x 16 and plain, 32 bytes each. 0x8948, 0x8968 and 0x8988 fly to the right, 0x89A8 to 0x89E8 to the left. 0x8A08 to 0x8A68 walk to the right, 0x8A68 to 0x8AA8 to the left. Three pictures make each set.

A place is x from the left and y of the top row, with y 175 for the first row of the play area.

### One pass

The original draws Wilf three times in a pass, and waits for the frame interrupt before each. So a pass has three phases. In each, Wilf reads the keys and moves by one pixel.

1. Wilf and the monsters are drawn. Then the push, then the keys.
2. Wilf is drawn. Then the push, the tongues, the flags, the wings. The monsters take a step, then the keys.
3. Wilf is drawn. Then the push, death or item. The monsters take a step, then the keys.

The first picture in a room has no wait and no touch.

### Keys

Left: Z, M, 5, Q, 6. Right: X, SYMBOL SHIFT, 8, W, 7. Up: 1 or 0. A Kempston stick works only when its fire button started the game. Left goes before right. With no key for up, Wilf goes down.

### Flags

Four flags say that the way is not free: right, left, down (he stands) and up.

- Left clears the right flag, right the left one, up the down one, and no key the up one. The move happens when its own flag is clear.
- After phase 2, the picture of the screen clears them. Right: the pixel at x + 13, y - 8 is free. Left: x + 2, y - 8. Up: the byte at x + 8, y + 1 is 0. Down: the byte at x + 8, y - 17 is 0.

### What he touches

Each set pixel of Wilf over a set pixel of the screen counts, for each byte of his picture, from the top row and from the left.

- The cell is bright: an item or a gate.
- Its ink is 3, 5 or 6: he dies.
- Its ink is 7: nothing.
- Any other ink is a wall. The rightmost common pixel of the byte is the hit. The last hit counts.

After a hit there is a tone of 40 and a push of one pixel each way. When x + 8 is less than the hit's x he goes left and cannot go right, else the other way. When y - 8 is less than the hit's y he goes down and cannot go up, else up, and he stands.

### Edges

| Way | When | New place |
|---|---|---|
| left | x is below 2 | x 236, or 235 after a push |
| right | x would be 239 with a key, 240 after a push | x 8 |
| down | y would be below 64 | y 172 |
| up | y would be 174 | y 71 |

### Wings

In the air, the picture goes on once a pass, with a click at each third one. In a new game, the first 7 passes do not count. On the ground, the picture goes on with each step.

### Death

19 tones of 100. Wilf goes back to where he came into the room, and the room starts again. A game has 6 lives, and no way to get more.

## Monsters

0x8BD8 has the monsters of each room, 8 bytes each: x, y, width in bytes, height, look and path. `FF FF` ends a room. The list of room r comes after the r-th `FF FF`. A room has at most 5.

A **look** is a list of 3 bytes: the address of a picture, and its time. A picture address of 0 starts it again. A **path** is a list of 5 bytes: time, step along x, step along y, and the address of a look or 0. A time of 0 starts it again. The pointers are one entry before the first one. An entry lasts one step more than its time.

A step of 0x80 is none. From 0 to 0x7F, it is 3 less than the number, to the left or down. From 0x81, it is the number + 4, to the right or up.

The inks are 5, 6, 6, 3 and 6. In rooms 6, 13, 22 and 27 the first is 3, and in room 27 the second is too.

A monster puts its ink in the cells that it covers. **Fault**: the cells that it leaves get ink 7, so a wall that a monster crossed is not a wall any more.

## Tongues

Rooms 2 and 5 have two lines that grow by one step a pass and then shrink. They have ink 6, so they are deadly.

| Room | From | They grow | Steps |
|---|---|---|---|
| 2 | 50, 126 and 214, 117 | towards each other, 2 pixels high | 75 |
| 5 | 30, 65 and 170, 65 | up, 2 pixels wide | 72 |

The cell in front of each line gets white ink on blue. **Fault**: the first of those cells in a room is where the last tongue was, in another room.

## Title and end

The title shows room 2 without its monsters. The two tongues pull the words of the name (0x7274 and 0x72B5) out of the dinosaurs' mouths and back. The words go through all inks. Each step has a tone of 100.

Any key starts. With 2 or 3, the game starts at the second or third time, with the pieces of the times before it. That game has no last page: after its end, the title comes.

The last page has the text at 0x762A, letter by letter, and then the text at 0xAEFF. A key goes back to the title.

## Panel

0x7334 has 56 letters of 8 x 8, codes 0x1F to 0x56. The numbers are in the font of the ROM.

## Sound

There are two sounds, both on the beeper.

- **A tone** has a count. For k from the count to 1, the speaker is on and then off for 24k + 99 T-states each. The code has a second argument that does nothing.
- **A click** sends bit 7 of the first 128 bytes of the ROM, about 200 T-states each.

| When | Counts |
|---|---|
| a new room | 100, 30, 75 |
| a wall | 40 |
| an item | 50 |
| death | 100, 19 times |
| through a gate | 130, 28 times, with a new border colour after each 7 |
| each step of the title | 100 |

The game stops for each sound.

## Time

A phase lasts from one wait to the next, in whole frames of 69888 T-states. The work in it, in T-states:

| Phase | Base | Each monster | x & 7 now, before | Each touched cell |
|---|---|---|---|---|
| 1 | 68615 | below | 2146, 1938 | 1903 |
| 2 | 73195 | 4713 | 1916, 1769 | 1942 |
| 3 | 72003 | 4672 | 1790, 1692 | 1910 |

In phase 1, a monster of `size` bytes takes 4555 + 733 size + 748 for each row + 199 for each cell that it colours + size (73 for each pixel of its old shift + 75 of the new one). A look step takes 900, a path step 500, a click 26987, a step of the tongues 5884. A tone of n takes 24n(n + 1) + 198n.

A pass takes 7 or 8 frames with 3 monsters. A new room takes about 26 frames, 9 of them for its tones.

## What is in no item

Nothing reads these bytes.

| Address | What it is |
|---|---|
| 0x5E25 to 0x5FDB | the rest of a BASIC line and of variables |
| 0x61A1, 0x6310, 0x72D5, 0x79E0, 0x8388, 0x8AE8, 0xFBF3 | free space |
| 0x636C to 0x6D0F | an older player for beeper music, with its lists |
| 0x6D3F, 0x713E, 0x7257, 0xAB3F | the rests of older code |
| 0x74F4, 0x75DC, 0x778E, 0x77CA | parts of older texts, buffers and records |
| 0x7E20, 0x7ED0, 0x7F00, 0x80C0, 0x8528, 0x88C8 | pictures that no look has |
| 0x929E, 0x9410, 0x9458, 0x9524, 0x959F, 0x95CF, 0x9626, 0x9C0A, 0x9CF5, 0xA06F | parts of older lists |
| 0xAF4A | parts of an older room |
| 0xFA0E, 0xFCC8, 0xFFF3 | cells that no room has, and free space |
