# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| [tools/lettering.py](../tools/lettering.py) | Drawn for Kyuutenkai EN | MIT (repo licence) | yes | Phase 5 texture markers and small English labels | 5×7 glyphs, six-pixel pitch, optional outline and integer scaling |

The console supplies its own memory card font. The build writes fullwidth Shift-JIS to the SC header and includes no BIOS font data.
