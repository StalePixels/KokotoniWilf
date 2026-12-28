#!/usr/bin/env python3
"""Writes tools/map/map.json: every item of the tape. The rooms, the monsters
and their pictures come from the tables of the tape, the rest from the list
here."""
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tables import looks, records, word
from tape import MEM, ROOMS, TOP, FIRST, OFFSET

ITEMS = []


def item(name, kind, a, length, **more):
    ITEMS.append(dict(id=name, kind=kind, address='0x%04X' % a,
                      pieces=[{'file': 1, 'offset': OFFSET + a - FIRST, 'length': length}], **more))


def raw(name, kind, offset, length, **more):
    ITEMS.append(dict(id=name, kind=kind, pieces=[{'file': 1, 'offset': offset, 'length': length}], **more))


def code(name, a, end, what):
    item('code/' + name, 'code', a, end - a, does=what)


def main():
    raw('tape/header1', 'tape', 0, 21)
    raw('tape/basic', 'tape', 21, 70, does='colours, CLEAR 24100, the two loads, USR 41200')
    raw('tape/header2', 'tape', 91, 21)
    raw('tape/around2', 'tape', 112, 3)
    raw('loading/screen', 'screen', 115, 6912)
    raw('tape/header3', 'tape', 7027 + 0, 22)
    raw('tape/around3', 'tape', 7049, 3)
    raw('tape/end3', 'tape', 48487, 1)
    code('room', 0x5FDC, 0x6180, 'draws a room')
    item('state/room', 'state', 0x6180, 0x21)
    item('table/items', 'table', 0x6208, 66 * 4, record=['row', 'column', '0', '1: the gate'])
    item('table/notes', 'table', 0x6338, 52, used_by='the title reads them for its sound, which does not use them')
    code('click', 0x6D10, 0x6D3F, 'the beat of a wing')
    code('sprites', 0x6D60, 0x713E, 'draws Wilf and the monsters, what Wilf touches')
    code('sprites2', 0x7147, 0x7257, 'shifts, inks')
    item('word/kokotoni', 'bitmap', 0x7274, 64, width_bytes=8, height=8)
    item('word/wilf', 'bitmap', 0x72B5, 32, width_bytes=4, height=8)
    item('panel/letters', 'font', 0x7334, 448, width_bytes=1, height=8, count=56)
    item('state/sprite', 'state', 0x752E, 0x2E)
    item('state/shifted', 'state', 0x755C, 0x80)
    item('text/end', 'text', 0x762A, 0x778E - 0x762A)
    item('path/title2', 'path', 0x77A1, 21, first=5)
    item('path/title1', 'path', 0x77B5, 21, first=5)
    item('state/things', 'state', 0x7918, 8 * 25)
    item('state/movers', 'state', 0x8B10, 10 * 20)
    code('start', 0xA0F0, 0xAB3F, 'the title, a game, Wilf')
    code('start2', 0xAB42, 0xAEDA, 'walls, items, gates, panel, the end')
    item('state/game', 'state', 0xAEDA, 0x21)
    item('text/panel', 'text', 0xAEFB, 0x4D)
    item('state/game2', 'state', 0xAF48, 2)
    code('tongues', 0xFA64, 0xFBF3, 'two lines that grow and shrink')
    item('state/tongues', 'state', 0xFCBC, 12)
    item('state/ink', 'state', 0xFFF2, 1)
    # the rooms
    a = 0xE7FD
    top = 0
    for n in range(1, 67):
        length = int(MEM[a]) + 256 * int(MEM[a - 1]) + 2
        item('room/%02d' % n, 'room', a - length + 1, length, reads='from its end')
        at, cells = a - 2, 0
        while cells < 512:
            t = int(MEM[at - 2]) | (int(MEM[at - 1]) & 128) << 1 | (int(MEM[at]) & 128) << 2
            cells += int(MEM[at - 1]) & 127
            top = max(top, t)
            at -= 3
        a -= length
    item('cells/all', 'font', 0xE7FE, (top + 1) * 8, width_bytes=1, height=8, count=top + 1)
    # the monsters
    a, all_records = 0x8BD8, records()
    lists, paths, pictures = {}, {}, {}
    for n, l in enumerate(all_records):
        item('monsters/%02d' % n, 'records', a, 8 * len(l) + 2, record=['x', 'y', 'width_bytes', 'height', 'look', 'path'])
        a += 8 * len(l) + 2
        for _, _, w, h, look, path in l if n in ROOMS else ():
            for g in looks(look, path):
                pictures[(g, w, h)] = 1
            lists[look] = 1
            at = path + 5
            while MEM[at]:
                if word(at + 3):
                    lists[word(at + 3)] = 1
                at += 5
            paths[path] = at + 1 - path
    for b in sorted(lists):
        at = b + 3
        while word(at) and MEM[at + 2]:
            at += 3
        item('look/%04x' % b, 'look', b + 2, at + 2 - b - 2, first=1)
    for b in sorted(paths):
        item('path/%04x' % b, 'path', b + 1, paths[b] - 1, first=4)
    for (g, w, h) in sorted(pictures):
        item('monster/%04x_%dx%d' % (g, w * 8, h), 'bitmap', g, w * h, width_bytes=w, height=h)
    for g in [0x8948 + 32 * i for i in range(6)] + [0x8A08 + 32 * i for i in range(6)]:
        item('wilf/%04x' % g, 'bitmap', g, 32, width_bytes=2, height=16)
    with open(os.path.join(TOP, 'tools', 'map', 'map.json'), 'w') as f:
        f.write('[\n' + ',\n'.join(' ' + json.dumps(i) for i in ITEMS) + '\n]\n')
    print(len(ITEMS), 'items')


if __name__ == '__main__':
    main()
