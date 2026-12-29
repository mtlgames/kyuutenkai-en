# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool is next; phase 1 (research and recon) is done. No build yet.
- **Done:**
  - Phase 0: check, pre-commit hook, `rom.sha1` for all 24 tracks, emulator and tools fetched, emulator selfcheck
    (boot, scripted input, Lua), boot route to the title screen, owner's rulings recorded (D1-D8).
  - Phase 1: full research and recon documented in `docs/re/` (`disc-and-exes.md`, `pac-compression.md`,
    `text-and-fonts.md`, `graphics.md`) and initial `glossary.md`:
    - Unpacked Track 01 (`dumpsxiso`) and all 23 `.PAC` archives (17 disc `.PAC`s + 6 EXE-embedded `.PAC`s; 301
      entries, 233 unique files). Verified Technosoft type-3 LZ decompressor at `0x8001C000` (301/301 exact match) and
      recompressor roundtrip (299/299 exact match).
    - Verified `PSX.EXE` resolves all files via ISO9660 `CdSearchFile` at boot (no hardcoded LBAs). Documented
      `OPEN.EXE` fixed RAM buffers (`OPEN1`/`MEM`/`RANK.PAC` 96 KB ceiling at `0x800C4000`–`0x800DC000`) and
      `Q10.EXE` dynamic stage memory (~1.1 MB).
    - Confirmed zero BIOS kanji calls and zero dialogue script banks: all prose/UI/credits text is pre-rendered into
      compressed 4bpp `.psp`/`.tim` graphics, except the 2 Shift-JIS memory card save title strings (`球転界` in
      `OPEN.EXE` `0x047DC4` and `Q10.EXE` `0x0B3A2C`). Documented `memory.psp` inline MIPS sprite-blit substring
      slicing (`OPEN.EXE` `0x80055E4C`–`0x80059200`).
    - Surveyed all 143 unique graphics (visually + `ocr_jp.py`): 50 Japanese-bearing assets (60 total copies incl.
      duplicates across `BS1`–`BS5`, `OPEN1`/`MEM`/`RANK`/`NAME`/`Q10.EXE`) plus hidden `Q10\CRT.EXE` (Technosoft
      Video Tester V1.0, boot trigger `L1+L2+R1+SELECT` verified in emulator).
    - Official title research (D5): Japanese title 球転界 (*Kyuutenkai*) has official English subtitle *Fantastic
      Pinball* on Japanese packaging, with no official Western release or English logo artwork.
- **Next:** phase 2 (Debug tool): build `tools/debug/warp.lua` and `tools/debug/scenes.tsv` to cold-boot warp to every
  scene (memory card select, opening story & character bios, title/ranking/password, character select, main pinball
  table, pause/bonus menu, all 5 boss rule cards & boss stages, game over / name entry, ending / credits / epilogue,
  and `CRT.EXE` Video Tester screens) and pass `scene_states.py regen`. Leverage `PSX.EXE` EXE-switcher at
  `0x8001AE80`, `CRT.EXE` boot combo `L1+L2+R1+SELECT`, and `Q10.EXE`'s built-in `DEBUG MENU` (`0x800730C0`).
- **Open bugs:** none.
- **Not checked:** keyboard input in the emulator's own window (needs a person at the screen; headless input works).
- **Waiting on the user:** nothing (non-blocking note: under D5, the `球転界` logo `optitl.psp`/`op_an0..4.psp`/`chrdm0.psp` has no official English logo, only the official subtitle *Fantastic Pinball*, so keeping the Japanese logo is the default unless the owner prefers a redrawn English logo).
