#!/usr/bin/env python3
"""sound.py: the three tones of a new room. Adds up the time that the speaker is
on, from the levels that the interrupt makes for the DAC, and compares it with
the original's loop: for k from a count to 1, 24k + 99 T-states on, then as many
off. No sound card is used."""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LUA = '''
if W.t < 9 or W.get("shown") ~= 1 and not game then return end
if not game then W.type("n") game = true last = W.get("frames") sum = 0 n = 0 on = false return end
if W.get("g") ~= 1 then last = W.get("frames") return end
local f = W.get("frames")
if f == last or quiet then return end
last = f
local b = W.bytes("levels", 0, W.word("lines")) local s = 0
for i = 1, #b do s = s + b:byte(i) - 128 end
if s > 0 then on = true n = n + 1 sum = sum + s
elseif on then quiet = true W.say("frames %d on %d", n, sum * 4) W.stop() end
'''
want = sum(24 * k + 99 for c in (100, 30, 75) for k in range(1, c + 1))
text = subprocess.run([os.path.join(HERE, 'next.sh'), 'sound', '30', LUA], capture_output=True, text=True).stdout
m = re.search(r'frames (\d+) on (\d+)', text)
if not m:
    sys.exit('nothing: ' + text[-300:])
on = int(m[2])
print('the speaker is on for %d T-states in %s frames, the original for %d' % (on, m[1], want))
sys.exit(abs(on - want) > want * 0.03)
