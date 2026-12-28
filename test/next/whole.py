#!/usr/bin/env python3
"""whole.py [items] [end] [lives] [missing] [download]: the program as a player
gets it, from the title to each of its ends. The script puts Wilf beside the
things that he needs, and the program does the rest.

items     the last piece of the first time opens the gate, and the gate goes to 1066
end       the last piece and the last gate, the last page, and the title again
lives     six deaths, and the title again
missing   no tape on the card, and no WiFi
download  no tape on the card. The program gets it from the server, in real time"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(os.path.dirname(HERE))
TAPE = open(os.path.join(TOP, 'original', 'KOKOTONI.TAP'), 'rb').read()
G = dict(room=0, phase=1, items=13, lives=14, gate=15, era=19)

LUA = '''
if not co then
    local function g(n, v) if v then W.put("g", v, n) else return W.get("g", n) end end
    local function wait(f, s) local e = W.t + (s or 10) while not f() do if W.t > e then W.say("FAILED: waited for %%s", tostring(what)) W.stop() end coroutine.yield() end end
    local function room(n)
        what = "room " .. n
        g(0, n - 1) W.put("things", 1) W.put("things", 130, 1) g(7, 0)
        wait(function() if not W.pinesy.typing() then W.type("z") end return g(0) == n and g(1) > 0 end)
    end
    local at = { %(items)s }
    local function to_item(n) W.put("things", at[n][1]) W.put("things", at[n][2], 1) end
    co = coroutine.create(function()
        what = "the title" wait(function() return W.t > 8 and W.get("shown") == 1 and g(0) == 2 end, 25)
        W.say("title at %%.1f", W.t)
        what = "a game" W.type("n") wait(function() return g(0) == 1 and g(1) > 0 end)
        W.say("game: %%d lives, %%d items", g(14), g(13))
        %(steps)s
        W.say("DONE") W.stop()
    end)
end
local ok, e = coroutine.resume(co)
if not ok then W.say("ERR %%s", e) end
'''
STEPS = {
    'items': ('''
        g(13, 11) room(1) to_item(1)
        what = "the item" wait(function() return g(13) == 12 end)
        W.say("item: %d, gate %d", g(13), g(15))
        room(3) to_item(3)
        what = "the gate" wait(function() return g(19) == 1 end)
        W.say("gate: time %d, room %d, gate %d", g(19), g(0), g(15))
        what = "the new time" wait(function() return g(0) == 13 and g(1) > 0 end)
        W.pinesy.layer2("time")
        W.say("play in room %d", g(0))''', 40),
    'end': ('''
        g(13, 61) g(19, 5) room(53) to_item(53)
        what = "the item" wait(function() return g(13) == 62 end)
        W.say("item: %d, gate %d", g(13), g(15))
        room(57) to_item(57)
        what = "the last page" wait(function() return g(16) == 1 and g(2) == 0 end)
        local e = W.t + 4 while W.t < e do coroutine.yield() end
        W.say("last page")
        W.pinesy.layer2("page")
        what = "the title" W.type("n") wait(function() return g(0) == 2 and g(16) == 0 end)
        W.say("title")''', 42),
    'lives': ('''
        for n = 5, 0, -1 do
            what = "death " .. n
            wait(function() if g(1) > 0 and g(14) == n + 1 then W.put("things", 115) W.put("things", 92, 1) end return g(14) == n end)
            W.say("%d lives", g(14))
        end
        what = "the title" wait(function() return g(0) == 2 end)
        W.say("title")''', 48),
}


def run(name, seconds, lua, **more):
    env = dict(os.environ, BUILD_TYPE=os.environ.get('BUILD_TYPE', 'release'), **more)
    return subprocess.run([os.path.join(HERE, 'next.sh'), 'whole-' + name, str(seconds), lua, 'keytiming 1 0.1 0.1'],
                          env=env, capture_output=True, text=True).stdout.strip()


def items():
    o = []
    for r in range(1, 67):
        row, col = TAPE[7052 + 0x6208 - 0x5E25 + (r - 1) * 4:][:2]
        o.append('{%d,%d}' % (max(9, min(236, col * 8 - 4)), min(172, max(66, 179 - row * 8))) if row < 16 else '{0,0}')
    return ','.join(o)


SEEN = '''
if W.t > %d and not done then
    done = true
    local t = W.page(11, 0x0000, 80 * 32) local s = "" for i = 1, #t do local c = t:byte(i) s = s .. ((c > 32 and c < 127) and string.char(c) or (c == 32 or c == 0) and " " or "") end
    W.say("%%s", (s:gsub("%%s+", " "))) W.stop()
end'''


def main():
    bad = 0
    for name in sys.argv[1:] or ['items', 'end', 'lives', 'missing', 'download']:
        if name in STEPS:
            steps, seconds = STEPS[name]
            text = run(name, seconds, LUA % dict(items=items(), steps=steps))
            good = text.endswith('DONE')
        elif name == 'missing':
            text = run(name, 30, SEEN % 28, WILF_NO_TAPE='1', WILF_NO_WIFI='1')
            good = 'ENTER' in text
        else:
            text = run(name, 45, '''
if not done and W.t > 8 and W.get("shown") == 1 and W.get("g") == 2 then done = true W.say("title at %.1f", W.t) W.stop() end''',
                       WILF_NO_TAPE='1', WILF_NETWORK='1', LIMIT='100')
            good = 'title' in text
        print('%s: %s\n  %s' % (name, 'good' if good else 'FAILED', text.replace('\n', '\n  ')))
        bad += not good
    sys.exit(bad != 0)


if __name__ == '__main__':
    main()
