#!/usr/bin/env python3
"""leaks.py: looks for the original in the NEX and in the files that git takes:
its texts, and 16 bytes in a row of its pictures, rooms, tables and code."""
import glob
import os
import subprocess
import sys

TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tape = open(os.path.join(TOP, 'original', 'KOKOTONI.TAP'), 'rb').read()
rows = {}
for at in range(115, len(tape) - 16):
    r = tape[at:at + 16]
    if len(set(r)) > 5:
        rows[r] = at
files = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard'], cwd=TOP, capture_output=True, text=True).stdout.split('\n')
files = [f for f in files if f and os.path.isfile(os.path.join(TOP, f))] + [os.path.relpath(f, TOP) for f in glob.glob(TOP + '/build/release/*.nex')]
bad = 0
for f in files:
    b = open(os.path.join(TOP, f), 'rb').read()
    for at in range(len(b) - 16):
        if b[at:at + 16] in rows:
            print('%s, offset %d: bytes of the tape from %d' % (f, at, rows[b[at:at + 16]]))
            bad += 1
            break
print('%d files, %d with bytes of the tape' % (len(files), bad))
sys.exit(bad != 0)
