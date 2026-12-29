-- Debug only. Use OPEN's own GsSPRITE list to view uncommon fragments,
-- or display the actual SC title one fullwidth cell at a time.
local ffi = require("ffi")
local ram = PCSX.getMemPtr()
local function file(name)
  local f = assert(io.open(ROOT .. "work/qa/marker/" .. name, "rb"))
  local data = f:read("*a")
  f:close()
  return data
end
local page = file(VIEW .. ".bin")
local sprites = file(VIEW .. ".spr")
assert(#page == 32768 and #sprites % 36 == 0)
local start, loaded, shown
L.on_exec(0x8001c000, function()
  start = PCSX.getRegisters().GPR.n.a1 % 0x200000
end)
L.on_exec(0x8001c198, function()
  if not start then return end
  local stop = PCSX.getRegisters().GPR.n.a1 % 0x200000
  -- Only intercept the upload of the wood-grain memory.psp sheet.
  if stop-start == 32768 and ffi.string(ram+start, 8) == "\0\0xwww\136\136" then
    ffi.copy(ram+start, page, #page)
    L.log("VIEW_TEXTURE " .. VIEW)
    loaded = true
  end
end)

-- Just before OPEN loads the sprite count. The same code path then
-- submits each 36-byte entry via GsSortSprite at 80027618.
L.on_exec(0x800275b8, function()
  if not loaded or L.frame < 1410 then return end
  local base = ffi.cast("uint32_t*", ram+0x68fbc)[0] % 0x200000
  assert(base == 0x180004)
  ffi.copy(ram+base, sprites, #sprites)
  if VIEW == "save_title" then
    local header = ffi.string(ram+0x1a9e4, 68)
    assert(header:sub(1,4) == "SC\19\1")
    local lookup = file("title_chars.bin")
    for i=0,30 do
      local pair = header:sub(5+2*i, 6+2*i)
      local p = assert(lookup:find(pair, 1, true))
      assert(p%2 == 1)
      ram[base+36*i+14] = (p-1)/2*8
    end
  end
  ffi.cast("uint16_t*", ram+0x6aebc)[0] = #sprites/36
  if not shown then L.log("VIEW_SHOWN " .. VIEW); shown = true end
end)
