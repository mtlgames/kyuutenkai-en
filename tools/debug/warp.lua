-- Debug warp for Kyuutenkai (PS1, SLPS-00031): from a cold boot, intercept PSX.EXE's module loader or wait
-- for a safe RAM state, apply the scene's RAM writes/inputs, and verify SCENE_FLAG == SCENE_VAL.
--
-- Usage:
--   python -X utf8 tools/skill.py emu.py "rom/Kyuutenkai (Japan).cue" --out work/qa/warp --debugger \
--       --script tools/debug/warp.lua --var "SCENE='q10_boss1_card'" --frames 2400 --smoke
--
-- Options (--var NAME=VAL):
--   GOD=1        Pin remaining balls (9) and boss timer (0xB7F) during Q10 gameplay
--   NOENC=1      Freeze boss countdown timer (0xB7F) during Q10 boss stages
--   FAST=1       Force Fast ball speed (0x1800) and high bonus multiplier
--   MEM_MSG=N    Dialog viewer for OPEN.EXE memory.psp (0=select, 1=save prompt, 2=load prompt)
--   CRT_CARD=N   Card viewer for CRT.EXE video title cards (1..12 -> title_01.tim..title_12.tim)
--   CREDIT_Y=N   Override the selected credit sheet's scroll origin in pixels
--   DEBUG_MENU=1 Enable Q10.EXE built-in DEBUG MENU (SELECT) after stage CD load finishes
--
-- scene_states.py regen passes SCENE_FLAG / SCENE_VAL: logs "SCENE_OK <scene>" / "SCENE_FAIL <scene>"
-- whenever peek(SCENE_FLAG) == SCENE_VAL flips; the last logged mark must be SCENE_OK.

local ffi = require("ffi")
local mem = PCSX.getMemPtr()

local function peek(a) return mem[a % 0x200000] end
local function poke(a, v) mem[a % 0x200000] = v % 256 end
local function r16(a) return ffi.cast("uint16_t*", mem + (a % 0x200000))[0] end
local function w16(a, v) ffi.cast("uint16_t*", mem + (a % 0x200000))[0] = v % 0x10000 end
local function r32(a) return ffi.cast("uint32_t*", mem + (a % 0x200000))[0] end
local function w32(a, v) ffi.cast("uint32_t*", mem + (a % 0x200000))[0] = v end
local function wstr(a, s)
  for i = 1, #s do poke(a + i - 1, s:byte(i)) end
  poke(a + #s, 0)
end

-- PROJECT 1: safe-state addresses (PSX.EXE resident switcher 0x80010CA4; per-EXE ready checks below)
local PSX_SWITCH_PC   = 0x80010CA4 -- resident PSX.EXE: reads next EXE name from 0x8001AE80
local Q10_START_PC    = 0x8004123C -- Q10.EXE right after devkit cookie check (opcode 0x3C02800E)
local OPEN_MEMUI_PC   = 0x800558B8 -- OPEN.EXE memory.psp dialog handler (opcode 0x27BDFFD8)
local CRT_LOADTIM_PC  = 0x80093D14 -- CRT.EXE 4bpp TIM loader (opcode 0x27BDFF78)
local OPEN_STRUCT_PTR = 0x800636FC -- deterministic heap ptr 0x8018F324
local END_STRUCT_PTR  = 0x8004CF90 -- deterministic heap ptr 0x8018A038

-- PROJECT 2: scene definitions (cold-boot target EXE + startup state + in-EXE action)
local SCENES = {
  -- OPEN.EXE (12 scenes)
  open_memcard      = { exe = "OPEN.EXE", open_mode = "memcard" },
  open_memcard_save = { exe = "OPEN.EXE", open_mode = "memcard", mem_msg = 1 },
  open_memcard_load = { exe = "OPEN.EXE", open_mode = "memcard", mem_msg = 2 },
  open_story        = { exe = "OPEN.EXE", open_cycle = 0 },
  open_bio_sword    = { exe = "OPEN.EXE", open_cycle = 1, bio = 0 },
  open_bio_yuki     = { exe = "OPEN.EXE", open_cycle = 1, bio = 1 },
  open_bio_mido     = { exe = "OPEN.EXE", open_cycle = 1, bio = 2 },
  open_title        = { exe = "OPEN.EXE", open_cycle = 0, title_action = "title" },
  open_title_speed  = { exe = "OPEN.EXE", open_cycle = 0, title_action = "speed" },
  open_title_play   = { exe = "OPEN.EXE", open_cycle = 0, title_action = "play" },
  open_password     = { exe = "OPEN.EXE", open_cycle = 0, title_action = "password" },
  open_ranking      = { exe = "OPEN.EXE", open_cycle = 2, title_action = "ranking" },

  -- Q10.EXE (21 scenes)
  q10_charsel_sword = { exe = "Q10.EXE", player = -1, csel_idx = 0 },
  q10_charsel_yuki  = { exe = "Q10.EXE", player = -1, csel_idx = 1 },
  q10_charsel_mido  = { exe = "Q10.EXE", player = -1, csel_idx = 2 },
  q10_main_sword    = { exe = "Q10.EXE", player = 0, q10_action = "main" },
  q10_main_yuki     = { exe = "Q10.EXE", player = 1, q10_action = "main" },
  q10_main_mido     = { exe = "Q10.EXE", player = 2, q10_action = "main" },
  q10_pause         = { exe = "Q10.EXE", player = 0, q10_action = "pause" },
  q10_bonus         = { exe = "Q10.EXE", player = 0, q10_action = "bonus" },
  q10_boss1_card    = { exe = "Q10.EXE", player = 0, q10_action = "boss_card", boss = 1 },
  q10_boss1         = { exe = "Q10.EXE", player = 0, direct_stage = 1, q10_action = "boss_direct" },
  q10_boss2_card    = { exe = "Q10.EXE", player = 0, q10_action = "boss_card", boss = 2 },
  q10_boss2         = { exe = "Q10.EXE", player = 0, direct_stage = 2, q10_action = "boss_direct" },
  q10_boss3_card    = { exe = "Q10.EXE", player = 0, q10_action = "boss_card", boss = 3 },
  q10_boss3         = { exe = "Q10.EXE", player = 0, direct_stage = 3, q10_action = "boss_direct" },
  q10_boss4_card    = { exe = "Q10.EXE", player = 0, q10_action = "boss_card", boss = 4 },
  q10_boss4         = { exe = "Q10.EXE", player = 0, direct_stage = 4, q10_action = "boss_direct" },
  q10_boss5_card    = { exe = "Q10.EXE", player = 0, q10_action = "boss_card", boss = 5 },
  q10_boss5         = { exe = "Q10.EXE", player = 0, direct_stage = 5, q10_action = "boss_direct" },
  q10_boss_timeover = { exe = "Q10.EXE", player = 0, q10_action = "boss_timeover", boss = 1 },
  q10_boss_clear    = { exe = "Q10.EXE", player = 0, q10_action = "boss_clear", boss = 1 },
  q10_gameover      = { exe = "Q10.EXE", player = 0, q10_action = "gameover" },
  q10_campaign_pw   = { exe = "Q10.EXE", player = 0, q10_action = "ranking" },

  -- END.EXE (4 scenes)
  end_story         = { exe = "END.EXE", end_action = "story" },
  end_credits1      = { exe = "END.EXE", end_action = "credits1" },
  end_credits2      = { exe = "END.EXE", end_action = "credits2" },
  end_epilogue      = { exe = "END.EXE", end_action = "epilogue" },

  -- CRT.EXE (7 scenes; pass --var CRT_CARD=1..12 with crt_title_card for any of the 12 cards)
  crt_start1        = { exe = "CRT.EXE", crt_action = "start1" },
  crt_start2        = { exe = "CRT.EXE", crt_action = "start2" },
  crt_start3        = { exe = "CRT.EXE", crt_action = "start3" },
  crt_select        = { exe = "CRT.EXE", crt_action = "select" },
  crt_audio         = { exe = "CRT.EXE", crt_action = "audio" },
  crt_title_menu    = { exe = "CRT.EXE", crt_action = "title_menu" },
  crt_title_card    = { exe = "CRT.EXE", crt_action = "title_card" },
}

local cfg = (SCENE and SCENE ~= "") and SCENES[SCENE] or nil
if SCENE and SCENE ~= "" and not cfg then
  error("warp.lua: unknown scene " .. tostring(SCENE))
end

local warped = (cfg == nil) -- no SCENE: only cheats and SCENE_FLAG check (--sav-cases)
local exe_injected = false
local q10_inited = false
local stage_step = 0
local step_frame = 0
local last_ok = nil

-- PROJECT 3: module switch & startup hooks (registered at load time as PCSX-Redux requires)
if DEBUGGER and cfg then
  L.on_exec(PSX_SWITCH_PC, function()
    if exe_injected then return end
    exe_injected = true
    wstr(0x8001AE80, cfg.exe)
    if cfg.exe == "OPEN.EXE" and cfg.open_cycle ~= nil then
      -- Pre-initialize shared RAM so OPEN.EXE skips the memory card select screen into target mode
      w32(0x8001A9E0, 0x51313055) -- "U01Q" shared-RAM init magic
      w16(0x8001ADC8, 1)          -- memcard select done
      w16(0x8001ADCA, 0xFFFF)     -- no memory card (-1) unless a card is mounted
      w16(0x8001ADCC, cfg.open_cycle)
      w16(0x8001ADFA, 0)
    elseif cfg.exe == "Q10.EXE" then
      w32(0x8001ADFC, 1)          -- shared info initialized
      w32(0x8001AE00, 0)          -- launch mode 0 = New Game
      w16(0x8001ADCA, 0)          -- pretend card 1 selected so Pause shows SAVE
      w16(0x8001ADF4, 0)          -- ball speed Fast
    end
    L.log("WARP_EXE " .. SCENE .. " -> " .. cfg.exe .. " frame " .. L.frame)
  end)

  if cfg.exe == "Q10.EXE" then
    L.on_exec(Q10_START_PC, function()
      if q10_inited then return end
      if r32(Q10_START_PC) == 0x3C02800E then
        q10_inited = true
        w16(0x800D65E4, cfg.player < 0 and 0xFFFF or cfg.player)
        w16(0x800D7C2C, cfg.direct_stage or 0xFFFF) -- -1 = normal CD stage progression; >=0 = direct stage boot
        L.log("WARP_Q10_INIT " .. SCENE .. " player=" .. tostring(cfg.player) .. " frame " .. L.frame)
      end
    end)
  end

  if cfg.exe == "OPEN.EXE" and (cfg.mem_msg or MEM_MSG) then
    local want_msg = cfg.mem_msg or MEM_MSG
    L.on_exec(OPEN_MEMUI_PC, function()
      if r32(OPEN_MEMUI_PC) == 0x27BDFFD8 then
        local regs = PCSX.getRegisters()
        if regs.GPR.n.a0 == 0 then
          w16(0x8001ADCA, 0) -- card 1 slot
          regs.GPR.n.a0 = want_msg
        end
      end
    end)
  end

  if cfg.exe == "CRT.EXE" and CRT_CARD then
    L.on_exec(CRT_LOADTIM_PC, function()
      if r32(CRT_LOADTIM_PC) == 0x27BDFF78 then
        local regs = PCSX.getRegisters()
        if regs.GPR.n.a0 == 14 then
          regs.GPR.n.a0 = 13 + math.max(1, math.min(12, tonumber(CRT_CARD)))
        end
      end
    end)
  end
end

-- PROJECT 4: opt-in cheats, applied every frame when Q10.EXE is active
local function cheats()
  if r32(Q10_START_PC) ~= 0x3C02800E then return end
  if GOD then
    w16(0x800D6704, 9)       -- pin remaining balls = 9
    w16(0x800D663C, 0x0B7F)  -- pin boss timer
  elseif NOENC then
    w16(0x800D663C, 0x0B7F)
  end
  if FAST then
    w32(0x800D93CC, 0x1800)  -- fast ball speed
    w16(0x800D9324, 5)       -- bonus mult
  end
  if DEBUG_MENU and peek(0x800D581C) == 0xFF then
    poke(0x800D92CC, 0xFF)   -- enable DEBUG MENU only after stage CD loads
  end
end

-- Per-EXE scene drivers (run from L.on_frame)
local function drive_open(n)
  local s = r32(OPEN_STRUCT_PTR)
  if s ~= 0x8018F324 then return end
  local mode = r16(s + 0x10)

  if cfg.open_mode == "memcard" then
    local want_st = (cfg.mem_msg or MEM_MSG) and 2 or 4
    if not warped and r16(0x80069F74) >= want_st then
      warped = true
      L.log("WARP " .. SCENE .. " frame " .. n)
    end
    return
  end

  if cfg.open_cycle == 0 and not cfg.title_action then -- opening story
    if not warped and mode == 1 then
      warped = true
      L.log("WARP " .. SCENE .. " frame " .. n)
    end
    return
  end

  if cfg.open_cycle == 1 then -- character bios (mode 3)
    if mode == 3 and stage_step == 0 then
      if r16(s + 0x12) >= 20 then
        w16(s + 0x2D0, cfg.bio)
        stage_step = 1
        warped = true
        L.log("WARP " .. SCENE .. " bio=" .. cfg.bio .. " frame " .. n)
      end
    end
    return
  end

  if cfg.title_action == "ranking" then -- open_cycle = 2 enters blocking Attract Score Ranking (s+0x298 == 1)
    if not warped and r16(s + 0x298) == 1 then
      warped = true
      L.log("WARP " .. SCENE .. " frame " .. n)
    end
    return
  end

  if cfg.title_action then -- title & submenus: skip opening story (mode 1 -> mode 2) with START
    if mode == 1 and stage_step == 0 then
      if r16(s + 0x16) >= 0x40 then
        L.press("start", 6); L.press("-", 30)
        stage_step = 1
        step_frame = n + 40
      end
      return
    end
    if mode == 2 then
      local active = r16(s + 0x26E)
      if stage_step <= 1 and n >= step_frame then
        if r16(s + 0x16) >= 0x80 then
          if active == 0 then L.press("start", 6); L.press("-", 30) end
          stage_step = 2
          step_frame = n + 45
        end
      elseif stage_step == 2 and n >= step_frame and active == 1 then
        local act = cfg.title_action
        if act == "title" then
          stage_step = 99; warped = true; L.log("WARP " .. SCENE .. " frame " .. n)
        elseif act == "speed" then
          L.press("circle", 6); L.press("-", 30)
          stage_step = 3; step_frame = n + 45
        elseif act == "play" then
          L.press("circle", 6); L.press("-", 36); L.press("circle", 6); L.press("-", 36)
          stage_step = 3; step_frame = n + 85
        elseif act == "password" then
          L.press("circle", 6); L.press("-", 36)
          L.press("circle", 6); L.press("-", 36)
          L.press("down", 6);   L.press("-", 24)
          L.press("circle", 6); L.press("-", 90)
          -- Press START on blank password to display "パスワードが違います" (paswin.psp)!
          L.press("start", 6);  L.press("-", 30)
          stage_step = 3; step_frame = n + 210
        end
      elseif stage_step == 3 and n >= step_frame then
        stage_step = 99
        warped = true
        L.log("WARP " .. SCENE .. " frame " .. n)
      end
    end
  end
end

local function drive_q10(n)
  if not q10_inited then return end

  -- Character select scenes (player == -1)
  if cfg.player == -1 then
    if stage_step == 0 and peek(0x800D7DDC) == 0xFF then
      stage_step = 1
      step_frame = n + 30
    elseif stage_step == 1 and n >= step_frame then
      if cfg.csel_idx == 1 then
        L.press("right", 6); L.press("-", 30)
      elseif cfg.csel_idx == 2 then
        L.press("right", 6); L.press("-", 24)
        L.press("right", 6); L.press("-", 30)
      end
      stage_step = 2
      step_frame = n + 70
    elseif stage_step == 2 and n >= step_frame then
      stage_step = 99
      warped = true
      L.log("WARP " .. SCENE .. " frame " .. n)
    end
    return
  end

  local act = cfg.q10_action
  -- Direct boss stage boot (used for Boss 1-5 active stages via Q10.EXE devkit stage selector)
  if act == "boss_direct" then
    if not warped and r16(0x800D5824) == cfg.direct_stage and peek(0x800D581C) == 0xFF then
      w16(0x800D7C2C, 0xFFFF) -- restore normal mode so boss timer (あと N 秒) ticks & displays
      stage_step = 99; warped = true; L.log("WARP " .. SCENE .. " frame " .. n)
    end
    return
  end

  -- Bonus tally: arm before Task 0x18 advances past state 1 when 0x800D581C flips to 0xFF
  if act == "bonus" and stage_step == 0 and r16(0x800D5824) == 0 then
    w16(0x800D659C, 500)
    w16(0x800D9324, 4)
    w16(0x800D816C, 2)
    poke(0x800D8D8C, 1)
    if (peek(0x800D821C) % 2) == 1 then
      stage_step = 99; warped = true; L.log("WARP " .. SCENE .. " frame " .. n)
    end
    return
  end

  -- Wait until Main Pinball Table (stage 0) is live and active (0x800D581C == 0xFF)
  if stage_step == 0 and r16(0x800D5824) == 0 and peek(0x800D581C) == 0xFF then
    stage_step = 1
    step_frame = n + 30
    return
  end

  if stage_step == 1 and n >= step_frame then
    if act == "main" then
      stage_step = 99; warped = true; L.log("WARP " .. SCENE .. " frame " .. n)
    elseif act == "pause" then
      -- Trigger Pause Menu directly (same write as START button at 0x800AD324)
      w16(0x800D836C, 1)
      stage_step = 2; step_frame = n + 60
    elseif act == "boss_card" or act == "boss_play" or act == "boss_timeover" or act == "boss_clear" then
      -- Native stage transition into boss 1..5 (shows rule card via Task 0x0D!)
      w16(0x800D660C, cfg.boss)
      w16(0x800D8E7C, 0x8000)
      stage_step = 2
      step_frame = n + 60
    elseif act == "gameover" then
      w32(0x800D5E74, 500000000) -- high score -> triggers NAME ENTRY
      w16(0x800D6704, 0xFFFF)    -- balls = -1 -> game over
      w16(0x800D8E7C, 0x8000)
      stage_step = 2; step_frame = n + 120
    elseif act == "ranking" then
      w32(0x800D5E74, 1000)      -- low score -> skips NAME ENTRY straight to RANK.PAC
      w16(0x800D6704, 0xFFFF)
      w16(0x800D8E7C, 0x8000)
      stage_step = 2; step_frame = n + 120
    end
    return
  end

  if stage_step == 2 and n >= step_frame then
    if act == "pause" or act == "bonus" or act == "gameover" or act == "ranking" then
      stage_step = 99; warped = true; L.log("WARP " .. SCENE .. " frame " .. n)
    elseif act == "boss_card" then
      if r16(0x800D5824) == cfg.boss and (peek(0x800D824C) % 2) == 1 then
        stage_step = 99; warped = true; L.log("WARP " .. SCENE .. " frame " .. n)
      end
    elseif act == "boss_play" or act == "boss_timeover" or act == "boss_clear" then
      -- Wait for rule card to appear, then press circle to dismiss into active boss
      if r16(0x800D5824) == cfg.boss and (peek(0x800D824C) % 2) == 1 then
        L.press("circle", 6); L.press("-", 30)
        stage_step = 3; step_frame = n + 40
      end
    end
    return
  end

  if stage_step == 3 and n >= step_frame then
    if r16(0x800D5824) == cfg.boss and peek(0x800D824C) == 0 and peek(0x800D581C) == 0xFF then
      if act == "boss_play" then
        stage_step = 99; warped = true; L.log("WARP " .. SCENE .. " frame " .. n)
      elseif act == "boss_timeover" then
        w16(0x800D663C, 2) -- 2 frames -> spawns Task 0x45 (タイムオーバー) & sets 0x800D93B4=0xFF
        stage_step = 4; step_frame = n + 20
      elseif act == "boss_clear" then
        -- Return to stage 0 from boss -> Task 0x0D displays bsclea.psp!
        w16(0x800D660C, 0)
        w16(0x800D8E7C, 0x8000)
        stage_step = 4; step_frame = n + 60
      end
    end
    return
  end

  if stage_step == 4 and n >= step_frame then
    if act == "boss_timeover" and peek(0x800D93B4) == 0xFF then
      stage_step = 99; warped = true; L.log("WARP " .. SCENE .. " frame " .. n)
    elseif act == "boss_clear" and r16(0x800D5824) == 0 and (peek(0x800D8184) % 2) == 1 then
      stage_step = 99; warped = true; L.log("WARP " .. SCENE .. " frame " .. n)
    end
  end
end

local function drive_end(n)
  local s = r32(END_STRUCT_PTR)
  if s ~= 0x8018A038 then return end
  if stage_step == 0 and r16(s) == 1 and r16(s + 0x0E) >= 20 then
    local act = cfg.end_action
    if act == "story" then
      w16(s + 0x10, 0x80) -- full brightness
      stage_step = 99; warped = true; L.log("WARP " .. SCENE .. " frame " .. n)
    elseif act == "credits1" then
      w16(s + 0x46, 7)      -- narration finished -> staff roll
      w16(s + 0x0E, 0x674)  -- frame threshold for staff roll
      w16(s + 0x10, 0x80)   -- full brightness
      w16(s + 0x42, 0x10)   -- edstf0.psp Y on screen
      stage_step = 99; warped = true; L.log("WARP " .. SCENE .. " frame " .. n)
    elseif act == "credits2" then
      w16(s + 0x46, 7)
      w16(s + 0x0E, 0x674)
      w16(s + 0x10, 0x80)
      w16(s + 0x42, 0xFEC1) -- edstf0 off top (-319)
      w16(s + 0x44, 0x58)   -- edstf1.psp Y on screen (shows グラフィックデザイナー header)
      stage_step = 99; warped = true; L.log("WARP " .. SCENE .. " frame " .. n)
    elseif act == "epilogue" then
      w16(s + 0x0C, 2)      -- mode 2 = END2.PAC (ednext.psp)
      stage_step = 1; step_frame = n + 60
    end
  elseif stage_step == 1 and n >= step_frame then
    stage_step = 99; warped = true; L.log("WARP " .. SCENE .. " frame " .. n)
  elseif stage_step == 99 and (cfg.end_action == "credits1" or cfg.end_action == "credits2") then
    -- Keep frame counter and scroll Y steady so credits stay centered for proof shot
    w16(s + 0x0E, 0x680)
    w16(s + 0x10, 0x80)
    if cfg.end_action == "credits1" then
      w16(s + 0x42, CREDIT_Y or 0x10)
    else
      w16(s + 0x42, 0xFEC1)
      w16(s + 0x44, CREDIT_Y or 0x58)
    end
  end
end

local function drive_crt(n)
  -- Wait until start_01.tim (0x800BA834 == 0x10, 0x800BA84D == 0x7E) is loaded, then settle 90 frames
  if stage_step == 0 and r32(0x800BA834) == 0x10 and peek(0x800BA84D) == 0x7E then
    if cfg.crt_action == "start1" then
      stage_step = 99; warped = true; L.log("WARP " .. SCENE .. " frame " .. n)
    else
      stage_step = 1; step_frame = n + 90
    end
    return
  end
  if stage_step == 1 and n >= step_frame then
    local act = cfg.crt_action
    if act == "start2" then
      L.press("circle", 8); L.press("-", 80)
      stage_step = 2; step_frame = n + 90
    elseif act == "start3" then
      L.press("circle", 8); L.press("-", 80)
      L.press("circle", 8); L.press("-", 80)
      stage_step = 2; step_frame = n + 180
    elseif act == "select" then
      L.press("circle", 8); L.press("-", 80)
      L.press("circle", 8); L.press("-", 80)
      L.press("circle", 8); L.press("-", 100)
      stage_step = 2; step_frame = n + 280
    elseif act == "audio" then
      L.press("circle", 8); L.press("-", 80)
      L.press("circle", 8); L.press("-", 80)
      L.press("circle", 8); L.press("-", 100)
      L.press("down", 8);   L.press("-", 30)
      L.press("down", 8);   L.press("-", 30)
      L.press("right", 8);  L.press("-", 30)
      L.press("right", 8);  L.press("-", 30)
      L.press("circle", 8); L.press("-", 100)
      stage_step = 2; step_frame = n + 480
    elseif act == "title_menu" then
      L.press("circle", 8); L.press("-", 80)
      L.press("circle", 8); L.press("-", 80)
      L.press("circle", 8); L.press("-", 100)
      L.press("start", 8);  L.press("-", 100)
      stage_step = 2; step_frame = n + 390
    elseif act == "title_card" then
      L.press("circle", 8); L.press("-", 80)
      L.press("circle", 8); L.press("-", 80)
      L.press("circle", 8); L.press("-", 100)
      L.press("start", 8);  L.press("-", 100)
      L.press("circle", 8); L.press("-", 100)
      stage_step = 2; step_frame = n + 500
    end
  elseif stage_step == 2 and n >= step_frame then
    stage_step = 99; warped = true; L.log("WARP " .. SCENE .. " frame " .. n)
  end
end

L.on_frame(function(n)
  cheats()
  if cfg then
    if cfg.exe == "OPEN.EXE" then drive_open(n)
    elseif cfg.exe == "Q10.EXE" then drive_q10(n)
    elseif cfg.exe == "END.EXE" then drive_end(n)
    elseif cfg.exe == "CRT.EXE" then drive_crt(n) end
  end
  if SCENE_FLAG then
    local ok = warped and peek(SCENE_FLAG) == SCENE_VAL
    if ok ~= last_ok then
      L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. (SCENE or "-") .. " frame " .. n)
      last_ok = ok
    end
  end
end)
