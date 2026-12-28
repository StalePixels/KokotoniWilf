# Kokotoni Wilf Enhancer

A mod for the ZX Spectrum Next of the Spectrum game Kokotoni Wilf, by Elite, with 256-colour pictures. The game plays as the original does, in the same 62 rooms. Wilf and the monsters are hardware sprites, and they move on every video frame. Its start-up is that of [SPO/OGE](https://github.com/StalePixels/SPOOGE).

<img src="docs/screenshots/title.png" width="256" height="192" alt="Two dinosaurs pull out the words Kokotoni Wilf"> <img src="docs/screenshots/castle.png" width="256" height="192" alt="Wilf flies by a castle with a cannon and an archer"> <img src="docs/screenshots/witch.png" width="256" height="192" alt="Wilf flies over a witch on a fire, at night">

## Get the game

The game is on SPUN, the Next's package manager: [Kokotoni Wilf Enhancer](https://spun.nextbestnetwork.com/catalogue/v5z0ls). On a Next with SPUN:

```
.spun get v5z0ls
```

Or download the [zip](https://spun.nextbestnetwork.com/catalogue/v5z0ls/download) and copy its files to a folder on the SD card. The game's page is [www.stalepixels.com/dev/spooge/kokotoni_wilf](https://www.stalepixels.com/dev/spooge/kokotoni_wilf/).

The dragons' amulet is in pieces, and the pieces are spread over six times, from a million years BC to 2001. Fly through each time and take every piece. Then a gate opens to the next time.

## Play

You need a ZX Spectrum Next and the tape file `KOKOTONI.TAP`, 48488 bytes.

1. Put `KokotoniWilf.nex` in a folder on the SD card, with `KOKOTONI.TAP` beside it.
2. Open the NEX in the NextZXOS Browser.

Without the tape file, the program downloads it through the Next's WiFi and saves it beside the NEX. It checks the size and the CRC32 of the file at each start, and never writes over a file that is on the card.

| | Keys | Joystick |
|---|---|---|
| Fly up | 1 or 0 | fire |
| Left | Z, M, Q, 5 or 6 | left |
| Right | X, W, 7, 8 or SYMBOL SHIFT | right |

- Any key starts a game. Hold 2 to start in AD 1066, or 3 to start in AD 1467. Such a game has no ending.
- Wilf comes down when you do not fly. The ground and the walls are safe.
- Monsters are deadly. So are plants, spikes and many other things that look sharp or alive.
- The flashing gate is in a room of its own in each time. It opens when you have every piece of that time.
- You have six Wilfs. A lost one starts again where he came into the room.

The joystick must be set to Kempston or MD in the Next's settings.

## Build

You need Docker, with the image `z88dk/z88dk:latest`, git and Python 3.9 or later. After a clone, get the framework:

```
git submodule update --init
```

`make` builds `build/debug/KokotoniWilf.nex` and `make release` builds `build/release/KokotoniWilf.nex`. The build does not need the tape.

[docs/map.md](docs/map.md) describes the original. [AGENTS.md](AGENTS.md) describes the program, and [test/README.md](test/README.md) the tests.

## The original

Kokotoni Wilf was published by Elite in 1984. It belongs to its owners, and nothing of it is in this repository or in the NEX.

## Licence

The framework in the program, Git Init to Games Hit, is Copyright (c) 2026 Xalior/Stale Pixels, under the [MIT licence](https://github.com/StalePixels/gitinit2gameshit/blob/main/LICENSE).
