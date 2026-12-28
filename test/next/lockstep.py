#!/usr/bin/env python3
"""lockstep.py [ROOM ...]: the rules as the Next runs them beside the rules on
this computer, which compare.c has compared with the original. Both get the same
keys. Needs a build with the test keys:

    make BUILD_DIR=build/lockstep DEFINES=-DWILF_TEST"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(os.path.dirname(HERE))
PHASES = 400
LUA = '''
if W.t < 9 then return end
if not started then
    if not typed and W.word("test_phase") == 0 and W.get("shown") == 1 then
        typed = true
        W.put("test_room", %d) W.put("test_x", 120) W.put("test_y", 120)
        W.put("test_seed", %d) W.put("test_seed", 0, 1) W.put("test_seed", 0, 2) W.put("test_seed", 0, 3)
        W.type("s")
    end
    if W.word("test_phase") > 0 then started = 0 end
    return
end
local n = W.word("test_phase")
if n > started and W.get("test_go") == 0 then
    started = n
    local h = W.bytes("things", 0, 72):gsub(".", function(c) return string.format("%%02x", c:byte()) end)
    local s = W.bytes("g", 0, 20):gsub(".", function(c) return string.format("%%02x", c:byte()) end)
    W.say("%%d %%s %%s", n, s, h)
    if n >= %d then W.stop() return end
    W.put("test_go", 1)
end
'''


def clean(line):
    """The last places of a thing that is not drawn yet mean nothing."""
    n, g, things = line.split()
    t = [things[i:i + 24] for i in range(0, len(things), 24)]
    t = [x[:4] + '....' + x[8:12] + '....' + x[16:] if x[22:] == '02' else x for x in t]
    most = int(g[4:6], 16) + 1
    return ' '.join([n, g] + t[:most])


def main():
    host = os.path.join(TOP, 'build', 'test', 'ours')
    os.makedirs(os.path.dirname(host), exist_ok=True)
    subprocess.run(['cc', '-O2', '-DRULES_HOST', '-I' + os.path.join(TOP, 'src'), '-o', host, os.path.join(HERE, 'ours.c')]
                   + [os.path.join(TOP, 'src', 'rules', f) for f in ('rules.c', 'room.c', 'state.c')], check=True)
    bad = 0
    for room in [int(a) for a in sys.argv[1:]] or [1, 14, 47]:
        env = dict(os.environ, WILF_BUILD='build/lockstep/debug')
        a = subprocess.run([os.path.join(HERE, 'next.sh'), 'lockstep%d' % room, '60', LUA % (room, room, PHASES)],
                           env=env, capture_output=True, text=True).stdout.split('\n')
        a = [l for l in a if l and l[0].isdigit()]
        b = subprocess.run([host, os.path.join(TOP, 'original', 'KOKOTONI.TAP'), str(room), str(PHASES)],
                           capture_output=True, text=True).stdout.split('\n')
        n = 0
        for x, y in zip(a, b):
            x, y = clean(x), clean(y)
            if x != y:
                print('room %d differs\n  Next  %s\n  here  %s' % (room, x, y))
                bad += 1
                break
            n += 1
        else:
            print('room %d: the same in %d phases' % (room, n))
            bad += n < 50
    sys.exit(bad != 0)


if __name__ == '__main__':
    main()
