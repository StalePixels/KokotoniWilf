"""Materials, light and textures. A colour is 9 bits, 3 for each of red, green
and blue, as the Next has them. The light comes from the top left."""
import numpy as np

H, W = 128, 256
YY, XX = np.mgrid[0:H, 0:W]


def size(h):
    """All pictures from here on are 256 x h."""
    global H, YY, XX
    H = h
    YY, XX = np.mgrid[0:H, 0:W]


def ramp(text):
    """'012 123': colours from dark to light."""
    return np.array([int(c[0]) << 6 | int(c[1]) << 3 | int(c[2]) for c in text.split()], np.int32)


RAMPS = {k: ramp(v) for k, v in {
    'grass':   '010 020 130 140 251 361 562',
    'jungle':  '010 011 021 031 141 251 462',
    'soil':    '100 210 311 321 432 543',
    'rock':    '101 201 311 321 421 532 643 754',
    'cave':    '001 101 112 212 213 323 434 545',
    'ice':     '112 123 134 245 356 467 577',
    'moss':    '010 020 131 241 352 463',
    'grey':    '001 111 122 222 333 444 555 666 777',
    'slate':   '001 011 112 122 223 233 344 455',
    'wood':    '100 200 210 310 420 531 642 753',
    'oak':     '100 110 210 320 431 542 653',
    'brick':   '100 200 300 311 411 521 632',
    'sand':    '210 321 431 542 653 764',
    'blue brick': '001 112 123 223 334 445',
    'leaf':    '010 020 030 130 141 251 362 563',
    'autumn':  '100 210 310 420 530 641 752',
    'gold':    '100 210 320 430 540 651 763 776',
    'bronze':  '100 110 210 321 431 542 653 765',
    'tan':     '100 210 320 430 541 652 763 774',
    'green skin': '010 020 021 131 142 252 363 574',
    'tiger':   '100 200 310 420 530 641 752 764',
    'bone':    '110 221 332 443 554 665 776 777',
    'pink':    '101 201 302 413 524 635 746 757',
    'purple':  '101 102 203 304 415 526 637',
    'magenta glass': '102 203 304 415 526 747',
    'iron':    '000 001 011 112 223 334 556',
    'steel':   '001 012 123 234 345 456 567 677',
    'cyan':    '012 013 024 135 246 357 467 577',
    'red':     '100 200 300 400 510 620 632 754',
    'paint red': '200 300 400 500 600 611 733',
    'flame':   '300 500 610 620 740 760 773',
    'straw':   '210 320 430 540 651 762',
    'skin':    '210 311 421 532 643 754',
    'moon':    '001 111 112 222 223 333 444 555',
    'planet':  '010 011 021 132 142 253 364 575',
    'hull':    '101 201 301 402 513 624 735',
    'dark':    '000 001 101 112',
    'fruit':   '310 420 530 641 752 763',
    'white':   '223 334 445 556 667 777',
    'concrete': '011 111 122 222 233 333 444 555',
    'tile':    '012 113 124 235 346 457',
}.items()}


def mix(a, b, s=0):
    """A number from 0 to 1 for each place, always the same."""
    h = (np.asarray(a, np.int64) * 374761393 + np.asarray(b, np.int64) * 668265263 + s * 2147483647) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def swell(s, sx, sy):
    """Soft hills from 0 to 1, sx by sy pixels."""
    x, y = XX / sx, YY / sy
    ix, iy = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    return ((mix(ix, iy, s) * (1 - fx) + mix(ix + 1, iy, s) * fx) * (1 - fy)
            + (mix(ix, iy + 1, s) * (1 - fx) + mix(ix + 1, iy + 1, s) * fx) * fy)


def facets(s, cw, ch):
    """Stones: a number for each, how near its edge is, and where in it."""
    best, second = np.full((H, W), 1e9), np.full((H, W), 1e9)
    who, px, py = np.zeros((H, W)), np.zeros((H, W)), np.zeros((H, W))
    gx, gy = XX // cw, YY // ch
    for j in (-1, 0, 1):
        for i in (-1, 0, 1):
            cx, cy = gx + i, gy + j
            sx = (cx + 0.15 + 0.7 * mix(cx, cy, s)) * cw
            sy = (cy + 0.15 + 0.7 * mix(cx, cy, s + 1)) * ch
            d = ((XX - sx) / cw) ** 2 + ((YY - sy) / ch) ** 2
            near = d < best
            second = np.where(near, best, np.minimum(second, d))
            who = np.where(near, mix(cx, cy, s + 2), who)
            px, py = np.where(near, (XX - sx) / cw, px), np.where(near, (YY - sy) / ch, py)
            best = np.where(near, d, best)
    return who, np.sqrt(second) - np.sqrt(best), px, py


def shift(m, dx, dy, fill=False):
    out = np.full_like(m, fill)
    h, w = m.shape
    out[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = \
        m[max(-dy, 0):h + min(-dy, 0), max(-dx, 0):w + min(-dx, 0)]
    return out


def grow(m, corners=True):
    o = m | shift(m, 1, 0) | shift(m, -1, 0) | shift(m, 0, 1) | shift(m, 0, -1)
    if corners:
        o = o | shift(m, 1, 1) | shift(m, -1, -1) | shift(m, 1, -1) | shift(m, -1, 1)
    return o


def shrink(m, corners=True):
    """What is off the picture counts as more of the same."""
    e = np.pad(~m, 1, mode='edge')
    return ~grow(e, corners)[1:-1, 1:-1]


def depth(m, most=10):
    """How far each pixel is inside."""
    d, k = np.zeros(m.shape), m.copy()
    for i in range(most):
        d += k
        k = shrink(k, i % 2 == 1)
    return d


def blur(a, n=1):
    for _ in range(n):
        p = np.pad(a, 1, mode='edge')
        a = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 2 * p[1:-1, 1:-1]) / 6
    return a


def light(m, most=6, soft=2):
    """-1 to 1: how much a rounded thing with this outline faces the light."""
    d = blur(np.sqrt(depth(m, most) * 2), soft)
    gy, gx = np.gradient(d)
    return np.clip((gx * 0.8 + gy) * 1.1, -1, 1)


def below_top(m):
    """How many pixels of the same thing are above each one."""
    n = np.zeros(m.shape, int)
    for y in range(1, m.shape[0]):
        n[y] = np.where(m[y - 1], n[y - 1] + 1, 0)
    n[0] = 99                       # goes on in the room above
    for y in range(1, m.shape[0]):
        n[y] = np.where(m[y] & m[y - 1], n[y - 1] + 1, 0)
    return n


def above_end(m):
    return below_top(m[::-1])[::-1]


def pieces(m):
    """A number for each connected piece."""
    lab = np.where(m, np.arange(m.size).reshape(m.shape) + 1, 0)
    while True:
        new = lab
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            new = np.maximum(new, shift(new, dx, dy, 0))
        new = np.where(m, new, 0)
        if (new == lab).all():
            return lab
        lab = new


def tone(name, t):
    """A tone from 0 to 1 as a colour of the ramp."""
    r = RAMPS[name]
    return r[np.clip((np.asarray(t) * len(r)).astype(int), 0, len(r) - 1)]


# --- Materials: each gives a colour for every pixel, for the thing m --------

def rock(m, name='rock', s=0, size=(11, 8), base=0.5):
    who, edge, px, py = facets(s, *size)
    t = base + (who - 0.5) * 0.22 - (px * 0.8 + py) * 0.22 - (edge < 0.09) * 0.2
    top, end = below_top(m), above_end(m)
    t += (top == 0) * 0.3 + (top == 1) * 0.16 - (end == 0) * 0.2 - (end == 1) * 0.12
    left = m & ~shift(m, 1, 0, True)
    right = m & ~shift(m, -1, 0, True)
    t += left * 0.12 - right * 0.14
    return tone(name, t - np.clip(depth(m, 14) - 6, 0, 8) * 0.022)


def ground(m, name='grass', s=0):
    """Grass over earth: blades at the top, tufts, darker with the depth."""
    top = below_top(shrink(grow(m)) | m)
    blade = 3 + (mix(XX // 2, 0, s) * 4).astype(int)
    slope = light(m, 9, 4)
    t = 0.5 + slope * 0.18 + (swell(s, 23, 9) - 0.5) * 0.22 - np.clip(top - 5, 0, 26) * 0.009
    gx, gy = XX // 9, YY // 6
    tx, ty = XX - gx * 9 - (mix(gx, gy, s + 5) * 6).astype(int), YY - gy * 6 - (mix(gx, gy, s + 6) * 3).astype(int)
    tuft = ((tx == 0) & (ty >= 0) & (ty < 3)) | ((tx == 1) & (ty == 1)) | ((tx == -1) & (ty == 0))
    t += tuft * (mix(gx, gy, s + 7) > 0.35) * 0.15
    t = np.where(top < blade, 0.74 - top * 0.05, t)
    t = np.where(top == 0, 0.95, t)
    t = np.where(top == blade, t - 0.17, t)
    return tone(name, t)


def body(m, name, base=0.52, power=0.42, s=0, most=7, spots=0.0):
    """A rounded thing: an animal, a pot, a trunk."""
    t = base + light(m, most) * power
    if spots:
        t -= (swell(s + 3, 5, 4) > 0.62) * spots
    return tone(name, t)


def leaves(m, whole, name='leaf', s=0):
    """A crown: clumps of leaves on one large round shape."""
    who, edge, px, py = facets(s + 9, 9, 7)
    big = light(whole, 20, 6)
    t = 0.46 + big * 0.36 + (who - 0.5) * 0.12 - (px + py) * 0.24
    return tone(name, t + m * 0.1 - ~m * 0.26)


def bricks(m, name='brick', s=0, base=0.55):
    """Each stone has a tone of its own, a light top and a dark foot."""
    lab = pieces(m)
    t = base + (mix(lab, lab >> 7, s) - 0.5) * 0.26
    t += (m & ~shift(m, 0, 1, True)) * 0.16 + (m & ~shift(m, 1, 0, True)) * 0.08
    t -= (m & ~shift(m, 0, -1, True)) * 0.16
    return tone(name, t)


def planks(m, name='wood', s=0, high=4, base=0.52):
    """Boards along x, with grain and joints."""
    row = YY // high
    joint = (XX + (mix(row, 3, s) * 90).astype(int)) % (38 + (mix(row, 4, s) * 20).astype(int))
    board = (XX + (mix(row, 3, s) * 90).astype(int)) // (38 + (mix(row, 4, s) * 20).astype(int))
    t = base + (mix(row, board, s) - 0.5) * 0.2
    grain = swell(s + row[0, 0], 17, 1.0)
    t += (grain > 0.66) * -0.09 + (grain < 0.2) * 0.06
    t += (YY % high == 0) * 0.12 - (YY % high == high - 1) * 0.16 - (joint == 0) * 0.22
    top, end = below_top(m), above_end(m)
    return tone(name, t + (top == 0) * 0.2 - (end == 0) * 0.14)


def water(m, s=0, deep=60, solid=None):
    """Light at its surface, short waves, dark below."""
    r = ramp('012 013 014 024 025 035 046 157 367 577')
    top = YY - YY[m].min() + (8 if m[0].any() else 0)
    t = 0.62 - top / deep * 0.55 + (swell(s, 30, 5) - 0.5) * 0.14
    wave = (swell(s + 2, 11, 1.6) > 0.74) & (top > 2)
    t += wave * np.clip(0.2 - top * 0.004, 0.05, 0.2)
    near = below_top(m)
    open_above = np.ones(m.shape, bool)
    if solid is not None:
        open_above = ~shift(solid, 0, 1) & ~shift(solid, 0, 2)
    t = np.where((near < 2) & open_above, 0.96 - near * 0.14 - (mix(XX // 5, YY, s) > 0.7) * 0.12, t)
    return r[np.clip((t * len(r)).astype(int), 0, len(r) - 1)]


def metal(m, name='steel', s=0, base=0.5):
    """Smooth plate: a light edge at the top and left, seams and rivets."""
    t = base - (YY % 24 - 12) * 0.006
    t = t + (m & ~shift(m, 0, 1, True)) * 0.28 + (m & ~shift(m, 1, 0, True)) * 0.2
    t = t - (m & ~shift(m, 0, -1, True)) * 0.24 - (m & ~shift(m, -1, 0, True)) * 0.18
    inside = depth(m, 4) > 3
    t = t - (inside & ((XX % 32 == 9) | (YY % 24 == 5))) * 0.12
    t = t + (inside & (XX % 8 == 2) & (YY % 24 == 7)) * 0.2
    return tone(name, t)


def flat(m, name, t):
    return tone(name, np.full(m.shape, t) + (m & ~shift(m, 0, 1, True)) * 0.12)


# --- Backdrops --------------------------------------------------------------

def bands(text, top=0, end=H, wobble=0.0, s=0):
    """Colours from top to end, in bands."""
    r = ramp(text)
    t = (YY - top) / float(end - top) + (swell(s + 40, 60, 12) - 0.5) * wobble
    return r[np.clip((t * len(r)).astype(int), 0, len(r) - 1)]


def ridge(s, base, high, wide):
    """The top edge of far hills, for each column."""
    y = np.zeros(W)
    for k in range(4):
        x = np.arange(W) / (wide / 2.0 ** k)
        i = np.floor(x).astype(int)
        f = x - i
        a, b = mix(i, k, s), mix(i + 1, k, s)
        y += (a * (1 - f) + b * f - 0.5) * high / 1.7 ** k
    return base - y


def clouds(img, s, top, end, name, many=5):
    r = ramp(name)
    for k in range(many):
        cx, cy = mix(k, 1, s) * (W + 60) - 30, top + mix(k, 2, s) * (end - top)
        n, best = 4 + int(mix(k, 3, s) * 4), np.full((H, W), -9.0)
        for i in range(n):
            rx, ry = 9 + mix(k, 10 + i, s) * 12, 3 + mix(k, 20 + i, s) * 4
            x = cx + (i - n / 2) * 10
            d = 1 - ((XX - x) / rx) ** 2 - ((YY - cy + ry * 0.5) / ry) ** 2
            best = np.maximum(best, np.where(YY <= cy, d, -9))
        t = np.clip(best * 0.6 + (cy - YY) * 0.07, 0, 0.99)
        img = np.where(best > 0, r[(t * len(r)).astype(int)], img)
    return img


def stars(img, s, below=H):
    a = mix(XX, YY, s)
    for lim, c in ((0.9985, '777'), (0.996, '445'), (0.991, '223')):
        img = np.where((a > lim) & (a <= lim + 0.006) & (YY < below), ramp(c)[0], img)
    return img
