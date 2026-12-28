#!/usr/bin/env python3
"""Writes gfx/pictures.json: the original's memory from 0x6000, and the pictures
that the rooms can show. The monsters come from the tables of the tape: every
picture that a monster gets to while it follows its path."""
import json
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art'))
from tape import MEM, ROOMS, TOP


def word(a):
    return int(MEM[a]) | int(MEM[a + 1]) << 8


def records():
    """The monsters of each room: x, y, width in bytes, height, look, path."""
    at, rooms, cur = 0x8BD8, [], []
    while len(rooms) < 67:
        if MEM[at] == 255 and MEM[at + 1] == 255:
            rooms.append(cur)
            cur, at = [], at + 2
            continue
        cur.append(tuple(int(v) for v in MEM[at:at + 4]) + (word(at + 4), word(at + 6)))
        at += 8
    return rooms


def looks(look, path, steps=6000):
    """The pictures that a monster shows, in the order that it gets to them."""
    first, start, lt, pt, seen = look, path, 0, 0, []
    for _ in range(steps):
        if lt:
            lt -= 1
        else:
            look += 3
            while not word(look):
                look = first + 3
            lt = int(MEM[look + 2])
            if word(look) not in seen:
                seen.append(word(look))
        if pt:
            pt -= 1
        else:
            path += 5
            if not MEM[path]:
                path = start + 5
            pt = int(MEM[path])
            if word(path + 3):
                look = first = word(path + 3)
                lt = 0
    return seen


def main():
    things = {}
    all_records = records()
    for r in ROOMS:
        for _, _, w, h, look, path in all_records[r]:
            for g in looks(look, path):
                things[(g, w, h)] = 1
    pics = [{'id': 'wilf/%04x' % a, 'address': '0x%04X' % a, 'width_bytes': 2, 'height': 16}
            for a in [0x8948, 0x8968, 0x8988, 0x89A8, 0x89C8, 0x89E8] + list(range(0x8A08, 0x8AC8, 32))]
    pics += [{'id': 'monster/%04x_%dx%d' % (a, w * 8, h), 'address': '0x%04X' % a, 'width_bytes': w, 'height': h}
             for a, w, h in sorted(things)]
    pics += [{'id': 'word/kokotoni', 'address': '0x7274', 'width_bytes': 8, 'height': 8},
             {'id': 'word/wilf', 'address': '0x72B5', 'width_bytes': 4, 'height': 8}]
    for p in pics:
        p.update(region='main', kind='bitmap', sets=['cast'])
    pics.append({'id': 'panel/letters', 'region': 'main', 'address': '0x7334', 'kind': 'font', 'width_bytes': 1,
                 'height': 8, 'count': 56, 'sets': ['panel']})
    table = {
        'regions': [{'name': 'main', 'page': 48, 'first': '0x6000',
                     'pieces': [{'file': 1, 'offset': 7527, 'length': 40960}]}],
        'groups': [{'name': 'main', 'region': 'main', 'page': 53, 'pages': 5,
                    'pictures': ['wilf', 'monster', 'word', 'panel']}],
        'sets': [{'name': 'cast', 'first': 0, 'count': 209}, {'name': 'panel', 'first': 224, 'count': 32}],
        'pictures': pics,
        'data': []}
    with open(os.path.join(TOP, 'gfx', 'pictures.json'), 'w') as f:
        f.write(json.dumps(table, indent=1) + '\n')
    print(len(pics), 'pictures')


if __name__ == '__main__':
    main()
