#!/usr/bin/env python3
"""sheet.py OUT.png ROOM ...: rooms in one picture, two times larger."""
import os, sys
from PIL import Image
from tape import TOP
n = sys.argv[2:]
out = Image.new('RGB', (3 * 516, (len(n) + 2) // 3 * 260), (90, 90, 90))
for i, r in enumerate(n):
    out.paste(Image.open(os.path.join(TOP, 'art', 'room', '%02d.png' % int(r))).convert('RGB').resize((512, 256), 0), (i % 3 * 516, i // 3 * 260))
out.save(sys.argv[1])
