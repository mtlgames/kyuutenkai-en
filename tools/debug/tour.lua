-- QA tour driver, loaded after warp.lua by tools/tour.py. It plays T_ROUTE and shoots T_SHOTS counted from the frame
-- the warp lands (from power-on without a SCENE), then ends the run, so no run waits out a fixed frame budget.
--
--   T_ROUTE = {{frames, "buttons"}, ...}    T_SHOTS = {frame, ...}, ascending
--   T_POKE  = {{frame, address, value16}, ...}
local ffi = require("ffi")
local ram = PCSX.getMemPtr()
local function w16(a, v) ffi.cast("uint16_t*", ram + (a % 0x200000))[0] = v end

local base = not SCENE and 0 or nil
local function start()
  for _, s in ipairs(T_ROUTE or {}) do L.press(s[2], s[1]) end
end
if base then start() end

local log = L.log
function L.log(s)
  log(s)
  if not base and s:sub(1, #SCENE + 6) == "WARP " .. SCENE .. " " then
    base = L.frame
    start()
  end
end

local shot = 1
L.on_frame(function(n)
  if not base then return end
  for _, p in ipairs(T_POKE or {}) do
    if n == base + p[1] then w16(p[2], p[3]) end
  end
  while T_SHOTS[shot] and n >= base + T_SHOTS[shot] do
    L.shot(string.format("t%05d.png", T_SHOTS[shot]))
    shot = shot + 1
  end
  if not T_SHOTS[shot] then log("TOUR_DONE"); L.stop() end
end)
