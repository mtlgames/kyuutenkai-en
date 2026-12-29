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
- `references/emulator-qa.md` — Matching every drawn line in the tour's frames to the exact pixel, neighbours included, found three defects that people and codex had passed by eye: a sprite 2 px too narrow for its word, a neighbour's stroke beside a letter, an icon over one pixel of an F.
- `references/emulator-qa.md` — A texture-mapped full-width quad on the PS1 repeats one column where its two triangles meet (x = 128 here), so an exact match must skip that column.
- `references/emulator-qa.md` — The warp's log line comes before the scene's fade-in. Count tour shots from that line and check the first frame isn't dark.
- `references/emulator-qa.md` — Emulator slots are shared by the whole machine. An outer `timeout` also counts the wait for a slot and kills healthy runs, which then look like failures. Run the tour in the background, skipping finished rows.
- `references/emulator-qa.md` — Text cut from a longer original loses its centring when it is redrawn flush left. Measure the original's ink centre for every prompt, heading and rules box, not only the ones a reviewer names.
- `assets/visual-qa-brief.md` — Check each "standing non-bug" against the original's shot. This repo's brief called a redrawn plate original English, and the first review round trusted it.
- `vqa.py` — 640 px wide screens in EN|JP pairs came back "unreadable at sheet scale". Half screens at full width, English above original, were read without trouble.
- `references/emulator-qa.md` — If a sprite covers a label in the shot, shoot another frame before passing it. An umbrella hid a cut letter here.
- `qa_gate.py` — `init` only picks up `*sheet*.png` by default; sheets with other names need `--glob`.
- `qa_gate.py` — Review pairs built from a script file go stale when an engineering note in it changes. Keep layout notes in the drawing code.
- `references/translation.md` — `batches.py --selftest` fits only the shipped adapter; drop it once the adapter is fitted.
- `assets/batches.py` — With `NEWLINE = "\n"` it writes real line breaks into its TSV cells, so split, check, overflow and fix read each multiline entry as several rows. This repo's copy escapes cells (`tsv_row`, `unescape`, `read_tsv`); the skill's copy still has the bug, and its `translator-brief.md` needs the `\n` rule.
