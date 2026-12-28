#!/usr/bin/env python3
"""Paints the loading screen over the original's, to art/loading/screen.png."""
import os
import numpy as np
from PIL import Image
import paint as p
from tape import TOP

p.size(192)
from paint import XX, YY  # noqa: E402

with open(os.path.join(TOP, 'original', 'KOKOTONI.TAP'), 'rb') as f:
    f.seek(115)
    SCR = np.frombuffer(f.read(6912), np.uint8)


def screen():
    rows = [(y & 0xC0) << 5 | (y & 7) << 8 | (y & 0x38) << 2 for y in range(192)]
    bits = np.unpackbits(np.stack([SCR[r:r + 32] for r in rows]), axis=1).astype(bool)
    a = np.kron(SCR[6144:].reshape(24, 32), np.ones((8, 8), np.uint8))
    return np.where(bits, a & 7, a >> 3 & 7)


def full(m):
    return p.shrink(p.shrink(p.grow(p.grow(m)))) | m


c = screen()
black, blue, red, magenta, green, cyan, yellow, white = [c == n for n in range(8)]
title = (YY >= 8) & (YY < 24) & (XX >= 40) & (XX < 200)
scroll = (YY < 66) & (XX >= 200)
far = black & ~title & ~scroll & (YY < 100)
lake = YY >= 160

img = p.bands('012 013 113 213 214 314 324 424 434 534 643 753', 0, 96, 0.05, 3)
img = p.clouds(img, 5, 26, 60, '214 324 425 536', 5)
hills = full(far | red) & (YY > 40) & ~scroll
top = p.below_top(hills)
who, edge, px, py = p.facets(4, 14, 11)
t = 0.5 + p.light(hills, 12, 3) * 0.45 + (who - 0.5) * 0.2 - (px + py) * 0.2
img = np.where(hills, p.tone('cave', t), img)
img = np.where(hills & (top < 3 + p.mix(XX // 3, 0) * 4), p.tone('bone', 0.75 + p.light(hills, 12, 3) * 0.3), img)
img = np.where(hills & cyan, p.ramp('324')[0], img)
glow = np.clip(1 - np.hypot(XX - 116, (YY - 44) * 0.8) / 34, 0, 1)
img = np.where((glow > 0.35) & ~hills & (YY < 60), p.ramp('522 632 742')[np.clip((glow * 4 - 1.4).astype(int), 0, 2)], img)
img = np.where(red & ~scroll & (YY > 24), p.tone('flame', 1 - np.clip((YY - 30) / 60.0, 0, 0.9)), img)

land = YY >= 90
grass = land & ~lake & ~full(far)
img = np.where(grass, p.tone('grass', 0.72 - (YY - 88) / 130.0 + (p.swell(2, 30, 5) - 0.5) * 0.3), img)
gx, gy = XX // 11, YY // 7
tuft = (XX - gx * 11 - (p.mix(gx, gy, 5) * 8).astype(int) == 0) & (YY % 7 > 3)
img = np.where(grass & tuft & (p.mix(gx, gy, 6) > 0.3), p.tone('grass', 0.9 - (YY - 88) / 150.0), img)
img = np.where(land & ~lake & black & (YY > 96), p.ramp('010')[0], img)
path = lake
img = np.where(path, p.tone('slate', 0.5 + (p.swell(8, 22, 4) - 0.5) * 0.3), img)
img = np.where(path & white, p.tone('sand', 0.72 + (p.swell(9, 14, 3) - 0.5) * 0.3 - (YY % 8 == 7) * 0.2), img)
img = np.where(path & green, p.tone('grass', 0.55 + (p.swell(2, 9, 3) - 0.5) * 0.4), img)

beast = full(magenta)
skin = p.body(beast, 'tan', 0.52, 0.5, 1, 14, 0.12)
img = np.where(beast & land, skin, img)
img = np.where(beast & ~magenta & land, p.ramp('210')[0], img)
bird = full(blue & ~scroll)
img = np.where(bird, p.body(bird, 'blue brick', 0.55, 0.5), img)

r = p.RAMPS['gold']
plate = title
img = np.where(plate, r[np.clip(6 - (YY - 8) // 4, 2, 6)], img)
img = np.where(title & black, p.ramp('101')[0], img)
img = np.where(plate & ((YY == 8) | (YY == 23) | (XX == 40) | (XX == 199)), p.ramp('210')[0], img)
lines = scroll & black & (YY >= 8) & (YY < 65) & ~((YY > 58) & (XX > 234))
left = np.where(lines.any(1), lines.argmax(1), 999)[:, None]
right = np.where(lines.any(1), 255 - lines[:, ::-1].argmax(1), -1)[:, None]
paper = (XX >= left) & (XX <= right)
img = np.where(paper, p.tone('sand', 0.9 - (YY - 8) * 0.004 - np.clip(XX - 240, 0, 14) * 0.012 + (p.swell(4, 12, 9) - 0.5) * 0.14), img)
img = np.where(lines, p.ramp('210')[0], img)

logo = (YY >= 128) & (XX >= 164) & (XX < 244) & (YY < 168)
name = logo & white
img = np.where(name, p.tone('steel', 0.98 - (YY - 130) / 44.0), img)
rim = p.grow(name) & ~name & logo
img = np.where(rim, p.ramp('001')[0], img)

used = np.unique(img)
print(len(used), 'colours')
free = [k for k in range(256) if k != 227]
index = dict(zip(used.tolist(), free))
out = np.zeros(img.shape, np.uint8)
colours = np.zeros((256, 3), np.uint8)
for v, k in index.items():
    out[img == v] = k
    colours[k] = [(v >> s & 7) * 255 // 7 for s in (6, 3, 0)]
colours[227] = (255, 0, 255)
im = Image.fromarray(out, 'P')
im.putpalette(colours.tobytes())
os.makedirs(os.path.join(TOP, 'art', 'loading'), exist_ok=True)
im.save(os.path.join(TOP, 'art', 'loading', 'screen.png'))
