# Polish

Minor findings from the text reviews of phases 6 to 8, all fixed or declined. Any change to a line needs
`tools/translate_check.py prompts`, a new review and `verdicts`.

- [x] ST2_2: the first line ended on "of". Fixed: "Check color reproduction, display area, convergence, / roundness of circles, horizontal resolution and sound."
- [x] BIO_SWORD: "shaken awake" softened ムリヤリ叩き起こされた. Fixed: "until they rudely woke him for this."
- [x] RNK_PASSWORD: "Password Used" suggested. Declined: it doesn't fit (D12).
- [x] BS2_TITLE: "Usako's Forbidden Forest" suggested, twice. Declined: "Forbidden!" keeps the shout of 禁断！.

From the harness review of phase 6 (Minor):

- [x] Graphics tests. Fixed: `tests/test_english.py` checks every variant of every redrawn sheet for writes outside
      its listed rectangles, and the new nameplates and ball names against the disc's lettering.
- [x] CHR_CLASS1-3: VT323 strokes were uneven. Fixed: 2 px letters drawn for the three names (`gfx.CLASS_GLYPHS`);
      selected and shrunk cards looked at in game.
- [x] `docs/style-reference.md`: corrected example added (BIO_MIDO).

From the phase 7 re-review (Minor):

- [x] END_3: "heroes ... saved the world, two humans" read as more things saved. Fixed: "People hailed the world's
      saviors, / two humans and a dragon,".
- [x] ST2_3: "by recording TV broadcasts" read awkwardly. Fixed: "Testing them with TV broadcasts makes it hard to spot
      a good buy."
- [x] ST2_3: "Videotapes" suggested for "Video tapes". Declined: both spellings are correct, and two words match the
      1990s manual voice.

From the phase 8 text reviews (Minor):

- [x] BIO_SWORD: "he lay in cryosleep" hid that he went in out of boredom. Fixed: "he chose cryosleep under the castle".
- [x] ST2_4: "worn out" is stronger than 劣化. Fixed: "has changed or deteriorated".
- [x] ST3_2: "Results vary slightly." stood apart from its reason. Fixed: "However, we can't adjust each console
      individually, / so results vary slightly."
- [x] BIO_SWORD: "until they shook him awake for this" suggested. Declined: "rudely woke" was the fix for the same note
      in phase 6.
- [x] RNK_PASSWORD "Password Used" and ST2_3 "Videotapes" suggested again. Declined as above.
- [x] ST2_4: "Record a color pattern at the start of each tape" suggested. Declined: "Start each tape with a color
      pattern" says the same, and the page is about recording.
