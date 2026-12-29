# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build are next. Phase 4 extraction passed.
- **Done:**
  - Phase 0: check, pre-commit hook, `rom.sha1` for all 24 tracks, emulator and tools fetched, emulator selfcheck
    (boot, scripted input, Lua), boot route to the title screen, owner's rulings recorded (D1-D8).
  - Phase 1: full research and recon documented in `docs/re/` (`disc-and-exes.md`, `pac-compression.md`,
    `text-and-fonts.md`, `graphics.md`) and initial `glossary.md` (301 PAC entries, 50 Japanese-bearing graphics +
    2 Shift-JIS memory card save title strings + hidden `CRT.EXE`).
  - Phase 2: debug tool, save editor, and verified cold-boot savestate library (`work/states/`):
    - `tools/debug/warp.lua` + `tools/debug/scenes.tsv`: 44 cold-boot scenes covering all 4 modules (`OPEN.EXE`
      12 scenes: memcard select/save/load, opening story, all 3 character bios, title/speed/play menus, password
      continue, score ranking; `Q10.EXE` 21 scenes: all 3 character select descriptions, main pinball table for
      SwordShield & Midoran, pause menu, bonus tally `基準点`/`賭け率`/`倍率`, all 5 boss intro rule cards and
      active boss stages, boss time-over, boss clear, game over/name entry, high-score campaign password;
      `END.EXE` 4 scenes: ending narration, credits parts 1 & 2, epilogue; `CRT.EXE` 7 scenes: intro 1–3, pattern
      selector, audio test, title card selector, title card).
    - Includes opt-in `GOD`, `NOENC`, `FAST`, `DEBUG_MENU`, plus dialog/card viewers (`MEM_MSG=0|1|2` for
      `memory.psp` prompts and `CRT_CARD=1..12` for all 12 `CRT.EXE` video title cards — Kyuutenkai has no
      dialogue-script text box, so these cover all runtime-selected UI dialogs and cards).
    - `tools/debug/save.py` + `tools/debug/save_layout.md` + `tests/test_save.py`: PS1 `.mcd` save editor built on
      a real game-written card (`work/saves/base.mcd`) with `stress_midgame.mcd` and `stress_ranking.mcd`.
    - Verified `scene_states.py regen` exits 0 (`46/46 ok: 44 scenes, 2 saves`, 0 duplicate shots, ~17 s) and
      visually confirmed every proof shot on a contact sheet. Also confirmed `q10_main_mido` renders English
      `Midoran` on the HUD (`mdball.psp` bottom row).
  - Phase 3: `tools/build.py` and `tools/pac.py` unpack and repack all 23 PACs (301 entries, 299 LZ streams)
    and rebuild the disc with dumpsxiso/mkpsxiso v2.30. `tests/test_identity.py` passed for all 24 tracks
    against `rom.sha1`, the CUE layout and a temporary edit traced into Track 01. Cold-boot smoke reached
    the title screen (`work/qa/smoke/final.png`). The LZ writer reuses original match choices for identity.
  - Phase 4: `tools/extract.py title` prints the single entry in `script/save_title.json` with both pointer
    locations. `tools/extract.py graphics` prints `docs/re/graphics.tsv` (50 names, 51 variants, 60 copies).
    `tests/test_extract.py` passed all 4 tests on a fresh extraction, including both 8-byte slot round trips,
    pointer and Shift-JIS scans and the graphics inventory. `tools/check.py` passed all 14 tests.
- **Next:** phase 5. Preserve the identity build path. Add a marker build for both title pointers and
  the surveyed graphics. Check the resulting save header, measure actual sprite slices and box widths in
  cold-boot shots, and run the width gate. See `docs/re/text-and-fonts.md` for the shared fragments in
  `memory.psp` and `docs/re/graphics.tsv` for all PAC locations, including both sizes of `rnkfnt.psp`.
- **Open bugs:** none.
- **Not checked:** keyboard input in the emulator's own window (needs a person at the screen; headless input works).
- **Waiting on the user:** nothing (non-blocking note: under D5, the `球転界` logo `optitl.psp`/`op_an0..4.psp`/`chrdm0.psp` has no official English logo, only the official subtitle *Fantastic Pinball*, so keeping the Japanese logo is the default unless the owner prefers a redrawn English logo).
