# Polish

Minor findings from the phase 6 reviews and the phase 7 re-review, all fixed or declined. Any change to a line needs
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
