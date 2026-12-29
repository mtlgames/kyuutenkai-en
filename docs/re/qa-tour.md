# QA tour: how each hard-to-reach line is shown

`tools/debug/tour.tsv` lists the tour, `tools/tour.py` plays it, `tools/shown.py` finds each English line in the frames
to the pixel. `T_FORCE` names a hook in `tools/debug/force.lua`. All **verified** in the emulator unless marked.

## Review the sheets
After `tools/tour.py --jp`, `tools/tour.py` and `tools/qa_check.py init`, send the chunks that `init` lists to codex.
Fix or disprove each `issue`, then start again. Only changed sheets come back.

    python -X utf8 tools/skill.py vqa.py codex work/qa/chunks/CHUNK.txt --verdicts work/qa/verdicts --brief docs/visual-qa-brief.md --glossary glossary.md --jp work/qa/tour_jp --passes 2

## Lines play reaches rarely
| Line | How the game shows it | How the tour shows it |
|---|---|---|
| "No Free Space on This Card" | writing the first save to a card with 15 used blocks fails | `work/saves/full.mcd` (`save.py stress` writes it) |
| "No Memory Card" | no card in the slot: OPEN.EXE `80069F82 + 2 * slot` is 0 | `T_FORCE='nocard'` sets it at `80057328` |
| "Load failed." | reading the settings returns -1. Result at `80069F94`: 1 not read, 0 done, below 0 failed | `'loadfail'` replaces the result at `80059264` |
| "Load complete." | result 0, but the screen closes in the same frame, so play never shows it | `'loaded'` keeps the result at 0 |
| "Save failed." | writing a slot fails | `'savefail'` at `8005A28C` |
| "Incorrect password." | the tenth letter completes a password that `80060C54` rejects | ten letters |
| "Start Game" (password screen) | the password is valid | `'password'` at `8002D050` |
| "Press START!" | Q10.EXE launch mode 3 (`8001AE00`), the attract demo. It sets `800DB3EC`, which adds task 0x47 | `'demo'` |
| "TIME n SEC" | boss timer `800D663C` between 1 and 383 | `T_POKE` |
| "Unavailable" | character select mode 2 (`800AEDD4`). Its two callers pass 0 and 1, so play never shows it | `'unavailable'` |
| Date letters (`STP_`) | CRT.EXE's titler `800902CC`, which nothing calls | `'stamps1'` to `'stamps3'` put them in the audio test |

## Never drawn
"Cancel" on `rnkfnt.psp` and "Start" on `op_etc.psp`. The menus build each sprite with constants for u and v. A scan of
those stores in OPEN.EXE and Q10.EXE finds a site for every other cell of both sheets and none for these two. END.EXE
does not load either sheet. They are waived in `docs/text_unshown.tsv`, and so are the date letters: the forced viewer
draws them one row and one column short on both discs, so only a reader can check them.

## Bugs the tour found
- "None" on the memory card screen lost its last pixel column. It has its own width constant at `80057A00`; the build
  had assumed "Found"'s.
- The date cells did not line up with the glyph table at CRT.EXE `8008C910` (12 bytes a glyph: dx, dy, u, v, w, h;
  dates are 0x4F-0x58), so "Yr" carried a stroke of "Mo". A glyph's sprite also shows the column to its right.
- The START icon covered one pixel of the F in "Finish". The word now starts 2 px further right.
- The memory card screens' headings, prompts and "Load failed.", and the five boss rules, stood flush left where the
  original centres them (codex's visual review). So did "Saving to Memory Card...". `tools/debug/centred.tsv` now
  measures each.
- Tonae Yuki's name plate in the pinball HUD lost the end of its last letter. Her umbrella hides it at 60 frames, on the
  original too, so that row shoots at 180.

## Notes for matching
- The boss titles spin in as a textured quad. Its two triangles meet at u = 128 with one extra column on screen, on the
  original disc too.
- A warp's log line comes before its screen has faded in: 25 frames for the card choice, 160 for the save list,
  65 for the pause menu, 600 for the campaign password.
