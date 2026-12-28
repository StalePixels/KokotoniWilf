#!/usr/bin/env python3
"""Paints Wilf and the monsters, to art/wilf and art/monster, and the letters of
the panel, to art/panel. The pictures are those of gfx/pictures.json."""
import json
import os
import numpy as np
from PIL import Image
import paint as p
from tape import TOP, bitmap

CLEAR = 227
TABLE = json.load(open(os.path.join(TOP, 'gfx', 'pictures.json')))

# the first address, the ramp, and for people the ramps of head, chest and legs
KINDS = [
    (0x7D00, 'cloud'), (0x7D20, 'tan'), (0x7DE0, 'purple'), (0x7E60, 'red'), (0x7EE0, 'bat'), (0x7F50, 'flame'),
    (0x7F90, 'leaf'), (0x7FD0, 'white'), (0x7FF0, 'autumn'), (0x8080, 'pink'), (0x8120, 'grey'), (0x8160, 'steel'),
    (0x8170, 'grey'), (0x8178, ('skin', 'leaf', 'oak')), (0x81B8, 'straw'), (0x81C8, 'steel'), (0x8228, 'moss'),
    (0x8268, ('skin', 'oak', 'oak')), (0x8308, 'paint red'), (0x8348, 'grey'), (0x8368, 'grey'), (0x8398, 'paint red'),
    (0x83F6, ('skin', 'white', 'blue brick')), (0x8488, ('skin', 'paint red', 'slate')), (0x84B8, ('skin', 'cyan', 'white')),
    (0x8518, 'white'), (0x8538, 'paint red'), (0x85F8, ('skin', 'magenta glass', 'slate')), (0x86B8, 'gold'),
    (0x8718, 'moss'), (0x8758, 'cyan'), (0x8778, 'steel'), (0x8798, 'autumn'), (0x87B8, 'white'),
    (0x8838, 'grey'), (0x8AC8, 'grey'),
]
p.RAMPS['cloud'] = p.ramp('113 124 235 346 457 567 677 777')
p.RAMPS['bat'] = p.ramp('102 203 304 405 516 627 737')
p.RAMPS['wing'] = p.ramp('246 357 467 577 677 777')
p.RAMPS['gate'] = p.ramp('102 013 124 236 357 577 777')
INK = p.ramp('000')[0]


def fit(m):
    """light() on a small picture with room around it."""
    big = np.pad(m, 4)
    return p.light(big, 5, 1)[4:-4, 4:-4]


def tones(name, t):
    return p.tone(name, np.clip(t, 0.12, 0.99))


def outline(m, c):
    """Dark in the free pixels beside the thing, so that it stands out."""
    near = np.pad(m, 1)
    near = p.grow(near, False)[1:-1, 1:-1]
    out = np.where(m, c, -1)
    return np.where(near & ~m, INK, out)


def monster(address, m):
    kind = [k for a, k in KINDS if a <= address][-1]
    h = m.shape[0]
    y = np.arange(h)[:, None] * np.ones((1, m.shape[1]), int)
    lit = fit(m)
    if isinstance(kind, tuple):
        rows = np.flatnonzero(m.any(1))
        at = (y - rows[0]) / float(max(1, rows[-1] - rows[0] + 1))
        c = np.where(at < 0.3, tones(kind[0], 0.66 + lit * 0.3),
                     np.where(at < 0.63, tones(kind[1], 0.6 + lit * 0.4), tones(kind[2], 0.55 + lit * 0.4)))
        hair = (at < 0.09)
        c = np.where(hair, p.ramp('320')[0], c)
    elif kind == 'flame':
        c = p.tone('flame', np.clip(0.2 + y / float(h) * 0.8 + lit * 0.2, 0.05, 0.99))
    else:
        c = tones(kind, 0.6 + lit * 0.42)
    if 0x7D20 <= address < 0x7DE0:              # joins a body in the room
        return np.where(m, c, -1)
    return outline(m, c)


def wilf(address, m):
    left = address in range(0x89A8, 0x8A00) or address >= 0x8A68
    if left:
        m = m[:, ::-1]
    air = address < 0x8A00
    c = np.full(m.shape, -1)
    for y in range(16):
        xs = np.flatnonzero(m[y])
        if not len(xs):
            continue
        r = xs[-1]
        for x in xs:
            legs = y >= (10 if air else 11)
            back = r - x
            wing = back > 3 and not legs or (legs and not air and y < 13 and back > 5)
            if air and legs and x < 5 and y < 13:
                wing = True
            if wing:
                v = p.RAMPS['wing'][min(5, max(0, 5 - (y // 3) + (back % 3 == 0) - (x % 3 == 1)))]
            elif y == 0:
                v = p.ramp('420')[0]
            elif y < 4:
                v = p.ramp('753' if back < 2 else '532' if y > 1 else '420')[0]
            elif legs:
                v = p.ramp('310')[0] if y >= 14 else p.ramp('026' if back < 2 else '014')[0]
            else:
                v = p.ramp('700' if back < 2 else '500' if back < 3 else '300')[0]
                if y in (6, 7) and back == 1:
                    v = p.ramp('753')[0]
            c[y, x] = v
    out = outline(m, c)
    return out[:, ::-1] if left else out


def letters(m):
    """The images of the panel's font, one under the other: 0x1F to 0x56."""
    c = np.full(m.shape, -1)
    for n in range(m.shape[0] // 8):
        code, at = 0x1F + n, slice(n * 8, n * 8 + 8)
        g = m[at]
        y = np.arange(8)[:, None] * np.ones((1, 8), int)
        if 0x3C <= code <= 0x54:            # the name, 3 letters rows high
            row = 0 if code < 0x45 else 1 if code < 0x4E else 2
            v = p.ramp('773 762 752 741 731 630 520 410 310')[np.clip((y + row * 8) * 9 // 24, 0, 8)]
        elif 0x36 <= code <= 0x3B:
            v = p.ramp('575 474 363 252')[y // 2]
        elif code == 0x55:
            v = p.ramp('577 357 246 135')[y // 2]
        elif code in (0x22, 0x23, 0x2A, 0x2B, 0x1F):
            v = np.full((8, 8), -1)
        else:
            v = p.ramp('777 677 566 455')[y // 2]
        c[at] = np.where(g, v, -1)
    return c


def items():
    """8 patterns of 16 x 16: a piece of the amulet as it turns, then the gate."""
    out, (y, x) = [], np.mgrid[0:16, 0:16] - 7.5
    far, angle = np.hypot(x, y), np.arctan2(y, x)
    for k in range(4):
        six = far * (1 + 0.42 * np.abs(np.sin(angle * 3)))
        shine = np.cos(angle + k * np.pi / 2) * 0.3
        c = p.tone('gold', np.clip(0.98 - far * 0.09 + shine, 0.2, 0.99))
        c = np.where(far < 1.5, p.ramp('733 755 733 511')[k], c)
        c = np.where(six < 5.6, c, -1)
        ray = ((np.abs(x) < 0.6) | (np.abs(y) < 0.6)) & (far > 5) & (far < 5.6 + (k & 1) * 2)
        out.append(np.where(ray & (c < 0), p.ramp('773')[0], outline(c >= 0, c)))
    for k in range(4):
        turn = np.sin(angle * 2 + far * 1.1 - k * np.pi / 2)
        c = p.tone('gate', np.clip(0.55 + turn * 0.42 - np.maximum(far - 5, 0) * 0.12, 0, 0.99))
        out.append(np.where(far < 7.6 + 0.5 * np.sin(angle * 5 + k), c, -1))
    return out


def plate():
    """The panel, 256 x 64: a plate with a rim, and black below."""
    y, x = np.mgrid[0:64, 0:256]
    left, right, top, end = x, 255 - x, y, 47 - y
    near = np.minimum(np.minimum(left, right), np.minimum(top, end))
    corner = np.hypot(np.maximum(7 - np.minimum(left, right), 0), np.maximum(7 - np.minimum(top, end), 0))
    c = np.full(y.shape, p.ramp('200')[0])
    c = np.where(y < 24, p.ramp('300')[0], c)
    c = np.where(near < 3, p.ramp('520')[0], c)
    c = np.where(near == 0, np.where((top == 0) | (left == 0), p.ramp('752')[0], p.ramp('310')[0]), c)
    c = np.where(near == 2, p.ramp('100')[0], c)
    c = np.where((corner > 5.5) & (corner <= 7.6), p.ramp('520')[0], c)
    return np.where((end < 0) | (corner > 7.6), 0, c)


def save(name, c, index, everything=None):
    """c: colours, -1 for clear. everything: the whole palette of the set."""
    i = np.full(c.shape, CLEAR, np.uint8)
    for v in np.unique(c):
        if v >= 0:
            i[c == v] = index[int(v)]
    colours = np.zeros((256, 3), np.uint8)
    for k, v in (everything or {k: v for v, k in index.items()}).items():
        colours[k] = [(v >> s & 7) * 255 // 7 for s in (6, 3, 0)]
    colours[CLEAR] = (255, 0, 255)
    im = Image.fromarray(i, 'P')
    im.putpalette(colours.tobytes())
    path = os.path.join(TOP, 'art', name + '.png')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)


def indexes(pictures, first, count):
    used = sorted({int(v) for c in pictures for v in np.unique(c) if v >= 0})
    free = [k for k in range(first, first + count) if k != CLEAR]
    assert len(used) <= len(free), '%d colours for %d places' % (len(used), len(free))
    return dict(zip(used, free))


if __name__ == '__main__':
    cast, panel, words = {}, {}, {}
    for t in TABLE['pictures']:
        a, w, h = int(t['address'], 16), t['width_bytes'], t['height'] * t.get('count', 1)
        m = bitmap(a, w, h)
        group = t['id'].split('/')[0]
        if group == 'wilf':
            cast[t['id']] = wilf(a, m)
        elif group == 'monster':
            cast[t['id']] = monster(a, m)
        elif group == 'panel':
            panel[t['id']] = letters(m)
        elif group == 'word':
            y = np.arange(8)[:, None] * np.ones((1, m.shape[1]), int)
            words[t['id']] = outline(m, p.ramp('777 776 763 752 741 630 520 410')[y])
    star = items()
    index = indexes(list(cast.values()) + star, 0, 200)
    letter = {int(v): 200 + n for n, v in enumerate(p.ramp('777 776 763 752 741 630 520 410 000'))}
    everything = dict((k, v) for v, k in index.items())
    everything.update((k, v) for v, k in letter.items())
    for k, c in cast.items():
        save(k, c, index, everything)
    for k, c in words.items():
        save(k, c, letter, everything)
    with open(os.path.join(TOP, 'src', 'view', 'items.h'), 'w') as f:
        f.write('/* Written by tools/art/cast.py: 4 patterns of a piece of the amulet, 4 of a\n * gate, as indexes of the palette `cast`. */\nstatic const uint8_t item_patterns[8 * 256] = {\n')
        for c in star:
            for row in c:
                f.write('    ' + ' '.join('%d,' % (index[int(v)] if v >= 0 else CLEAR) for v in row) + '\n')
        f.write('};\n')
    panel['plate'] = plate()
    index = indexes(panel.values(), 224, 32)
    with open(os.path.join(TOP, 'src', 'view', 'inks.h'), 'w') as f:
        f.write('/* Written by tools/art/cast.py: colours of the panel, indexes of the palette\n * `panel`. */\n')
        for name, v in (('TINT_PLATE_HIGH', '300'), ('TINT_PLATE_LOW', '200'), ('TINT_RIM_TOP', '752'), ('TINT_RIM', '520'), ('TINT_RIM_LOW', '100'), ('TINT_BLACK', '000'), ('TINT_WHITE', '777'), ('TINT_PALE', '566'),
                        ('TINT_GOLD', '762'), ('TINT_DEEP', '630'), ('TINT_FLAME', '773'), ('TINT_EMBER', '731')):
            f.write('#define %-15s %d\n' % (name, index[int(p.ramp(v)[0])]))
    for k, c in panel.items():
        save(k, c, index)
    print(len(cast), 'pictures of things')
