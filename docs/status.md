# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator is next. Phase 7 passed.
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
  - Phase 5: `python -X utf8 tools/marker_check.py` passed. The separate marker disc in `build/marker/`
    passed smoke, 44 cold boots, the 31-character card title in both modules and the written .mcd,
    printable ASCII plus double spaces, and 318 width checks across 61 shots. All 24 tests passed.
    Track 01 SHA-1 `687e2c2e6a792168cb45e912e270c5928b305136`. The identity build is unchanged.
  - Phase 6: all 173 lines are translated and drawn (`script/graphics.json`, `tools/gfx.py`, `tools/sprites.py`,
    `docs/re/english-graphics.md`). `tools/build.py` now writes the English disc. Codex approved the whole script and
    all five story chapters with no Critical or Important finding. 44 cold-boot scenes and the smoke run passed, and
    the changed screens were looked at. `tools/check.py` passed 72 tests, the identity build included.
    Track 01 SHA-1 `93030a40bd91cfa483a593cf1e12003083b800e1`.
    The harness review then failed it on one Important finding, now fixed: `tools/batches.py` split multiline entries
    over several TSV rows. Line breaks in its TSV files are now written `\n` (two characters), and
    `tests/test_batches.py` runs in the phase check. The script and the disc did not change.
  - Phase 7: `docs/polish.md` is fully ticked (four lines reworded, class names redrawn with 2 px letters, stronger
    drawing tests, a style example). Codex approved the changed script with no Critical or Important finding.
    `tools/check.py` now runs `batches.py lint` and `tests/test_writes.py`: only the listed EXE bytes and archive
    entries change, tracks 02-24 are untouched, and track 01 differs only inside the changed files.
    `tools/check.py --polish` passed 93 tests, `translate_check.py` and the smoke run passed, and the character cards,
    SwordShield's biography and video tester page 2 were looked at.
    Track 01 SHA-1 `da8461881f940f3ff46c87ef413e59094da818a0`.
    The harness review then failed it on two Important findings in `tests/test_writes.py`, now fixed. The permitted
    files come from the intended edits, each archive entry must equal the intended rendering, the files in the packed
    track 01 are compared with the validated tree, and every EXE byte outside the embedded archives must be a write
    logged by `insert.put()` with its original bytes. The save-title pointers, PAD formats and sprite constants are
    checked in the packed EXEs. Negative tests cover a foreign file edit, a disc-only edit and a restored pointer.
    101 tests passed; the disc did not change.
- **Next:** phase 8, QA in the emulator: regenerate the 44 scenes on `build/kyuutenkai_en.cue`, write the QA manifest
  and codex visual verdicts, get a shot of every line listed under "Not seen in play", run stress saves and
  `textcover.py`. Set the phase's `check` with the real path to `tools/skill.py qa_gate.py`, not `$SKILL`.
  Open from the phase 7 review (Minor): `docs/boxes.tsv` and `boxes.py` cover the marker strings only. In phase 8,
  export the final English groups with their proof shots (pixel-width mode for the raster text), check the packed
  sprite sizes against them (e.g. `BSW_SEC`, widened from 32 to 48 px) and run that from the phase command.
- **Open bugs:** none.
- **Not checked:** GUI keyboard input and BIOS manager typography. English not yet seen on screen is listed at the end
  of `docs/re/english-graphics.md`; phase 8 needs a shot of each.
- **Waiting on the user:** nothing blocking. D9-D13 in `docs/decisions.md` are defaults taken in the unattended run:
  Ballbin's name, "Password Run", the date abbreviations and keeping the disc's names over the Saturn patch's. (Also under D5, the `球転界` logo `optitl.psp`/`op_an0..4.psp`/`chrdm0.psp` has no official English logo, only the official subtitle *Fantastic Pinball*, so keeping the Japanese logo is the default unless the owner prefers a redrawn English logo).
