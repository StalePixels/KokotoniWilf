#!/usr/bin/env python3
"""pictures.py [ROOM ...]: Layer 2 on the Next beside art/room/NN.png, every
pixel and its colour. Needs the build of lockstep.py."""
import os
import subprocess
import sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(os.path.dirname(HERE))
LUA = '''
if W.t < 9 then return end
if not typed then
    if W.get("shown") == 1 then
        typed = true
        W.put("test_room", %d) W.put("test_x", 120) W.put("test_y", 120)
        W.type("s")
    end
    return
end
if W.word("test_phase") > 0 then
    W.pinesy.layer2("room")
    W.say("shown %%d", W.get("shown"))
    W.stop()
end
'''
bad = 0
for n in [int(a) for a in sys.argv[1:]] or [1, 6, 46]:
    out = os.path.join(TOP, 'build', 'test', 'next', 'picture%d' % n)
    log = subprocess.run([os.path.join(HERE, 'next.sh'), 'picture%d' % n, '40', LUA % n], capture_output=True, text=True,
                         env=dict(os.environ, WILF_BUILD='build/lockstep/debug')).stdout
    files = [os.path.join(d, f) for d, _, l in os.walk(out) for f in l if f == 'dump-room-ram.bin']
    if not files:
        print('room %d: no picture. %s' % (n, log[-200:]))
        bad += 1
        continue
    ram = np.frombuffer(open(files[0], 'rb').read(), np.uint8)[:32768].reshape(128, 256)
    want = np.array(Image.open(os.path.join(TOP, 'art', 'room', '%02d.png' % n)).convert('RGB'))
    table = {}
    wrong = 0
    # one index has one colour, and the other way round
    for i in np.unique(ram):
        c = np.unique(want[ram == i], axis=0)
        wrong += len(c) != 1
        table.setdefault(tuple(c[0]), []).append(int(i))
    wrong += sum(len(v) != 1 for v in table.values())
    print('room %d: %s, %d colours' % (n, 'DIFFERENT' if wrong else 'the same', len(table)))
    bad += wrong != 0
sys.exit(bad != 0)
