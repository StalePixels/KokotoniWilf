#!/usr/bin/env python3
"""Decodes every item of map.json from the tape, to build/map/, and lists the
bytes of the tape that are in no item. It stops at an item outside the file, at
a room that has not 512 cells, at a table that leads to no item, and at a list
that does not end where it says."""
import json
import os
import sys
import numpy as np
from PIL import Image

TOP = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(TOP, 'build', 'map', 'items')
TAPE = open(os.path.join(TOP, 'original', 'KOKOTONI.TAP'), 'rb').read()
ITEMS = json.load(open(os.path.join(TOP, 'tools', 'map', 'map.json')))
BY_ADDRESS = {}


def stop(i, why):
    sys.exit('%s: %s' % (i['id'], why))


def data(i):
    b = b''
    for p in i['pieces']:
        if p['offset'] < 0 or p['offset'] + p['length'] > len(TAPE):
            stop(i, 'outside the file')
        b += TAPE[p['offset']:p['offset'] + p['length']]
    return b


def picture(name, bits):
    path = os.path.join(OUT, name + '.png')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(bits.astype(np.uint8) * 255).save(path)


def plain(b, w):
    return np.unpackbits(np.frombuffer(b, np.uint8).reshape(-1, w), axis=1)


for i in ITEMS:
    if 'address' in i:
        BY_ADDRESS.setdefault(int(i['address'], 16) + i.get('first', 0), []).append(i)
cells = plain(data([i for i in ITEMS if i['id'] == 'cells/all'][0]), 1)
used = np.zeros(len(TAPE), bool)
count = {}
for i in ITEMS:
    b, kind = data(i), i['kind']
    count[kind] = count.get(kind, 0) + 1
    for p in i['pieces']:
        used[p['offset']:p['offset'] + p['length']] = True
    if kind in ('bitmap', 'font'):
        if len(b) != i['width_bytes'] * i['height'] * i.get('count', 1):
            stop(i, 'its size and its length differ')
        picture(i['id'], plain(b, i['width_bytes']))
    elif kind == 'screen':
        rows = [(y & 0xC0) << 5 | (y & 7) << 8 | (y & 0x38) << 2 for y in range(192)]
        picture(i['id'], plain(b''.join(b[r:r + 32] for r in rows), 32))
    elif kind == 'room':
        r = b[::-1]
        if r[0] + 256 * r[1] + 2 != len(b):
            stop(i, 'its length is not the one it starts with')
        n, at, bits = 0, 2, np.zeros((128, 256), np.uint8)
        while at + 2 < len(r) and n < 512:
            t = r[at + 2] | (r[at + 1] & 128) << 1 | (r[at] & 128) << 2
            for _ in range(r[at + 1] & 127):
                y, x = divmod(n, 32)
                bits[y * 8:y * 8 + 8, x * 8:x * 8 + 8] = cells[t * 8:t * 8 + 8]
                n += 1
            at += 3
        if n != 512:
            stop(i, '%d cells' % n)
        picture(i['id'], bits)
    elif kind == 'records' and i['id'] != 'monsters/00' and int(i['id'][-2:]) not in (29, 30, 33, 34):
        if b[-2:] != b'\xff\xff':
            stop(i, 'no end')
        for k in range(0, len(b) - 2, 8):
            look, path = b[k + 4] | b[k + 5] << 8, b[k + 6] | b[k + 7] << 8
            if look + 3 not in BY_ADDRESS or path + 5 not in BY_ADDRESS:
                stop(i, 'a monster leads to no item')
    elif kind == 'path':
        k = i['first']
        while k < len(b) and b[k]:
            look = b[k + 3] | b[k + 4] << 8
            if look and i['id'][5:10] != 'title' and look + 3 not in BY_ADDRESS:
                stop(i, 'a step leads to no look')
            k += 5
        if k != len(b) - 1:
            stop(i, 'it does not end where it says')
    elif kind == 'look':
        for k in range(i['first'], len(b) - 2, 3):
            g = b[k] | b[k + 1] << 8
            if b[k + 2] and g != 0x7D00 and not any(j['kind'] == 'bitmap' for j in BY_ADDRESS.get(g, [])):
                print(i['id'], 'has picture %04X, which no monster shows' % g)
    elif kind == 'text':
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, i['id'].replace('/', '_') + '.txt'), 'w') as f:
            f.write(''.join(chr(c & 127) if 32 <= c & 127 < 127 else '.' for c in b) + '\n')
print(', '.join('%d %s' % (n, k) for k, n in sorted(count.items())))
at = 0
while at < len(TAPE):
    if used[at]:
        at += 1
        continue
    end = at
    while end < len(TAPE) and not used[end]:
        end += 1
    print('in no item: %5d to %5d, %5d bytes%s%s' % (at, end - 1, end - at, ', 0x%04X' % (at - 7052 + 0x5E25) if at >= 7052 else '',
                                                    ', all 0' if not any(TAPE[at:end]) else ''))
    at = end
