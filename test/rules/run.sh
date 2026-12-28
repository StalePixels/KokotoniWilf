#!/bin/bash
# run.sh [PICTURES]: the rules of the program beside the original, in a
# simulated 48K Spectrum, for walks through every room, every item and every
# gate. Each picture has the same places, flags, pixels and colours in both.
# WILF_ROM is the 16K ROM of a 48K Spectrum.
cd "$(dirname "$0")/../.." || exit 1
: "${WILF_ROM:?set WILF_ROM to the ROM of a 48K Spectrum}"
n=${1:-700} out=build/test/rules
mkdir -p $out
cc -O2 -DRULES_HOST -Isrc -o $out/compare test/rules/compare.c src/rules/rules.c src/rules/room.c src/rules/state.c || exit 1
python3 - "$n" > $out/cases <<'P'
import sys
n = int(sys.argv[1])
tape = open('original/KOKOTONI.TAP', 'rb').read()
print(3, 0, 0, 0, n, 0)
print(4, 0, 0, 0, n, 4)
print(5, 0, 0, 0, n, 8)
for r in [r for r in range(1, 67) if r not in (29, 30, 33, 34)]:
    print(r, r, 120, 120, n, 1)
    print(r + 100, r, 200, 160, n, 1)
    row, col = tape[7052 + 0x6208 - 0x5E25 + (r - 1) * 4:][:2]
    x, y = max(12, min(236, col * 8 - 4)), min(172, max(66, 179 - row * 8))
    print(r + 300, r, x, y, 200, 1)
    print(r + 400, r, x, y, 200, 3)
P
for p in 0 1 2 3 4; do
    $out/compare "$WILF_ROM" original/KOKOTONI.TAP $(awk "NR % 5 == $p" $out/cases) > $out/log$p &
done
wait
same=$(cat $out/log[0-4] | grep -c ': same') all=$(wc -l < $out/cases)
echo "$same of $((all)) the same"
cat $out/log[0-4] | grep -v ': same'
[ "$same" -eq "$((all))" ]
