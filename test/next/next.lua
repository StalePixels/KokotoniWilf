-- Reads the program's variables by name, from the link map, and does what the
-- Lua code in WILF_DO says at each frame. pinesy-harness runs it as a probe.
--   W.get(name, offset)   a byte of main memory     W.word(name, offset)
--   W.bytes(name, offset, length)                   W.put(name, value, offset)
--   W.say(format, ...)    a line in the log         W.t   the time in seconds
--   W.bank(page, name, offset)                    a byte of a 16K bank
--   W.page(page, offset, length)                    RAM of an 8K page
local pinesy = ...
local m = manager.machine
local cpu = m.devices[":maincpu"]
local mem = cpu.spaces["program"]
local out = assert(io.open(os.getenv("WILF_LOG"), "w"))
local address = {}
for l in io.lines(os.getenv("WILF_MAP")) do
    local n, a = l:match("^_(%w[%w_]*)%s+= %$(%x+)")
    if not n then n, a = l:match("^%w+_c__([%w_]+)%s+= %$(%x+)") end      -- a static
    if n then address[n] = tonumber(a, 16) end
end
W = { t = 0, frame = 0, m = m, cpu = cpu, mem = mem, address = address, pinesy = pinesy }
-- Main memory: pages 4 and 5 at 0x8000
function W.at(n, o) return assert(address[n], n) - 0x8000 + 4 * 0x2000 + 0x40000 + (o or 0) end
function W.bytes(n, o, len) return pinesy.ram_read(W.at(n, o), len) end
function W.get(n, o) return W.bytes(n, o, 1):byte() end
function W.word(n, o) local b = W.bytes(n, o, 2) return b:byte(1) + 256 * b:byte(2) end
function W.page(p, o, len) return pinesy.ram_read(0x40000 + p * 0x2000 + o, len) end
-- A variable of a 16K bank, from its first page
function W.bank(p, n, o) return W.page(p, assert(address[n], n) - 0xc000 + (o or 0), 1):byte() end
function W.put(n, v, o) mem:write_u8(address[n] + (o or 0), v) end
function W.say(...) out:write(string.format(...), "\n") out:flush() end
function W.type(s) pinesy.type(s) end
function W.stop() out:flush() m:exit() end
local act = assert(load(os.getenv("WILF_DO")))
notifier = emu.add_machine_frame_notifier(function()
    W.t = m.time:as_double()
    W.frame = W.frame + 1
    local ok, e = pcall(act)
    if not ok then W.say("ERR %s", e) act = function() end end
end)
