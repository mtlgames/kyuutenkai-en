# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- `references/setup.md`: `setup_repo.py --rom` lists one file in `rom.sha1`; a disc with CD audio (24 .bin tracks here) needs the other tracks appended with `sha1sum`.
- `references/setup.md`: the PCSX-Redux GUI keyboard check needs real window focus, so an unattended run can't do it; `emu.py --selfcheck` proves headless input only.
- `references/platform-ps1.md` — For a split mixed-mode dump, `dumpsxiso -e pcm` and mkpsxiso v2.30 produced a single byte-exact BIN here. Split at the generated CUE's audio `INDEX 00` boundaries to keep pregaps on the correct tracks.
- `references/platform-ps1.md` — Zero-filled EXE tails can be live BSS. OPEN's last file data ends at RAM 800636E4 and its sprite loop reads a pointer right there.
- `references/graphics.md` — Pillow 13 masked paste on I;16 corrupted neighbouring BGR555 pixels on the CRT selector. Convert to I for drawing and back to I;16 for packing.
- `references/emulator-qa.md` — A no-disc boot of scph5500.bin in headless PCSX-Redux qa-3 gave unreliable menu frames. Check the game-written .mcd and both modules' SC headers independently.
- `references/platform-ps1.md` — The bottom rows of a 256-line 4bpp sheet can sit under palettes in VRAM. Text drawn at v >= 240 of `rnkwin.psp` came out as noise, so check a new cell's rows in game before using empty space.
- `references/graphics.md` — Palette-cycled text can pass through a colour close to its background. Shoot several frames before calling letters missing, and outline thin Latin letters.
- `references/translation.md` — `batches.py --selftest` fits only the shipped adapter; drop it once the adapter is fitted.
- `assets/batches.py` — With `NEWLINE = "\n"` it writes real line breaks into its TSV cells, so split, check, overflow and fix read each multiline entry as several rows. This repo's copy escapes cells (`tsv_row`, `unescape`, `read_tsv`); the skill's copy still has the bug, and its `translator-brief.md` needs the `\n` rule.
