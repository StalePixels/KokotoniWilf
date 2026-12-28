#!/usr/bin/env python3
"""Packs the paintings of the rooms, art/room/NN.png, and the panel into
data/rooms.bin, the program's own data. A room is a mask: the painting's palette
index XOR 0xFF where the original has a set pixel.

The file: blocks of one room each, then a table of 67 entries of 3 bytes, the
offset of each room's block. Block 0 is the panel's plate: no colours, 64 rows.
A room's block: the number of colours, 2 bytes for each, then for each 32 rows the
length of a zx7 stream and the stream. A block has at most 8K."""
import hashlib
import os
import subprocess
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tape import ROOMS, TOP, room

WORK = os.path.join(TOP, 'build', 'pack')
IMAGE = os.environ.get('Z88DK_IMAGE', 'z88dk/z88dk:latest')
MOST = 223                      # the indexes from 224 on are the panel's


def colour9(rgb):
    v = (np.asarray(rgb).astype(int) * 7 + 127) // 255
    return v[..., 0] << 6 | v[..., 1] << 3 | v[..., 2]


def zx7(blobs):
    """Packs each blob once: the names are of what is in them."""
    os.makedirs(WORK, exist_ok=True)
    names, todo = [], []
    for b in blobs:
        n = hashlib.md5(b).hexdigest()
        names.append(n)
        path = os.path.join(WORK, n)
        if not os.path.exists(path + '.zx7') and n not in todo:
            todo.append(n)
            with open(path, 'wb') as f:
                f.write(b)
    if todo:
        with open(os.path.join(WORK, 'list'), 'w') as f:
            f.write('\n'.join(todo) + '\n')
        run = ['docker', 'run', '--rm', '--user', '%d:%d' % (os.getuid(), os.getgid()), '-v', WORK + ':/w', '-w', '/w', IMAGE]
        if 'Z88DK_CONTAINER' in os.environ:         # one that runs, with this folder at its own path
            run = ['docker', 'exec', '-w', WORK, os.environ['Z88DK_CONTAINER']]
        subprocess.run(run + ['sh', '-c', 'xargs -P 4 -n 1 z88dk-zx7 -f < list > /dev/null'], check=True)
        for n in todo:
            os.remove(os.path.join(WORK, n))
    return [open(os.path.join(WORK, n + '.zx7'), 'rb').read() for n in names]


def main():
    plate = np.array(Image.open(os.path.join(TOP, 'art', 'plate.png')))
    heads, blobs, most = [b'\0'], [plate[y:y + 32].tobytes() for y in (0, 32)], 0
    for n in ROOMS:
        img = colour9(np.array(Image.open(os.path.join(TOP, 'art', 'room', '%02d.png' % n)).convert('RGB')))
        bits = room(n)[0]
        used, count = np.unique(img, return_counts=True)
        most = max(most, len(used))
        assert len(used) <= MOST, 'room %d has %d colours' % (n, len(used))
        index = np.searchsorted(used, img).astype(np.uint8)
        mask = np.where(bits, index ^ 0xFF, index).astype(np.uint8)
        heads.append(bytes([len(used)]) + b''.join(bytes([v >> 1, v & 1]) for v in used.tolist()))
        blobs += [mask[y:y + 32].tobytes() for y in range(0, 128, 32)]
    streams = zx7(blobs)
    data, table = bytearray(), {}
    for i, n in enumerate([0] + ROOMS):
        b = heads[i]
        for s in streams[i * 4 - 2:i * 4 + 2] if i else streams[:2]:
            b += len(s).to_bytes(2, 'little') + s
        table[n] = (len(data), len(b))
        data += b
    size = len(data)
    for n in range(67):
        data += table.get(n, (0, 0))[0].to_bytes(3, 'little')
    os.makedirs(os.path.join(TOP, 'data'), exist_ok=True)
    with open(os.path.join(TOP, 'data', 'rooms.bin'), 'wb') as f:
        f.write(data)
    with open(os.path.join(TOP, 'src', 'rules', 'packed.h'), 'w') as f:
        f.write('/* Written by tools/art/pack.py. */\n#define PACKED_SIZE  %dUL\n#define PACKED_TABLE %dUL\n' % (len(data), size))
    print('%d rooms, %d bytes, %d colours at most, the largest %d' % (len(ROOMS), size, most, max(b for a, b in table.values())))


if __name__ == '__main__':
    main()
