# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release passed. The owner approved publishing v1.0 on 2026-12-30 (D16); releases are at
  https://github.com/mtlgames/kyuutenkai-en/releases. If `build/` or an emulator is missing, `clean.py` removed it:
  restore the tools with the `fetch_emu.py` line in `AGENTS.md` and run `tools/build.py`.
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
  - Phase 8: `python -X utf8 tools/qa_check.py` passed (about 15 s when the tour is up to date). It covers a fresh build
    equal to `build/`, the smoke run, an 80-row cold-boot tour (`tools/debug/tour.tsv`), every line found on screen to
    the pixel (`tools/shown.py`, `docs/boxes_en.tsv`), `textcover.py`, `boxes.py`, centring on 16 screens and codex's
    verdicts on all 94 sheets, each reviewed twice. How the rare lines are reached: `docs/re/qa-tour.md`.
    - Ten lines are waived in `docs/text_unshown.tsv`: "Cancel", "Start" and eight date letters. No code shows them.
    - Load list, rankings and card screens were seen with stress saves (999999990, 99:59, a full card).
    - Fixed: "None", "Finish" and the HUD's "Tonae Yuki" each lost pixels at an edge; "Yr" carried a stray stroke; the
      card screens' headings and prompts, "Load failed.", "Saving to Memory Card..." and the boss rules were flush left
      instead of centred; the biographies' headings follow the original's layout; four lines reworded or re-broken.
    - Codex approved the changed script again. All 109 tests passed. The scene library passes on both discs (45 scenes,
      2 saves; `q10_main_yuki` is new).
    Track 01 SHA-1 `9bc7b82dcbf74494c5706019645cf49a92224e3f`.
  - Phase 9: `python -X utf8 tools/release.py --version 1.0 --force` passed (55 s).
    - Agent playtesting: 6 turn-by-turn sessions on the release candidate (`pt1_open` OPEN.EXE, `pt2_q10` Q10.EXE
      gameplay/bonus/gameover, `pt3_end` END.EXE, `pt4_crt` CRT.EXE, `pt5_name_entry` Name Entry & ranking save,
      `pt6_pause_boss` Pause menu & in-game save). Five sessions reported 0 issues; all 3 `CRT.EXE` notes from
      `pt4_crt` were verified against the original Japanese disc and ruled as original behavior in `docs/bugs.md`.
    - Page screenshots: 4 verified full frames committed in `docs/screenshots/` (`01-title.png`, `02-bio.png`,
      `03-charsel.png`, `04-boss-card.png`).
    - Documentation & scans: `README.md` (with Redump base disc hashes, Translation status, tested emulator, cold-boot
      note, known issues, credits/AI disclosure), `docs/README.txt` (zip README with `{VERSION}`/`{BASE}`/`{PATCHED}`),
      and `docs/jp_kept.txt` (7 verified non-text / debug-only Track 01 offsets; `jp_left.py` exits 0).
    - Release gates: build, 109 tests + `batches.py lint`, smoke, `jp_left.py`, `qa_gate.py check` on all 3 manifests
      (94 visual sheets, 5 story chapters, 1 whole-script review; `qa_gate.py scope` = 0 scenes to re-tour),
      `textcover.py` (163/173 shown, 10 waived), `boxes.py` (0 problems), `docs/polish.md` & `docs/bugs.md` all ticked,
      `README` placeholder check, and `debug_off` (`tests/test_writes.py`).
    - Artifacts (local, gitignored): `release/Kyuutenkai_EN_v1.0.xdelta` (347,055 B, SHA-1
      `5722fc73e8977e464fcc4ea27791d53dbb30d86f`, re-applied to clean Track 01 and verified byte-identical to
      `build/kyuutenkai_en (Track 01).bin` CRC32 `5FDF1571` / SHA-1 `9bc7b82dcbf74494c5706019645cf49a92224e3f`;
      `patchaudit.py` clean, 0.3 MB carried, no original data) and `release/Kyuutenkai_EN_v1.0.zip` (351,065 B, SHA-1
      `2ed6ef609c151b612178103176745224ae0943b9`, containing `Kyuutenkai_EN_v1.0.xdelta` + `README.txt` only).
- **Next:** player bug reports (GitHub issues). A new version needs the owner's say-so to publish.
- **Open bugs:** none.
- **Not checked:** GUI keyboard input and BIOS manager typography. "Save failed." sits 14 px further right on its board
  than "Save complete.", because its x and width share a register; it only shows when a card fails.
- **Waiting on the user:** nothing blocking. The owner accepted "Password Run" and the "Save failed." position for v1.0
  (D14, D15). D9-D11 and D13 in `docs/decisions.md` are still defaults taken in the unattended run:
  Ballbin's name, the date abbreviations and keeping the disc's names over the Saturn patch's. (Also under D5, the `球転界` logo `optitl.psp`/`op_an0..4.psp`/`chrdm0.psp` has no official English logo, only the official subtitle *Fantastic Pinball*, so keeping the Japanese logo is the default unless the owner prefers a redrawn English logo).
