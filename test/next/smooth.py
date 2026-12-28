#!/usr/bin/env python3
"""smooth.py [--60] [ROOM ...]: plays in the rooms with the most to do, and
counts the video frames that had no new picture. `frames` counts video frames
and `beat` counts pictures."""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LUA = '''
if W.t < 9 then return end
state = state or 0
if state == 0 and W.get("shown") == 1 then W.type("s") state = 1 since = W.t end
-- g: room, phase. things: x, y. From the room to the right, Wilf goes left into it
if state == 1 and W.t > since + 2.5 and W.get("g", 1) > 0 then
    W.put("g", %(room)d - 1) W.put("things", 1) W.put("things", 130, 1)
    W.type("z") state = 2
end
if state == 2 and W.get("g") == %(room)d and W.get("g", 1) > 0 then
    state = 3 since = W.t f0 = W.get("frames") b0 = W.bank(46, "beat") total, miss, most, run = 0, 0, 0, 0
    return
end
if state == 3 then
    local f, b = W.get("frames"), W.bank(46, "beat")
    if f ~= f0 then
        total = total + ((f - f0) & 255)
        if b == b0 then run = run + 1 miss = miss + 1 else run = 0 end
        if run > most then most = run end
        f0, b0 = f, b
    end
    if W.t > since + 12 then
        W.say("room %%d: %%d frames, %%d without a new picture, %%d in a row at most, monsters %%d", W.get("g"), total, miss, most, W.get("g", 2))
        W.stop() state = 4
    end
end
'''
args = [a for a in sys.argv[1:] if a.isdigit()]
bad = 0
for r in args or ['47', '2', '25']:
    text = subprocess.run([os.path.join(HERE, 'next.sh'), 'smooth' + r, '40', LUA % {'room': int(r)}, 'keytiming 1 0.1 0.1'],
                          capture_output=True, text=True, env=dict(os.environ, WILF_60='1' if '--60' in sys.argv else '')).stdout
    print(text.strip() or 'room %s: nothing' % r)
    m = re.search(r'(\d+) without', text)
    bad += not m or int(m[1]) > 20
sys.exit(bad != 0)
