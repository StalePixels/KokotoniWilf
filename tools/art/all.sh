#!/bin/sh
# Paints every picture from the original in original/, and makes the masks, the
# palettes and data/rooms.bin. It needs Pillow, NumPy and Docker.
set -e
cd "$(dirname "$0")/../.."
python3 tools/map/items.py
python3 tools/map/tables.py
python3 tools/art/loading.py
python3 tools/art/cast.py
python3 tools/art/rooms.py
tools/masks.py palette loading art/loading/screen.png
tools/masks.py palette cast art/wilf/8948.png
tools/masks.py palette panel art/panel/letters.png
tools/masks.py make
python3 tools/art/pack.py
