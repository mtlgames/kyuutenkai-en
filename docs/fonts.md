# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| [tools/lettering.py](../tools/lettering.py) | Drawn for Kyuutenkai EN | MIT (repo licence) | yes | Phase 5 texture markers and small English labels | 5×7 glyphs, six-pixel pitch, optional outline and integer scaling |
| [Jersey10](../fonts/Jersey10-Regular.ttf) | https://github.com/google/fonts/tree/main/ofl/jersey10 | [SIL OFL 1.1](../fonts/OFL-Jersey.txt) | yes | Menus, story, biographies, boss rules | none |
| [Jersey15](../fonts/Jersey15-Regular.ttf) | https://github.com/google/fonts/tree/main/ofl/jersey15 | [SIL OFL 1.1](../fonts/OFL-Jersey.txt) | yes | Boss card titles, "Time's Up!" | none |
| [Jersey20](../fonts/Jersey20-Regular.ttf) | https://github.com/google/fonts/tree/main/ofl/jersey20 | [SIL OFL 1.1](../fonts/OFL-Jersey.txt) | yes | Boss countdown | none |
| [Micro5](../fonts/Micro5-Regular.ttf) | https://github.com/google/fonts/tree/main/ofl/micro5 | [SIL OFL 1.1](../fonts/OFL-Micro5.txt) | yes | "Four Heavenly Kings" label | none |
| [VT323](../fonts/VT323-Regular.ttf) | https://github.com/google/fonts/tree/main/ofl/vt323 | [SIL OFL 1.1](../fonts/OFL-VT323.txt) | yes | Class names on the character cards | none |
| [Liberation Sans](../fonts/LiberationSans-Regular.ttf), [Bold](../fonts/LiberationSans-Bold.ttf) | https://github.com/liberationfonts/liberation-fonts, 2.1.5 | [SIL OFL 1.1](../fonts/OFL-Liberation.txt) | yes | Video tester | none |

The build draws letter shapes into textures. No font file goes into the patch.

The console supplies its own memory card font. The build writes fullwidth Shift-JIS to the SC header and includes no BIOS font data.
