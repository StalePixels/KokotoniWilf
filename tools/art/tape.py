"""The original's pictures for the painting programs: bytes from the tape in
original/, by their address in the game's memory."""
import os
import numpy as np

TOP = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIRST, OFFSET, LENGTH = 0x5E25, 7052, 41435
with open(os.path.join(TOP, 'original', 'KOKOTONI.TAP'), 'rb') as f:
    MEM = np.zeros(65536, np.uint8)
    MEM[FIRST:FIRST + LENGTH] = np.frombuffer(f.read()[OFFSET:OFFSET + LENGTH], np.uint8)
ROOMS = [r for r in range(1, 67) if r not in (29, 30, 33, 34)]


def bitmap(address, width, height):
    """Width in bytes. True is a set pixel."""
    return np.unpackbits(MEM[address:address + width * height].reshape(height, width), axis=1).astype(bool)


def room(n):
    """The pixels of a room, 128 x 256, and the colours of its cells, 16 x 32."""
    at = 0xE7FD
    for _ in range(n - 1):
        at -= int(MEM[at]) + 256 * int(MEM[at - 1]) + 2
    at -= 2
    bits, colours, cell = np.zeros((128, 256), bool), np.zeros((16, 32), np.uint8), 0
    while cell < 512:
        a, c, t = (int(MEM[at - i]) for i in range(3))
        at -= 3
        shape = bitmap(0xE7FE + 8 * (t | (c & 128) << 1 | (a & 128) << 2), 1, 8)
        for _ in range(c & 127):
            y, x = divmod(cell, 32)
            bits[y * 8:y * 8 + 8, x * 8:x * 8 + 8] = shape
            colours[y, x] = a & 127
            cell += 1
    return bits, colours
