# English graphics

How the English of `script/graphics.json` gets on screen. All **verified** on the built disc unless marked.

## Pieces
- `script/graphics.json`: one entry per line of text, with its sheet, its cell `rect` (u, v, w, h) and the Japanese.
- `tools/gfx.py`: fonts, per-sheet colours, and `CLEAR`, the Japanese outside the English cells.
- `tools/sprites.py`: moves and resizes the sprites that show those cells.
- `build.translate()` applies both to every copy, plus the save title. It fails if a copy is missed.
- `python -X utf8 tools/gfx.py` writes original and English sheets side by side to `work/gfx/`.

## Memory card screen (`memory.psp`)
The code builds each sprite inline. x, y, u, v and w are 16-bit immediates of `ori reg, $zero, imm`, from OPEN.EXE
`80055C70`. Q10.EXE holds the same code at `+0x6A1D8` (274 constants compared). `sprites.code_patches()` lists each
site with its old value.
- A Japanese line was up to four fragments. English uses one or two. Spare sprites get width 0 or x = 320.
- Where the code stores u with `sb $zero`, the English cell must start at u = 0. This holds for `MEM_CARD`,
  `MEM_PROMPT`, `MEM_NOCARD`, `MEM_NOUSE`, `MEM_SAVEFAILED` and `MEM_FAILED`.
- Some registers serve two sprites. Comments at the site say which.
- The original centres its headings, prompts and "Load failed." on x = 160, and so does the English. Two x values share
  a register with a height of 16. The load heading pads its cell on the left instead. The slot prompt's store at
  `80058324` takes `$t1` (56) instead of `$a3`, the only instruction whose register changes.
- Slot digits 1-3 stay at (240, 120/136/152).

## Ranking tag (`rnkwin.psp`)
OPEN.EXE `8005DE4C` (x offset), `8005DE5C` (u), `8005DE84` (v), `8005DEB4` (w). Q10.EXE is at `+0x59F9C`.
- Rows from v = 240 are overwritten by palettes in VRAM. A tag drawn there showed as noise.
- Above them only 96 px are free, too narrow for "Password Used" (100 px with its outline), so it reads "Password Run".

## Sprite records (`.tdb`)
The pinball module's sprites come from `MS.PAC[2]`, `BS1[15]`, `BS2[10]`, `BS3[15]`, `BS4[10]` and `BS5[11]`. The u32 at
+4 is the offset of a table of 32-byte records:

| Offset | Field |
|---:|---|
| +4, +6 | width, height |
| +8 | texture page |
| +10, +11 | u, v |
| +12 | palette |
| +20, +22 | origin x, y |

The build changes records 178, 302-313, 331-333, 336 and 337. Record 134, a flipper, begins at u = 80, so the
"Four Heavenly Kings" label has to stay 48 px wide.

## Boss cards
Title colours cycle, and one phase is a dim green on teal. The Japanese does this too. The English letters are thinner,
so they get an outline (index 1).

## Countdown (`bswin.psp`)
Q10.EXE `80070EF8` draws "TIME n SEC" only while the timer at `800D663C` is under 384 (6 seconds).

## Corrections to the survey
- `ssball.psp`, `ytball.psp` and `mdball.psp` are 128x128, not 256x64.
- The katakana on `mdball.psp` at (34, 64) is not drawn in play. The HUD uses the English row at (0, 112).
- The disc's own nameplates read "Yūki Tonae". The build re-orders that lettering to "Tonae Yuki" (D1). The pinball
  HUD shows only 55 px of `ytball.psp`'s plate, the lettering's own width, so its word space can't be wider there.

## Seen on screen
`docs/boxes_en.tsv` gives the frame that shows each line on the built disc. Ten lines have none: no code draws "Cancel"
and "Start", and nothing calls the titler that uses the eight date letters. [qa-tour.md](qa-tour.md) has the proof and
says how the rare lines are reached.
