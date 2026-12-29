# Marker build and widths

Run `python -X utf8 tools/marker_check.py` from the repo root. It builds a separate
`build/marker/kyuutenkai_en.cue`, runs PCSX-Redux from cold boot, checks the card,
locates the rendered marker ink, compares the measurements with [boxes.tsv](../boxes.tsv)
and runs `boxes.py`. Use `--record` only to regenerate that TSV after changing the
layout. `python -X utf8 tools/marker.py` builds just the probe disc and viewer inputs.
Neither command edits the Japanese dump, the identity builder or the translation JSON.
The scripts use Pillow (tested on 13.0.0).

## Verified on the marker disc

* The normal boot route writes a new `BISLPS-00031Q10S` save. The 64 bytes after
  `SC 13 01` contain 31 fullwidth Shift-JIS characters followed by two zeros.
  `OPEN.EXE` at memory select and an independent `Q10.EXE` game-over boot both
  construct this header at `8001A9E4`. The check reads the actual .mcd and both RAM
  images. PCSX-Redux v5 states have 39 bytes before main RAM.
* Both callers copy a NUL-terminated string into header+4, then clear the 28 bytes
  at +0x44. The old slots accommodate only three double-byte characters. The new
  title occupies file offsets `9264..92A3` in OPEN and `22E24..22E63` in Q10.
  `insert.put_title` clears the old title literals and updates the two data pointers.
  To free those 64 bytes per module, it shortens three SDK invalid-controller
  printf messages in a shared 96-byte format pool. Each retains its operation
  and integer argument. The code verifies the old pool and each lui/addiu pair
  before changing the low immediates. No module grows. The apparent EXE tail
  padding is in use, e.g. OPEN reads the pointer at 800636E4 in its sprite loop.
* The game has no Japanese dialogue engine. The prototype draws English into
  indexed textures with [a project font](../fonts.md). Each 5×7 glyph advances
  six pixels at unit scale. The graphics artist can change size or spacing inside
  the measured rectangle. No runtime VWF is required. Full printable ASCII,
  followed by two spaces and END, appears across the first three lines of
  `work/qa/marker/states/open_bio_sword.png`. The card uses the console font.
* `insert.redraw` edits 53 copies, including both heights of the prompt sheet.
  The seven D5 logo sheets stay untouched. Native English, control icons, numeric
  fields, save filenames and the atan2 diagnostic are outside the marker set.
  `pac.find_matches` chooses a fresh LZ parse for modified pixels only. The writer
  rebuilds the PAC directory, checks the decoded result and pads after the last
  entry to keep the original archive extent. Growth fails before writing the disc.

## Reading the measurements

The 261 graphics IDs in `tools/marker.py` are two-digit base 36, numbered from
`00` in layout order. Small fields omit brackets. `work/qa/marker/markers.tsv`
joins them and the save-title ID to the box rows. A repeated field has a suffix
for each tested use. The 318 rows include 56 such uses, across 61 proof images.
The JP column is empty for raster-only data. Consult [the graphics survey](graphics.md)
for transcriptions. The note gives the source UV and size in pixels, cell pitch,
then the screen position of the first ink bounding the entire rendered line.
Every measurement requires the glyphs through the final character, including the
one-pixel boundary of each stroke, to appear together in an emulator frame.

The title, bios, prompts, bonus, boss cards, narration, campaign, credits and CRT
pages use different layouts. Measurements that matter when redrawing include the following.

* OPEN loads the sprite list pointer at 80068FBC and the count at 8006AEBC.
  Break at 800275B8 before the list is sorted, or inspect the scene state at
  80180004. Records are 36 bytes. Read x,y,w,h at +4, tpage at +12 and u,v
  at +14. Memory selection concatenates (0,120,240) with (0,136,48), then reuses
  (64,120,112) before slot numbers and the opt-out. Load and save reuse
  (32,168,48) and (64,184,48) for data. English may need different phrase
  boundaries. Allocate separate runs on the sheet and redirect UVs in both
  modules if the English cannot share these seams.
* Q10 GPU SPRT packets have signed x,y relative to the drawing offset, then
  u,v,CLUT,w,h. Character selection draws the special label at (144,16,48)
  and takes 128, 144 and 128 pixels for the three moves respectively.
  SwordShield's effect ends in a **61 px** slice at (192,16). The other two
  use the 48 px prefix or full 168 px row at (0,32). The adjacent class and
  name labels have 60 and 64 px of safe interior. At six pixels per character
  SwordShield needs 66 px. Use tighter lettering or expand the interior for
  that name. The three bonus labels are 48, 48 and 32 px.
* The boss intro uses two 192×24 quads and a 224×72 framed area. The text
  interior tested is 192×32. The timer digits are separate from the two
  labels. The time-over banner uses only 255 pixels of a 256-pixel texture.
* Story pages use 256×32 strips, including intentional empty lines. A biography
  is a single 256×168 sprite. Epilogue height is 64. Credit headers span two
  sprites of widths 256 and 64 on a 512-pixel sheet. Use `CREDIT_Y` with
  `end_credits1` or `end_credits2` to bring other lines into view.
* CRT screens use 640×480 pixel coordinates. The 16-bit selector needs direct
  BGR555, while the other marked TIMs use indices. The check cold-boots all
  twelve title cards and checks the corresponding thumbnail labels separately.

## Scope of the evidence

Of the 261 individual graphics fields, 226 have a normal scene match. The rest
have in-engine viewer measurements. `tools/debug/marker.lua` intercepts the
memory texture after decompression and submits 36-byte sprites through OPEN's
normal draw loop. It displays original-size rectangles from the repacked marker
textures with the memory palette. The save viewer selects glyphs from the
actual SC header in RAM. This establishes the field capacity and the order of
the saved characters. It does not check the BIOS manager's typography.

The 35 viewer-only IDs are `09 0E 0F 0G 0O 0V 0W 0Y 0Z 11 16 17 18 1F 1G 1J 1K
1L 1M 1Q 25 31 32 4J 4K` and `4L..4U`. They include error paths, timer pieces,
the inactive Midoran name copies and CRT stamp glyphs. The viewer cannot prove
which combinations occur in play or how other sprites overlap them. For final
QA, reach the live uses of these assets or document unused ones with evidence.
In particular the existing password warp reaches the input grid without showing
the error banner, and the Midoran HUD uses its English row. The gate cannot
discover Japanese graphics outside the phase 1 inventory.
