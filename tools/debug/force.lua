-- Messages play reaches only through a hardware fault, or never (docs/re/qa-tour.md). tools/tour.py loads this between
-- warp.lua and tour.lua for the rows of tour.tsv that set T_FORCE = "name".
local ffi = require("ffi")
local ram = PCSX.getMemPtr()
local function r16(a) return ffi.cast("uint16_t*", ram + (a % 0x200000))[0] end
local function w16(a, v) ffi.cast("uint16_t*", ram + (a % 0x200000))[0] = v end
local function r32(a) return ffi.cast("uint32_t*", ram + (a % 0x200000))[0] end
local function w32(a, v) ffi.cast("uint32_t*", ram + (a % 0x200000))[0] = v end

-- Run fn(registers) before the instruction at pc, only while that module's code is loaded there.
local function at(pc, opcode, fn)
  L.on_exec(pc, function()
    if r32(pc) == opcode then fn(PCSX.getRegisters().GPR.n) end
  end)
end

local forced = {
  -- OPEN.EXE: the two slots' "card present" flags, just before the status line is chosen
  nocard = function() at(0x80057328, 0x84420008, function() w16(0x80069F82, 0); w16(0x80069F84, 0) end) end,
  -- OPEN.EXE: a successful read closes the screen in the same frame, before its message is drawn. Keep the screen.
  loaded = function() at(0x80057E48, 0x84A20000, function() w16(0x80069F94, 0) end) end,
  -- OPEN.EXE: result of the card read and of the save's message, 0 = success. The read runs, then its result is replaced.
  loadfail = function() at(0x80059264, 0x3C018007, function(r) r.v0 = 0xFFFFFFFF end) end,
  savefail = function() at(0x8005A28C, 0x14400035, function(r) r.v0 = 1 end) end,
  -- OPEN.EXE: any ten letters are a valid password, which adds the "Start Game" prompt
  password = function() at(0x8002D050, 0x8C6336FC, function(r) r.v0 = 0 end) end,
  -- Q10.EXE launch mode 3: the attract demo
  demo = function()
    local log = L.log
    function L.log(s)
      log(s)
      if s:sub(1, 9) == "WARP_EXE " then w32(0x8001AE00, 3) end
    end
  end,
  -- Q10.EXE character select, mode 2 (no caller passes it): only SwordShield can be chosen
  unavailable = function() at(0x800AEDD4, 0x27BDFFC8, function(r) if r.a0 == 0 then r.a0 = 2 end end) end,
}
-- CRT.EXE audio test: show four date glyphs in place of the frequency's first digits, at their own size
local function stamps(first)
  return function()
    at(0x8009195C, 0xA4240000, function(r) r.a0 = first + r16(r.s8 + 0x20) end)
    at(0x80091928, 0xA4230000, function(r) r.v1 = 3 end)
    at(0x800919B4, 0xA4230000, function(r) r.v1 = 0x1000 end)
    at(0x800919E0, 0xA4230000, function(r) r.v1 = 0x1000 end)
    L.on_frame(function() if r32(0x8009195C) == 0xA4240000 then w16(0x801BAF8C + 5 * 0x44, 1) end end) -- decimal point off
  end
end
forced.stamps1 = stamps(0x4F)  -- year, month, day, hour
forced.stamps2 = stamps(0x53)  -- minute, second, filmed (2)
forced.stamps3 = stamps(0x55)  -- filmed (2), edited (2)

local run = forced[T_FORCE] or error("force.lua: unknown T_FORCE " .. tostring(T_FORCE))
run()
