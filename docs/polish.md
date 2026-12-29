# Polish

Minor findings from the phase 6 reviews. Phase 7 fixes or declines each one and ticks it. Any change to a line needs
`tools/translate_check.py prompts`, a new review and `verdicts`.

- [ ] ST2_2: the first line ends on "of". Suggested: "Check color reproduction, display area, convergence, / roundness of circles, horizontal resolution and sound."
- [ ] BIO_SWORD: "shaken awake" softens ムリヤリ叩き起こされた. Suggested: "until they rudely woke him for this."
- [x] RNK_PASSWORD: "Password Used" suggested. Declined: it doesn't fit (D12).
- [x] BS2_TITLE: "Usako's Forbidden Forest" suggested. Declined: "Forbidden!" keeps the shout of 禁断！.

From the harness review of phase 6 (Minor):

- [ ] Graphics tests: `tests/test_english.py` keeps one sheet per name (so one of the two `rnkfnt.psp` heights is skipped),
      misses writes outside the surveyed fields, and accepts any change on the ball sheets. Compare every variant outside
      its allowed rectangles (`rectcover.py`), and the new nameplates with their intended lettering.
- [ ] CHR_CLASS1-3: VT323 at 16 px advances 6.4 px a letter, so strokes are uneven ("m" in "Swordsman"). Use a whole-pixel
      advance or trace the three labels within 58 px, then look at selected and reduced cards at display scale.
- [ ] `docs/style-reference.md`: add one corrected example (Japanese, earlier English, approved English), such as the
      hatching time in BIO_MIDO.
