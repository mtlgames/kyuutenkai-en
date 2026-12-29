# Reverse-engineering notes

One file per subsystem (disc/EXEs, compression, text/fonts, graphics). Every finding is marked **verified** (with
how it was proven) or **guess** (with why).

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| [disc-and-exes.md](disc-and-exes.md) | Prior work, disc layout, 5 EXEs, RAM maps & PAC size limits, free-space candidates, `CRT.EXE` & Debug Menu entry points | verified (free-space candidates marked guess) |
| [pac-compression.md](pac-compression.md) | `.PAC` archive format, Technosoft type-3 LZ spec (301/301 decomp, 299/299 recomp), all 23 PACs (17 disc + 6 EXE-embedded), duplicate map | verified |
| [text-and-fonts.md](text-and-fonts.md) | Shift-JIS memory card title (2 copies), ASCII strings, `.psp`/`.psc`/`.tim` formats, inline MIPS sprite-blit architecture & `memory.psp` substring slicing | verified |
| [graphics.md](graphics.md) | Complete survey of all 50 Japanese-bearing graphics assets (60 total copies incl. `CRT.EXE` Video Tester V1.0) + verified-clean list | verified |
| [english-graphics.md](english-graphics.md) | How the English sheets are drawn and their sprites re-cut: memory card code, ranking tag, `.tdb` records | verified |
| [qa-tour.md](qa-tour.md) | How the QA tour reaches each rare line, the two that nothing draws, bugs it found | verified |
| [marker.md](marker.md) | Card title relocation, measured UVs, marker disc, proof shots and viewer limits | verified on the marker disc |
