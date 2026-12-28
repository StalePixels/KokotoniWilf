"""What is in each room: the backdrops behind the free cells, the material of
each ink, and the things that have a material of their own.

A thing is (x0, y0, x1, y1, inks, kind, ramp, more): the cells that it is in,
both ends included, the inks of it, and how paint.py makes it."""

def over(a, b):
    return dict(list(a.items()) + list(b.items()))


CAVE = {0: 'cave', 1: 'cave', 5: 'water'}


def P(back, ink, things=(), **more):
    return dict(back=back, ink=ink, things=things, **more)


def plants(*places):
    return tuple((x, y, x, y, '6', 'body', 'straw') for x, y in places)


GREEN = ('ground', 'grass')
JUNGLE = ('ground', 'jungle')
RED = ('rock', 'rock')
BLUE = ('rock', 'cave')
SPIKE = ('body', 'pink')
DAWN = {1: 'dawn', 0: 'cave', 5: 'water', 4: 'lawn'}
DAY = {1: 'day', 0: 'hall', 5: 'water'}
DUSK = {1: 'dusk', 0: 'cave', 5: 'water', 4: 'lawn'}
SEA = {1: 'sea', 0: 'hold', 5: 'water', 7: 'gap', 2: 'gap'}
CITY = {1: 'city', 0: 'city', 5: 'water', 7: 'white', 4: 'lawn'}
TUBE = {0: 'tube', 1: 'wall', 5: 'poster', 6: 'sign', 7: 'gap'}
SPACE = {0: 'space', 1: 'space', 5: 'glass', 7: 'white'}
CAVERN = {0: 'cavern', 1: 'cavern', 6: 'warn', 5: 'plate', 7: 'white'}

ERA1 = {4: JUNGLE, 2: RED, 6: ('body', 'tan'), 1: BLUE, 3: SPIKE}
ERA2 = {4: GREEN, 2: ('bricks', 'brick'), 6: ('body', 'straw'), 1: BLUE, 3: SPIKE, 0: ('body', 'iron'), 7: ('bricks', 'grey')}
ERA3 = {4: GREEN, 2: ('bricks', 'brick'), 6: ('body', 'bone'), 1: BLUE, 3: SPIKE, 0: ('body', 'iron'), 5: ('body', 'steel')}
ERA4 = {4: GREEN, 2: ('planks', 'wood'), 6: ('body', 'gold'), 1: BLUE, 3: ('body', 'oak'), 0: ('body', 'iron'), 5: ('body', 'steel'), 7: ('flat', 'white')}
ERA5 = {4: GREEN, 2: ('metal', 'red'), 6: ('body', 'gold'), 1: ('metal', 'blue brick'), 3: ('body', 'purple'), 0: ('concrete', 'concrete'), 5: ('body', 'steel'), 7: ('flat', 'white')}
ERA6 = {4: ('body', 'moss'), 2: ('metal', 'red'), 6: ('body', 'gold'), 1: ('rock', 'moon'), 3: ('body', 'purple'), 0: ('rock', 'moon'), 5: ('body', 'steel'), 7: ('flat', 'white')}


def tree(x0, y0, x1, y1, t0, u0, t1, u1):
    return ((x0, y0, x1, y1, '4', 'leaves', 'leaf'), (t0, u0, t1, u1, '2', 'body', 'oak'))


PLACES = {
    1: P(DAWN, ERA1, ((0, 5, 4, 9, '4', 'body', 'green skin'), (28, 5, 29, 5, '6', 'body', 'bone'),
                      (27, 6, 29, 6, '2', 'body', 'straw')) + plants((6, 14), (27, 14)), hidden=2),
    2: P(DAWN, ERA1, ((26, 4, 31, 9, '4', 'body', 'green skin'),)),
    3: P(DAWN, ERA1, tree(11, 5, 20, 11, 14, 11, 18, 14) + plants((0, 4), (23, 14)), seed=4),
    4: P(CAVE, ERA1, ((15, 12, 17, 12, '2', 'body', 'red'), (19, 12, 21, 12, '6', 'body', 'bone')) + plants((4, 13))),
    5: P(DAWN, ERA1, plants((10, 14), (15, 14), (18, 14)), seed=2),
    6: P(CAVE, ERA1, ()),
    7: P(over(CAVE, {4: 'moss'}), ERA1, ()),
    8: P(CAVE, ERA1, ((19, 4, 25, 7, '6', 'body', 'tiger'), (9, 13, 12, 13, '6', 'body', 'bone'))),
    9: P(DAWN, ERA1, (), seed=6),
    10: P(DAWN, ERA1, ((9, 9, 13, 13, '6', 'mushroom', 'autumn'), (21, 9, 26, 13, '6', 'mushroom', 'autumn')), seed=3),
    11: P(CAVE, ERA1, ()),
    12: P(over(DAWN, {6: 'straw'}), ERA1, ((21, 10, 27, 10, '26', 'body', 'straw'), (21, 11, 27, 13, '23', 'hut', 'wood'), (1, 10, 5, 13, '3', 'body', 'pink'),
                       (17, 10, 20, 13, '3', 'body', 'pink')), seed=5),

    13: P(over(DAY, {0: 'day'}), ERA2, ((0, 1, 31, 11, '2', 'ship', 'wood'),), seed=1),
    14: P(DAY, ERA2, tree(20, 5, 28, 10, 21, 10, 27, 13) + ((7, 2, 11, 4, '0', 'body', 'iron'), (7, 5, 9, 7, '2', 'planks', 'oak')), seed=2),
    15: P(DAY, ERA2, ((3, 8, 28, 12, '2', 'planks', 'oak'), (0, 14, 1, 14, '2', 'planks', 'oak'), (11, 14, 11, 15, '2', 'planks', 'oak')), seed=3),
    16: P(DAY, ERA2, plants((7, 13), (14, 13), (16, 13)) + ((22, 4, 24, 7, '2', 'planks', 'oak'),), seed=4),
    17: P(DAY, over(ERA2, {2: RED}), tree(5, 2, 15, 8, 8, 8, 14, 13) + plants((17, 13), (24, 13)), seed=5),
    18: P(CAVE, over(ERA2, {2: ('planks', 'oak')}), ((0, 5, 3, 7, '3', 'cask', 'oak'),)),
    19: P(over(DAY, {0: 'cellar', 1: 'cellar'}), over(ERA2, {2: ('planks', 'oak')}),
          ((25, 3, 31, 5, '3', 'cask', 'oak'), (0, 10, 8, 13, '3', 'cask', 'oak'), (0, 14, 31, 14, '2', 'bricks', 'brick'),
           (0, 10, 0, 13, '2', 'bricks', 'brick'), (0, 0, 7, 0, '2', 'bricks', 'brick'), (13, 0, 31, 0, '2', 'bricks', 'brick'), (0, 0, 0, 4, '2', 'bricks', 'brick'))),
    20: P(CAVE, ERA2, ()),

    21: P(over(DUSK, {0: 'cellar'}), over(ERA3, {2: ('planks', 'oak')}),
          ((0, 15, 31, 15, '2', 'bricks', 'brick'), (14, 7, 18, 7, '3', 'body', 'magenta glass'), (19, 12, 22, 14, '2', 'body', 'oak'),
           (14, 13, 18, 14, '1', 'stones', 'grey'), (0, 0, 0, 6, '2', 'planks', 'wood'))),
    22: P(CAVE, ERA3, ()),
    23: P(CAVE, ERA3, ()),
    24: P(DUSK, over(ERA3, {2: RED}), ((0, 7, 9, 14, '07', 'sign', 'oak'),) + plants((10, 14), (11, 14), (23, 14)), seed=1),
    25: P(over(DUSK, {0: 'cellar', 1: 'cellar', 5: 'mortar'}), ERA3,
          ((8, 11, 14, 12, '2', 'planks', 'oak'), (9, 10, 11, 10, '3', 'body', 'magenta glass'), (12, 9, 13, 10, '6', 'body', 'steel'),
           (23, 0, 26, 2, '2', 'planks', 'oak'), (17, 5, 22, 10, '2', 'planks', 'oak'))),
    26: P(DUSK, over(ERA3, {2: RED}), ((5, 3, 11, 6, '6', 'body', 'autumn'),) + plants((17, 12), (18, 12), (25, 12)), seed=2),
    27: P(DUSK, ERA3, (), seed=3),
    28: P(over(DUSK, {2: 'moss'}), ERA3, ((1, 8, 5, 13, '5', 'body', 'steel'), (1, 8, 5, 13, '6', 'body', 'gold'), (9, 8, 14, 11, '0', 'body', 'purple'),
                       (10, 11, 14, 13, '2', 'body', 'flame'), (1, 12, 2, 13, '0', 'body', 'oak')), seed=4),

    31: P(SEA, ERA4, ((0, 0, 30, 15, '2', 'spar', 'wood'),), seed=1),
    32: P(SEA, over(ERA4, {2: RED}), ((4, 5, 7, 11, '2', 'spar', 'wood'), (6, 5, 8, 10, '0', 'body', 'slate')), seed=2),
    35: P(SEA, ERA4, ((0, 0, 30, 15, '2', 'spar', 'wood'),), seed=3),
    36: P(SEA, over(ERA4, {2: RED}), (), seed=4),
    37: P(SEA, ERA4, ((17, 12, 22, 14, '52', 'body', 'steel'),), seed=5),
    38: P(SEA, ERA4, ((11, 6, 16, 8, '5', 'cage', 'steel'), (16, 7, 19, 8, '3', 'body', 'iron'), (19, 7, 23, 8, '2', 'cask', 'oak'))),
    39: P(SEA, over(ERA4, {1: ('planks', 'wood')}), ((14, 0, 16, 3, '27', 'spar', 'wood'), (0, 8, 4, 10, '3', 'cask', 'oak')), seed=6),
    40: P(SEA, ERA4, ((14, 7, 18, 10, '6', 'body', 'gold'), (28, 13, 30, 14, '3', 'cask', 'oak')), seed=7),
    41: P(SEA, ERA4, ((17, 4, 19, 6, '6', 'body', 'iron'),), seed=5),
    42: P(SEA, ERA4, ((20, 1, 26, 6, '3', 'body', 'skin'), (20, 0, 26, 2, '6', 'body', 'iron'))),
    43: P(SEA, ERA4, ((3, 11, 8, 13, '5', 'cage', 'steel'), (8, 12, 9, 13, '3', 'cask', 'oak'))),
    44: P(over(SEA, {2: 'mortar'}), ERA4, ((1, 6, 6, 8, '0', 'bricks', 'grey'), (4, 5, 7, 5, '2', 'body', 'iron'), (17, 5, 22, 6, '5', 'body', 'steel')), seed=7),

    45: P(CITY, ERA5, ((3, 3, 7, 9, '07', 'concrete', 'slate'), (0, 10, 8, 14, '27', 'metal', 'red'), (0, 13, 8, 13, '0', 'flat', 'slate')), seed=1),
    46: P(CITY, over(ERA5, {5: ('water', 'cyan')}), ((2, 4, 4, 12, '0', 'bricks', 'grey'), (27, 4, 29, 12, '0', 'bricks', 'grey'), (30, 10, 31, 12, '2', 'body', 'paint red')), seed=2),
    47: P(CITY, ERA5, ((14, 6, 18, 13, '07', 'column', 'white'), (9, 12, 12, 13, '6', 'body', 'bronze'), (22, 12, 25, 13, '6', 'body', 'bronze')), seed=3),
    48: P(CITY, ERA5, ((0, 12, 3, 13, '6', 'body', 'bronze'), (0, 14, 3, 14, '5', 'body', 'grey'), (11, 10, 12, 14, '0', 'metal', 'slate'),
                       (12, 11, 14, 14, '5', 'body', 'cyan'), (22, 10, 25, 14, '2', 'metal', 'red')), seed=4),
    49: P(TUBE, ERA5, ((29, 6, 30, 8, '2', 'body', 'red'), (29, 7, 30, 8, '6', 'body', 'skin'), (0, 11, 31, 14, '2', 'platform', 'brick'),
                       (0, 0, 31, 11, '1', 'tiles', 'tile'))),
    50: P(TUBE, over(ERA5, {1: ('tiles', 'tile')}), ((7, 6, 26, 8, '2', 'pipe', 'paint red'), (8, 12, 25, 13, '2', 'pipe', 'paint red'))),
    51: P(over(TUBE, {4: 'door'}), over(ERA5, {1: ('tiles', 'tile'), 4: ('flat', 'moss'), 5: ('body', 'white'), 2: ('metal', 'grey')})),
    52: P(over(CITY, {0: 'night', 1: 'city', 2: 'glass'}), ERA5, ((0, 8, 2, 13, '2', 'metal', 'paint red'), (14, 11, 15, 13, '5', 'body', 'steel'),
                       (22, 0, 28, 1, '07', 'sign', 'slate')), seed=5),

    53: P(over(SPACE, {0: 'base', 2: 'panel', 6: 'gold', 4: 'moss', 3: 'purple'}), over(ERA6, {1: ('metal', 'steel')})),
    54: P(over(SPACE, {0: 'base', 7: 'white'}), over(ERA6, {1: ('metal', 'steel')}), ((7, 2, 28, 8, '2', 'pipe', 'paint red'),)),
    55: P(over(SPACE, {6: 'gold', 4: 'planet'}), ERA6, ((25, 1, 31, 8, '4', 'planet', 'planet'), (25, 1, 31, 8, '0', 'crater', 'planet'), (25, 8, 31, 13, '1', 'metal', 'steel')), seed=1),
    56: P(over(SPACE, {2: 'glass', 7: 'white'}), ERA6, ((0, 1, 18, 11, '2', 'metal', 'hull'),), seed=2),
    57: P(SPACE, ERA6, ((9, 11, 12, 14, '5', 'body', 'cyan'), (24, 11, 28, 14, '4', 'body', 'planet'), (12, 0, 30, 0, '4', 'metal', 'moss')), seed=3),
    58: P(over(SPACE, {2: 'red', 7: 'white'}), ERA6, ((15, 4, 16, 15, '2', 'rocket', 'white'), (15, 4, 16, 5, '4', 'body', 'red')), seed=4),
    59: P(SPACE, ERA6, ((15, 8, 24, 13, '4', 'body', 'moss'),), seed=5),
    60: P(SPACE, ERA6, ((6, 10, 18, 12, '6', 'body', 'gold'), (6, 12, 18, 14, '5', 'body', 'steel')), seed=6),
    61: P(over(CAVERN, {7: 'white', 2: 'red'}), ERA6, ((23, 2, 30, 2, '2', 'sign', 'red'), (25, 9, 26, 12, '2', 'body', 'red'),
                       (22, 12, 24, 14, '1', 'body', 'steel'), (25, 13, 30, 14, '5', 'metal', 'steel'), (26, 13, 30, 13, '4', 'body', 'moss'))),
    62: P(over(CAVERN, {5: 'cavern'}), ERA6, ((14, 0, 17, 7, '2', 'rocket', 'white'), (12, 8, 19, 8, '1', 'metal', 'steel'), (14, 8, 17, 14, '4', 'body', 'steel'))),
    63: P(over(CAVERN, {5: 'glass'}), ERA6, ((13, 9, 21, 13, '5', 'dome', 'cyan'), (15, 11, 18, 13, '2', 'body', 'red'))),
    64: P(CAVERN, ERA6, ((22, 9, 24, 13, '5', 'body', 'white'), (0, 10, 3, 13, '4', 'body', 'moss'))),
    65: P(over(CAVERN, {7: 'white', 4: 'glass'}), ERA6, ((12, 9, 25, 13, '4', 'dome', 'moss'), (24, 4, 30, 13, '57', 'metal', 'steel'), (0, 1, 5, 2, '2', 'metal', 'red'))),
    66: P(CAVERN, ERA6, ((1, 1, 31, 8, '2', 'metal', 'red'), (3, 2, 20, 10, '5', 'body', 'cyan'), (23, 9, 24, 13, '7', 'body', 'steel'))),
}
