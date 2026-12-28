#!/usr/bin/env python3
"""rooms.py [ROOM ...]: paints the rooms, to art/room/NN.png. The shapes come
from the original's pixels, the materials from places.py."""
import os
import sys
import numpy as np
from PIL import Image
import paint as p
from places import PLACES
from tape import ROOMS, TOP, room

OUT = os.path.join(TOP, 'art', 'room')
H, W, YY, XX = p.H, p.W, p.YY, p.XX


def backdrop(kind, s, free, solid):
    if kind == 'dawn':
        img = p.bands('002 012 103 113 203 213 314 324 423 433 532 642', 6, 122, 0.05, s)
        y = p.ridge(s, 84, 30, 90)
        for k, (cx, wide) in enumerate(((p.mix(s, 1, 9) * 200 + 20, 52),)):
            cone = 34 + np.abs(np.arange(W) - cx) * (90.0 / wide)
            crater = np.abs(np.arange(W) - cx) < 7
            if p.mix(s, 5, 9) > 0.45:
                y = np.minimum(y, np.where(crater, 42 + (np.arange(W) % 3 == 0), cone))
        far = YY > y
        img = np.where(far, np.where(p.swell(s + 8, 9, 5) > 0.55, p.ramp('212')[0], p.ramp('213')[0]), img)
        lip = far & (YY < y + 2) & (np.abs(XX - cx) < 8) & (y < 46)
        img = np.where(lip, p.ramp('510')[0], img)
        lava = far & (np.abs(XX - cx + p.swell(s + 1, 4, 9) * 5 - 2) < 1.2) & (YY < 70) & (y < 46)
        img = np.where(lava, p.ramp('410')[0], img)
        img = p.clouds(img, s, 14, 40, '113 213 314 415', 4)
        near = YY > p.ridge(s + 1, 106, 22, 50)
        return np.where(near, np.where(p.swell(s + 9, 6, 4) > 0.6, p.ramp('112')[0], p.ramp('102')[0]), img)
    if kind == 'day':
        img = p.bands('013 014 024 025 125 135 136 246 256 356', 4, 124, 0.04, s)
        img = p.clouds(img, s, 20, 64, '135 246 356 467 577', 5)
        far = YY > p.ridge(s, 98, 26, 80)
        img = np.where(far, np.where(p.swell(s + 8, 12, 4) > 0.5, p.ramp('134')[0], p.ramp('124')[0]), img)
        near = YY > p.ridge(s + 1, 112, 16, 44)
        return np.where(near, np.where(p.swell(s + 9, 7, 3) > 0.55, p.ramp('033')[0], p.ramp('032')[0]), img)
    if kind == 'dusk':
        img = p.bands('001 101 102 202 203 213 313 323 423 522 632', 4, 122, 0.05, s)
        img = p.stars(img, s, 46)
        d = np.hypot(XX - 60 - p.mix(s, 4, 1) * 120, YY - 30)
        img = np.where(d < 9, np.where(p.swell(s, 4, 4) > 0.6, p.ramp('665')[0], p.ramp('776')[0]), np.where(d < 11, p.ramp('324')[0], img))
        img = p.clouds(img, s, 28, 60, '202 213 313 424', 4)
        far = YY > p.ridge(s, 96, 34, 70)
        img = np.where(far, np.where(p.swell(s + 8, 9, 5) > 0.5, p.ramp('202')[0], p.ramp('102')[0]), img)
        near = YY > p.ridge(s + 1, 112, 14, 9)
        return np.where(near, p.ramp('101')[0], img)
    if kind == 'sea':
        img = p.bands('012 013 023 024 124 134 135 245 256 366', 0, 104, 0.04, s)
        img = p.clouds(img, s, 24, 78, '134 245 356 467 577', 6)
        sea = YY > 100
        w = p.bands('124 024 023 013', 100, 128)
        w = np.where((p.swell(s, 13, 1.4) > 0.74), p.ramp('135')[0], w)
        return np.where(sea, w, img)
    if kind == 'city':
        img = p.bands('012 112 113 123 223 224 234 334 435 534', 0, 122, 0.05, s)
        img = p.clouds(img, s, 14, 56, '123 223 234 335', 5)
        for k, (base, c, lit, wide) in enumerate(((72, '122', '332', 13), (90, '112', '542', 17))):
            i = (XX + 5 * k) // wide
            top = base + p.mix(i, k, s) * 30 - 10
            spire = (p.mix(i, k + 7, s) > 0.8) & (np.abs((XX + 5 * k) % wide - wide // 2) < 1) & (YY > top - 9)
            b = (YY > top) & ((XX + 5 * k) % wide < wide - 1) | spire
            img = np.where(b, p.ramp(c)[0], img)
            win = b & (YY > top + 3) & (YY % 5 < 2) & ((XX + 5 * k) % wide % 4 == 2) & (p.mix(XX // 4, YY // 5, s + k) > 0.6)
            img = np.where(win, p.ramp(lit)[0], img)
        return img
    if kind == 'night':
        return np.full((H, W), p.ramp('011')[0])
    if kind == 'cave':
        who, edge, px, py = p.facets(s + 30, 26, 18)
        near = p.blur((~free).astype(float), 9)
        t = 0.44 + (who - 0.5) * 0.45 - (px + py) * 0.22 - near * 0.5 - (edge < 0.05) * 0.18
        r = p.ramp('000 000 001 001 101 102 112')
        return r[np.clip((t * 7).astype(int), 0, 6)]
    if kind == 'cavern':
        who, edge, px, py = p.facets(s + 30, 30, 22)
        t = 0.42 + (who - 0.5) * 0.5 - (px + py) * 0.25 - (edge < 0.05) * 0.18
        r = p.ramp('000 000 001 011 001 012')
        return r[np.clip((t * 6).astype(int), 0, 5)]
    if kind in ('hall', 'cellar'):
        row = YY // 9
        x = XX + row % 2 * 9
        t = 0.5 + (p.mix(x // 18, row, s) - 0.5) * 0.5 - (YY % 9 == 8) * 0.4 - (x % 18 == 17) * 0.4 + (YY % 9 == 0) * 0.1
        r = p.ramp('000 100 101 111 112' if kind == 'cellar' else '000 001 101 111 112')
        return r[np.clip((t * 5).astype(int), 0, 4)]
    if kind == 'hold':
        row = YY // 7
        x = XX + (p.mix(row, 1, 3) * 60).astype(int)
        t = 0.5 + (p.mix(row, x // 47, 3) - 0.5) * 0.4 - (YY % 7 == 6) * 0.4 + (YY % 7 == 0) * 0.08 - (x % 47 == 0) * 0.4
        t += (XX % 64 < 4) * 0.25 - (XX % 64 == 4) * 0.3
        r = p.ramp('000 000 100 110 110 210')
        return r[np.clip((t * 6).astype(int), 0, 5)]
    if kind == 'tube':
        t = 0.55 - (YY % 8 == 7) * 0.3 - ((XX + YY // 8 % 2 * 6) % 12 == 11) * 0.3 - (np.abs(YY - 20) % 32 < 2) * 0.35
        t += (np.abs(YY - 21) % 32 == 3) * 0.1
        r = p.ramp('000 001 011 012 112')
        return r[np.clip((t * 5).astype(int), 0, 4)]
    if kind == 'space':
        img = p.bands('000 000 000 001 001 101 002', 0, 128, 0.5, s)
        img = p.stars(img, s)
        return img
    if kind == 'base':
        t = 0.5 - (YY % 32 == 31) * 0.4 - (XX % 32 == 31) * 0.4 + (YY % 32 == 0) * 0.2 + (XX % 32 == 0) * 0.15
        t += ((XX % 32 == 3) | (XX % 32 == 28)) * ((YY % 32 == 3) | (YY % 32 == 28)) * 0.35
        r = p.ramp('000 001 011 012 112 123')
        return r[np.clip((t * 6).astype(int), 0, 5)]
    if kind == 'water':
        return p.water(free, s, solid=solid)
    if kind == 'lawn':
        return p.ground(free | solid, 'grass', s)
    if kind == 'planet':
        return make('planet', 'planet', free, free, s)
    if kind == 'plate':
        return p.metal(free, 'steel', s, 0.42)
    if kind == 'purple':
        return p.tone('purple', np.full((H, W), 0.6))
    if kind == 'moss':
        return p.tone('moss', 0.3 + p.swell(s, 4, 3) * 0.4)
    if kind == 'mortar':
        return np.full((H, W), p.ramp('122')[0])
    if kind == 'gap':
        return np.full((H, W), p.ramp('100')[0])
    if kind == 'white':
        return p.tone('white', 0.85 - (YY % 8) * 0.05)
    if kind == 'glass':
        return p.tone('cyan', 0.75 - ((XX + YY) % 8 < 3) * 0.2 - YY % 8 * 0.03)
    if kind == 'poster':
        return p.tone('white', 0.7 + (p.swell(s, 9, 7) - 0.5) * 0.3)
    if kind == 'straw':
        return p.tone('straw', 0.72 + (p.swell(s, 1.7, 7) - 0.5) * 0.4 - (XX % 16 == 3) * 0.1)
    if kind == 'sign':
        return p.tone('gold', 0.85 - (YY % 8) * 0.03)
    if kind == 'warn':
        return p.tone('gold', np.full((H, W), 0.8))
    if kind == 'door':
        return p.tone('moss', 0.6 - (XX % 8 == 0) * 0.2)
    if kind == 'wall':
        return p.tone('tile', np.full((H, W), 0.3))
    return p.tone({'red': 'red', 'panel': 'slate', 'gold': 'gold'}[kind], 0.5 + (YY % 8 == 0) * 0.1)


def make(kind, name, m, shape, s):
    """The colours of a thing: m its pixels, shape the same with its lines filled."""
    if kind == 'rock':
        return p.rock(m, name, s)
    if kind == 'ground':
        return p.ground(m, name, s)
    if kind == 'bricks':
        return p.bricks(m, name, s)
    if kind == 'stones':
        return p.rock(m, name, s, (7, 5))
    if kind == 'tiles':
        t = 0.55 + (p.mix(XX // 8, YY // 8, s) - 0.5) * 0.12 - (YY % 8 == 7) * 0.22 - (XX % 8 == 7) * 0.22 + ((YY % 8 == 0) | (XX % 8 == 0)) * 0.12
        t += (p.below_top(m) < 2) * 0.2 - (p.above_end(m) == 0) * 0.2
        return p.tone(name, t)
    if kind == 'planks':
        return p.planks(m, name, s)
    if kind == 'platform':
        top = p.below_top(m)
        t = np.where(top < 3, 0.95 - top * 0.06, 0.42 + (p.mix((XX + YY // 6 % 2 * 7) // 14, YY // 6, s) - 0.5) * 0.2
                     - (YY % 6 == 5) * 0.2 - ((XX + YY // 6 % 2 * 7) % 14 == 13) * 0.2)
        return np.where((top >= 1) & (top < 3), p.ramp('764')[0], p.tone(name, t))
    if kind == 'concrete':
        t = 0.55 + (p.swell(s, 14, 9) - 0.5) * 0.2 - np.clip(p.below_top(m), 0, 20) * 0.012
        t += (p.below_top(m) == 0) * 0.3 + (p.below_top(m) == 1) * 0.12 - (p.above_end(m) == 0) * 0.15 - ((XX % 24 == 0) & (p.depth(m, 3) > 2)) * 0.12
        return p.tone(name, t)
    if kind in ('metal',):
        return p.metal(m, name, s)
    if kind == 'ship':
        t = 0.5 + p.light(shape, 9, 3) * 0.3 + (p.swell(s, 26, 1.2) - 0.5) * 0.2
        t += (m & ~p.shift(m, 0, 1, True)) * 0.16
        return p.tone(name, t)
    if kind in ('spar', 'column', 'rocket'):
        t = 0.5 + p.light(shape, 9, 1) * 0.42 + (p.swell(s, 3, 15) - 0.5) * (0.12 if kind == 'spar' else 0.03)
        if kind == 'rocket':
            t = t - (YY % 32 == 20) * 0.2
        return p.tone(name, t)
    if kind == 'cask':
        t = 0.5 + p.light(shape, 9, 2) * 0.3 - (XX % 4 == 0) * 0.12
        return p.tone(name, t)
    if kind == 'pipe':
        n = p.below_top(shape)
        t = np.array([0.55, 0.8, 0.98, 0.75, 0.6, 0.45, 0.3, 0.15])[np.clip(n, 0, 7)]
        return p.tone(name, t)
    if kind == 'mushroom':
        return p.body(shape, name, spots=0.22, s=s)
    if kind == 'dome':
        return p.tone(name, 0.5 + p.light(shape, 24, 5) * 0.6)
    if kind == 'planet':
        d = np.hypot(XX - 262, YY + 2)
        return p.tone(name, 0.95 - np.clip(d - 8, 0, 90) * 0.009 + (p.swell(s, 18, 12) - 0.5) * 0.35)
    if kind == 'leaves':
        return p.leaves(m, shape, name, s)
    if kind == 'hut':
        return p.tone(name, 0.6 + (p.swell(s, 2.4, 9) - 0.5) * 0.4 + p.light(shape, 9, 2) * 0.2)
    if kind == 'crater':
        return p.tone(name, np.full((H, W), 0.3))
    if kind == 'water':
        return p.water(m, s)
    if kind == 'flat':
        return p.flat(m, name, 0.7)
    if kind == 'sign':
        return p.flat(m, name, 0.45)
    if kind == 'cage':
        return p.body(m, name, 0.6, 0.4)
    return p.body(shape, name, s=s)


FULL = ('body', 'ship', 'spar', 'column', 'rocket', 'cask', 'dome', 'mushroom', 'leaves', 'hut', 'planet')


def is_frame(colours):
    """The chain around each time."""
    f = np.zeros((16, 32), bool)
    e = colours == 0x04
    for row in (0, 15):
        if e[row].sum() > 24:
            f[row] = e[row]
    for col in (0, 31):
        if e[:, col].sum() > 11:
            f[:, col] = e[:, col]
    return f


def paint(n):
    place, (bits, colours) = PLACES[n], room(n)
    s = place.get('seed', 0) * 11 + n
    big = np.kron(colours, np.ones((8, 8), np.uint8))
    ink, paper = big & 7, big >> 3 & 7
    frame = np.kron(is_frame(colours), np.ones((8, 8), bool))
    img = np.zeros((H, W), np.int32)
    # what is free
    kinds = {}
    for c in range(8):
        if ((paper == c) & ~frame).any():
            kinds.setdefault(place['back'].get(c, 'gap'), np.zeros((H, W), bool))
            kinds[place['back'].get(c, 'gap')] |= paper == c
    for kind, where in kinds.items():
        img = np.where(where, backdrop(kind, s, where & ~bits, bits), img)
    # what is solid: the materials, then the things
    who, todo = np.full((H, W), -1), []
    for c, (kind, name) in place['ink'].items():
        todo.append((kind, name))
        who[bits & (ink == c)] = len(todo) - 1
    hidden = bits & (ink == paper)
    if hidden.any():
        # a wall that the original does not show has the material of its neighbours
        near = who.copy()
        near[hidden | (who < 0)] = -1
        if 'hidden' in place:
            near[hidden] = list(place['ink']).index(place['hidden'])
        for _ in range(140):
            if not (hidden & (near < 0)).any():
                break
            for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                o = p.shift(near, dx, dy, -1)
                near = np.where(hidden & (near < 0) & (o >= 0), o, near)
        who = np.where(hidden & (near >= 0), near, who)
    for t in place['things']:
        x0, y0, x1, y1, inks, kind, name = t[:7]
        todo.append((kind, name))
        box = (XX >= x0 * 8) & (XX < x1 * 8 + 8) & (YY >= y0 * 8) & (YY < y1 * 8 + 8)
        who[box & bits & ~hidden & np.isin(ink, [int(c) for c in inks])] = len(todo) - 1
    for i, (kind, name) in enumerate(todo):
        m = (who == i) & ~frame
        if not m.any():
            continue
        shape = m
        if kind in FULL:
            shape = p.shrink(p.grow(m, True), True) | m
            if kind == 'leaves':
                shape = p.shrink(p.shrink(p.grow(p.grow(m)))) | m
        c = make(kind, name, m, shape, s + i)
        img = np.where(m, c, img)
        lines = shape & ~m & ~bits & ~frame
        if kind == 'leaves':
            img = np.where(lines, c, img)
        elif kind in FULL:
            img = np.where(lines, p.RAMPS[name][1 if kind in ('ship', 'cask') else 0], img)
        elif kind == 'bricks':
            pass
    # the chain
    if frame.any():
        m = bits & frame
        c = p.tone('bronze', 0.56 + p.light(m, 2, 1) * 0.9 + (m & ~p.shift(m, 0, 1)) * 0.18)
        # a stud at each corner
        far = np.hypot(XX % 8 - 3.5, YY % 8 - 3.5)
        stud = p.tone('bronze', np.clip(0.75 - (XX % 8 + YY % 8 - 7) * 0.07, 0.1, 0.99))
        corner = frame & ((XX < 8) | (XX > 247)) & ((YY < 8) | (YY > 119))
        c = np.where(corner, np.where(far < 4.2, stud, p.ramp('100')[0]), c)
        img = np.where(frame, np.where(m | corner, c, p.ramp('100')[0]), img)
    return bits, img


def rgb(img):
    v = np.stack([img >> 6 & 7, img >> 3 & 7, img & 7], -1)
    return (v * 255 // 7).astype(np.uint8)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for n in [int(a) for a in sys.argv[1:]] or ROOMS:
        Image.fromarray(rgb(paint(n)[1])).save(os.path.join(OUT, '%02d.png' % n))
