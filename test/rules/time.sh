#!/bin/bash
# time.sh: how many frames each phase takes, beside the original, in the rooms
# with the most different things. Needs what run.sh needs, after run.sh.
cd "$(dirname "$0")/../.." || exit 1
: "${WILF_ROM:?set WILF_ROM to the ROM of a 48K Spectrum}"
for r in 1 3 5 6 13 15 19 24 36 38 44 47 48 50 54 60 66; do echo "$r $r 120 120 300 1"; done |
    xargs build/test/rules/compare "$WILF_ROM" original/KOKOTONI.TAP -t > build/test/rules/time
python3 test/rules/time.py build/test/rules/time
